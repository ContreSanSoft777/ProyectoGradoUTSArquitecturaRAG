import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Gestión documental RAG",
  description: "Consulta los documentos de tu microempresa con respuestas citadas",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>
        <header className="barra">
          <strong>DocuRAG</strong>
          <nav>
            <Link href="/">Preguntar</Link>
            <Link href="/documentos">Documentos</Link>
          </nav>
        </header>
        <main>{children}</main>
      </body>
    </html>
  );
}
