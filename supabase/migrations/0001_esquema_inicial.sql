-- =====================================================================
-- Plataforma de gestión documental con RAG para microempresas
-- Migración 0001: esquema inicial (Objetivo 1: modelo de datos)
-- Ejecutar en Supabase > SQL Editor (una sola vez).
-- =====================================================================

create extension if not exists vector;
create extension if not exists pgcrypto;  -- gen_random_uuid()

-- ---------------------------------------------------------------------
-- Empresas (cada microempresa es un "inquilino" aislado)
-- ---------------------------------------------------------------------
create table if not exists empresas (
    id          uuid primary key default gen_random_uuid(),
    nombre      text not null,
    nit         text unique,
    creado_en   timestamptz not null default now()
);

-- ---------------------------------------------------------------------
-- Usuarios de cada empresa
-- ---------------------------------------------------------------------
create table if not exists usuarios (
    id          uuid primary key default gen_random_uuid(),
    empresa_id  uuid not null references empresas(id) on delete cascade,
    nombre      text not null,
    correo      text not null unique,
    rol         text not null default 'empleado'
                check (rol in ('administrador', 'empleado')),
    creado_en   timestamptz not null default now()
);

-- ---------------------------------------------------------------------
-- Documentos cargados (PDF)
-- ---------------------------------------------------------------------
create table if not exists documentos (
    id              uuid primary key default gen_random_uuid(),
    empresa_id      uuid not null references empresas(id) on delete cascade,
    subido_por      uuid references usuarios(id) on delete set null,
    titulo          text not null,
    nombre_archivo  text not null,
    categoria       text,
    hash_sha256     text not null,
    num_paginas     int,
    estado          text not null default 'pendiente'
                    check (estado in ('pendiente', 'procesando', 'indexado', 'error')),
    mensaje_error   text,
    creado_en       timestamptz not null default now(),
    unique (empresa_id, hash_sha256)  -- evita cargar dos veces el mismo archivo
);
create index if not exists idx_documentos_empresa on documentos(empresa_id);

-- ---------------------------------------------------------------------
-- Fragmentos (chunks) con su embedding
-- 768 dimensiones = gemini-embedding-001 con output_dimensionality=768
-- ---------------------------------------------------------------------
create table if not exists fragmentos (
    id            uuid primary key default gen_random_uuid(),
    documento_id  uuid not null references documentos(id) on delete cascade,
    empresa_id    uuid not null references empresas(id) on delete cascade,
    orden         int  not null,          -- posición del fragmento en el documento
    pagina        int  not null,          -- página de origen (para la cita)
    contenido     text not null,
    num_tokens    int,
    embedding     vector(768) not null,
    creado_en     timestamptz not null default now()
);
create index if not exists idx_fragmentos_documento on fragmentos(documento_id);
create index if not exists idx_fragmentos_empresa   on fragmentos(empresa_id);
create index if not exists idx_fragmentos_embedding
    on fragmentos using hnsw (embedding vector_cosine_ops);

-- ---------------------------------------------------------------------
-- Consultas, respuestas y citas (trazabilidad del motor RAG)
-- ---------------------------------------------------------------------
create table if not exists consultas (
    id           uuid primary key default gen_random_uuid(),
    empresa_id   uuid not null references empresas(id) on delete cascade,
    usuario_id   uuid references usuarios(id) on delete set null,
    pregunta     text not null,
    top_k        int  not null default 5,
    creado_en    timestamptz not null default now()
);
create index if not exists idx_consultas_empresa on consultas(empresa_id);

create table if not exists respuestas (
    id                    uuid primary key default gen_random_uuid(),
    consulta_id           uuid not null unique references consultas(id) on delete cascade,
    texto                 text not null,
    modelo                text not null,
    tiempo_recuperacion_ms int,
    tiempo_generacion_ms  int,
    tiempo_total_ms       int,
    creado_en             timestamptz not null default now()
);

create table if not exists citas (
    id            uuid primary key default gen_random_uuid(),
    respuesta_id  uuid not null references respuestas(id) on delete cascade,
    fragmento_id  uuid not null references fragmentos(id) on delete cascade,
    marcador      int  not null,          -- número [n] usado en la respuesta
    similitud     real not null,          -- similitud coseno (0..1)
    posicion      int  not null,          -- rango en la recuperación (1 = más similar)
    usada         boolean not null default false  -- ¿el modelo la citó en el texto?
);
create index if not exists idx_citas_respuesta on citas(respuesta_id);

-- ---------------------------------------------------------------------
-- Validación (Objetivo 5): banco de preguntas y resultados
-- ---------------------------------------------------------------------
create table if not exists preguntas_evaluacion (
    id                       uuid primary key default gen_random_uuid(),
    empresa_id               uuid not null references empresas(id) on delete cascade,
    pregunta                 text not null,
    respuesta_esperada       text,
    documentos_relevantes    uuid[] not null default '{}',
    paginas_relevantes       int[]  not null default '{}',
    creado_en                timestamptz not null default now()
);

create table if not exists resultados_evaluacion (
    id               uuid primary key default gen_random_uuid(),
    pregunta_id      uuid not null references preguntas_evaluacion(id) on delete cascade,
    consulta_id      uuid references consultas(id) on delete set null,
    k                int  not null,
    precision_k      real,
    recall_k         real,
    rr               real,      -- reciprocal rank (promedio = MRR)
    fidelidad        real,      -- 0..1, evaluada manualmente o por rúbrica
    cita_correcta    boolean,
    tiempo_total_ms  int,
    ejecutado_en     timestamptz not null default now()
);

-- ---------------------------------------------------------------------
-- Función de búsqueda semántica (top-k por empresa)
-- ---------------------------------------------------------------------
create or replace function buscar_fragmentos(
    p_empresa_id uuid,
    p_embedding  vector(768),
    p_k          int default 5
)
returns table (
    fragmento_id  uuid,
    documento_id  uuid,
    titulo        text,
    pagina        int,
    contenido     text,
    similitud     real
)
language sql stable
as $$
    select f.id, f.documento_id, d.titulo, f.pagina, f.contenido,
           (1 - (f.embedding <=> p_embedding))::real as similitud
    from fragmentos f
    join documentos d on d.id = f.documento_id
    where f.empresa_id = p_empresa_id
      and d.estado = 'indexado'
    order by f.embedding <=> p_embedding
    limit p_k;
$$;

-- ---------------------------------------------------------------------
-- Seguridad: se activa RLS sin políticas públicas. El backend se conecta
-- con la cadena de conexión de Postgres (rol con acceso total), así que
-- nadie puede leer estas tablas desde el navegador con la clave "anon".
-- ---------------------------------------------------------------------
alter table empresas              enable row level security;
alter table usuarios              enable row level security;
alter table documentos            enable row level security;
alter table fragmentos            enable row level security;
alter table consultas             enable row level security;
alter table respuestas            enable row level security;
alter table citas                 enable row level security;
alter table preguntas_evaluacion  enable row level security;
alter table resultados_evaluacion enable row level security;

-- ---------------------------------------------------------------------
-- Datos de demostración: una empresa y un usuario administrador
-- ---------------------------------------------------------------------
insert into empresas (id, nombre, nit)
values ('00000000-0000-0000-0000-000000000001', 'Microempresa Demo', '900000000-1')
on conflict (id) do nothing;

insert into usuarios (id, empresa_id, nombre, correo, rol)
values ('00000000-0000-0000-0000-0000000000a1',
        '00000000-0000-0000-0000-000000000001',
        'Administrador Demo', 'admin@demo.local', 'administrador')
on conflict (id) do nothing;
