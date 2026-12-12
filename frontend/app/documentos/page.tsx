"use client";

import { useCallback, useEffect, useState } from "react";
import { api, type Documento } from "@/lib/api";

const NOMBRE_ESTADO: Record<Documento["estado"], string> = {
  pendiente: "Pendiente",
  procesando: "Procesando…",
  indexado: "Indexado",
  error: "Error",
};

export default function PaginaDocumentos() {
  const [documentos, setDocumentos] = useState<Documento[]>([]);
  const [archivo, setArchivo] = useState<File | null>(null);
  const [titulo, setTitulo] = useState("");
  const [categoria, setCategoria] = useState("");
  const [mensaje, setMensaje] = useState("");
  const [subiendo, setSubiendo] = useState(false);

  const cargar = useCallback(async () => {
    try {
      setDocumentos(await api.listarDocumentos());
    } catch (err) {
      setMensaje(`No se pudo conectar con el backend: ${(err as Error).message}`);
    }
  }, []);

  useEffect(() => {
    cargar();
  }, [cargar]);

  // Mientras haya documentos en proceso, refresca cada 3 segundos.
  useEffect(() => {
    if (!documentos.some((d) => d.estado === "pendiente" || d.estado === "procesando")) return;
    const t = setTimeout(cargar, 3000);
    return () => clearTimeout(t);
  }, [documentos, cargar]);

  async function subir(e: React.FormEvent) {
    e.preventDefault();
    if (!archivo) return;
    setSubiendo(true);
    setMensaje("");
    try {
      await api.subirDocumento(archivo, titulo, categoria);
      setArchivo(null);
      setTitulo("");
      setCategoria("");
      (e.target as HTMLFormElement).reset();
      await cargar();
    } catch (err) {
      setMensaje((err as Error).message);
    } finally {
      setSubiendo(false);
    }
  }

  async function eliminar(id: string) {
    await api.eliminarDocumento(id);
    await cargar();
  }

  return (
    <section>
      <h1>Documentos</h1>
      <form onSubmit={subir} className="tarjeta formulario">
        <input type="file" accept="application/pdf" onChange={(e) => setArchivo(e.target.files?.[0] ?? null)} />
        <input value={titulo} onChange={(e) => setTitulo(e.target.value)} placeholder="Título (opcional)" />
        <input value={categoria} onChange={(e) => setCategoria(e.target.value)} placeholder="Categoría (opcional)" />
        <button disabled={!archivo || subiendo}>{subiendo ? "Subiendo…" : "Subir PDF"}</button>
      </form>
      {mensaje && <p className="error">{mensaje}</p>}

      <table>
        <thead>
          <tr>
            <th>Título</th>
            <th>Categoría</th>
            <th>Páginas</th>
            <th>Fragmentos</th>
            <th>Estado</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {documentos.map((d) => (
            <tr key={d.id}>
              <td>{d.titulo}</td>
              <td>{d.categoria ?? "—"}</td>
              <td>{d.num_paginas ?? "—"}</td>
              <td>{d.num_fragmentos}</td>
              <td title={d.mensaje_error ?? ""} className={`estado ${d.estado}`}>
                {NOMBRE_ESTADO[d.estado]}
              </td>
              <td>
                <button className="enlace" onClick={() => eliminar(d.id)}>
                  Eliminar
                </button>
              </td>
            </tr>
          ))}
          {documentos.length === 0 && (
            <tr>
              <td colSpan={6}>Aún no hay documentos. Sube el primer PDF.</td>
            </tr>
          )}
        </tbody>
      </table>
    </section>
  );
}
