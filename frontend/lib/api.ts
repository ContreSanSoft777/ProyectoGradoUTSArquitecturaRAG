const API = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export type Documento = {
  id: string;
  titulo: string;
  nombre_archivo: string;
  categoria: string | null;
  num_paginas: number | null;
  estado: "pendiente" | "procesando" | "indexado" | "error";
  mensaje_error: string | null;
  creado_en: string;
  num_fragmentos: number;
};

export type Fuente = {
  marcador: number;
  documento_id: string;
  titulo: string;
  pagina: number;
  fragmento: string;
  similitud: number;
  usada: boolean;
};

export type RespuestaRAG = {
  consulta_id: string;
  respuesta: string;
  fuentes: Fuente[];
  tiempos_ms: { recuperacion: number; generacion: number; total: number };
};

// fetch lanza TypeError ("Failed to fetch") cuando no hay conexión con el backend.
function sinConexion(err: unknown): never {
  if (err instanceof TypeError) {
    throw new Error(
      `No se pudo conectar con el backend (${API}). Revisa que uvicorn esté corriendo y mira su terminal por errores.`,
    );
  }
  throw err;
}

async function manejar<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detalle = res.statusText;
    try {
      detalle = (await res.json()).detail ?? detalle;
    } catch {}
    throw new Error(typeof detalle === "string" ? detalle : JSON.stringify(detalle));
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

export const api = {
  listarDocumentos: () => fetch(`${API}/documentos`, { cache: "no-store" }).then(manejar<Documento[]>),
  subirDocumento: (archivo: File, titulo: string, categoria: string) => {
    const datos = new FormData();
    datos.append("archivo", archivo);
    if (titulo) datos.append("titulo", titulo);
    if (categoria) datos.append("categoria", categoria);
    return fetch(`${API}/documentos`, { method: "POST", body: datos }).then(manejar<{ id: string }>);
  },
  eliminarDocumento: (id: string) => fetch(`${API}/documentos/${id}`, { method: "DELETE" }).then(manejar<void>),
  preguntar: (pregunta: string, k = 5) =>
    fetch(`${API}/consultas`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta, k }),
    })
      .catch(sinConexion)
      .then(manejar<RespuestaRAG>),
};
