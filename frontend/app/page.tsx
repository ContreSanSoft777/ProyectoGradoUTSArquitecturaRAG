"use client";

import { useState } from "react";
import { api, type RespuestaRAG } from "@/lib/api";
import TextoMarkdown from "@/components/TextoMarkdown";

export default function PaginaPreguntar() {
  const [pregunta, setPregunta] = useState("");
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState("");
  const [resultado, setResultado] = useState<RespuestaRAG | null>(null);
  const [abierta, setAbierta] = useState<number | null>(null);

  async function enviar(e: React.FormEvent) {
    e.preventDefault();
    if (pregunta.trim().length < 3) return;
    setCargando(true);
    setError("");
    setResultado(null);
    try {
      setResultado(await api.preguntar(pregunta.trim()));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setCargando(false);
    }
  }

  return (
    <section>
      <h1>Pregunta a tus documentos</h1>
      <form onSubmit={enviar} className="fila">
        <input
          value={pregunta}
          onChange={(e) => setPregunta(e.target.value)}
          placeholder="Ej.: ¿Cuál es el plazo para pagar a proveedores?"
          aria-label="Pregunta"
        />
        <button disabled={cargando}>{cargando ? "Buscando…" : "Preguntar"}</button>
      </form>

      {error && <p className="error">{error}</p>}

      {resultado && (
        <>
          <article className="tarjeta">
            <TextoMarkdown className="respuesta" texto={resultado.respuesta} />
            <small>
              Tiempo: {resultado.tiempos_ms.total} ms (búsqueda {resultado.tiempos_ms.recuperacion} ms,
              generación {resultado.tiempos_ms.generacion} ms)
            </small>
          </article>

          <h2>Fuentes</h2>
          <ul className="fuentes">
            {resultado.fuentes.map((f) => (
              <li key={f.marcador} className={f.usada ? "usada" : ""}>
                <button className="enlace" onClick={() => setAbierta(abierta === f.marcador ? null : f.marcador)}>
                  [{f.marcador}] {f.titulo}, página {f.pagina}
                </button>
                <span className="etiqueta">similitud {(f.similitud * 100).toFixed(1)}%</span>
                {f.usada && <span className="etiqueta verde">citada</span>}
                {abierta === f.marcador && <blockquote>{f.fragmento}</blockquote>}
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
