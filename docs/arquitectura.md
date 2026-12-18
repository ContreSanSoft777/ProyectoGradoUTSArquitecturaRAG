# Arquitectura y diagramas

Los diagramas están en formato Mermaid: GitHub los dibuja automáticamente. Para exportarlos como imagen (informe F-DC-125, capítulo 4) pega el código en https://mermaid.live y descarga PNG/SVG.

## Diagrama de componentes

```mermaid
flowchart LR
    U[Usuario de la microempresa] -->|navegador| FE[Interfaz web<br/>Next.js]
    FE -->|REST/JSON| API[API<br/>FastAPI - Python]
    API -->|SQL + pgvector| DB[(Supabase<br/>PostgreSQL + pgvector)]
    API -->|embeddings y generación| G[Gemini API<br/>Google AI Studio]
```

## Modelo entidad-relación

```mermaid
erDiagram
    EMPRESAS ||--o{ USUARIOS : tiene
    EMPRESAS ||--o{ DOCUMENTOS : posee
    USUARIOS ||--o{ DOCUMENTOS : sube
    DOCUMENTOS ||--o{ FRAGMENTOS : "se divide en"
    EMPRESAS ||--o{ CONSULTAS : realiza
    USUARIOS ||--o{ CONSULTAS : pregunta
    CONSULTAS ||--|| RESPUESTAS : genera
    RESPUESTAS ||--o{ CITAS : contiene
    FRAGMENTOS ||--o{ CITAS : "es citado en"
    EMPRESAS ||--o{ PREGUNTAS_EVALUACION : define
    PREGUNTAS_EVALUACION ||--o{ RESULTADOS_EVALUACION : produce

    EMPRESAS {
        uuid id PK
        text nombre
        text nit
    }
    USUARIOS {
        uuid id PK
        uuid empresa_id FK
        text correo
        text rol
    }
    DOCUMENTOS {
        uuid id PK
        uuid empresa_id FK
        text titulo
        text hash_sha256
        text estado
        int num_paginas
    }
    FRAGMENTOS {
        uuid id PK
        uuid documento_id FK
        int pagina
        text contenido
        vector embedding "768 dim"
    }
    CONSULTAS {
        uuid id PK
        text pregunta
        int top_k
    }
    RESPUESTAS {
        uuid id PK
        text texto
        int tiempo_total_ms
    }
    CITAS {
        uuid id PK
        int marcador
        real similitud
        bool usada
    }
```

## Secuencia: indexación de un documento (objetivo 2)

```mermaid
sequenceDiagram
    actor U as Usuario
    participant FE as Interfaz web
    participant API as FastAPI
    participant DB as Supabase
    participant G as Gemini
    U->>FE: Selecciona PDF y pulsa "Subir"
    FE->>API: POST /documentos (archivo)
    API->>DB: INSERT documentos (estado = pendiente)
    API-->>FE: 202 Aceptado
    Note over API: Tarea en segundo plano
    API->>API: Extraer texto por página (pypdf)
    API->>API: Fragmentar (1000 caracteres, solape 200)
    API->>G: embed_content(fragmentos, RETRIEVAL_DOCUMENT)
    G-->>API: vectores de 768 dimensiones
    API->>DB: INSERT fragmentos + UPDATE estado = indexado
    FE->>API: GET /documentos (cada 3 s)
    API-->>FE: estado = indexado
```

## Secuencia: pregunta con citas (objetivo 3)

```mermaid
sequenceDiagram
    actor U as Usuario
    participant FE as Interfaz web
    participant API as FastAPI
    participant G as Gemini
    participant DB as Supabase
    U->>FE: Escribe la pregunta
    FE->>API: POST /consultas {pregunta, k}
    API->>G: embed_content(pregunta, RETRIEVAL_QUERY)
    G-->>API: vector de la pregunta
    API->>DB: buscar_fragmentos(empresa, vector, k)
    DB-->>API: top-k fragmentos (similitud coseno)
    API->>G: generate_content(instrucciones + fragmentos numerados + pregunta)
    G-->>API: respuesta con marcadores [n]
    API->>DB: INSERT consultas, respuestas, citas
    API-->>FE: respuesta + fuentes + tiempos
    FE-->>U: Respuesta con fuentes citadas
```
