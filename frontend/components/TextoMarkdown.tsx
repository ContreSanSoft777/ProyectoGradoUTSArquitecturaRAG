import { Fragment, type ReactNode } from "react";

/**
 * Muestra el Markdown sencillo que devuelve Gemini (párrafos, viñetas, listas
 * numeradas, títulos con #, **negrita** y *cursiva*) sin librerías externas y sin
 * insertar HTML crudo: todo se convierte en elementos de React.
 */

function enLinea(texto: string): ReactNode[] {
  // **negrita** primero, luego *cursiva* (sin confundir viñetas "* ")
  const partes = texto.split(/(\*\*[^*]+\*\*|(?<![\w*])\*[^*\s][^*]*\*(?!\w))/g);
  return partes.map((p, i) => {
    if (p.startsWith("**") && p.endsWith("**") && p.length > 4) return <strong key={i}>{p.slice(2, -2)}</strong>;
    if (p.startsWith("*") && p.endsWith("*") && p.length > 2) return <em key={i}>{p.slice(1, -1)}</em>;
    return <Fragment key={i}>{p}</Fragment>;
  });
}

type Bloque =
  | { tipo: "p"; lineas: string[] }
  | { tipo: "ul" | "ol"; items: string[] }
  | { tipo: "h"; texto: string };

function aBloques(texto: string): Bloque[] {
  const bloques: Bloque[] = [];
  for (const cruda of texto.replace(/\r\n/g, "\n").split("\n")) {
    const linea = cruda.trimEnd();
    const vineta = linea.match(/^\s*[*\-•]\s+(.*)$/);
    const numero = linea.match(/^\s*\d+[.)]\s+(.*)$/);
    const titulo = linea.match(/^\s*#{1,6}\s+(.*)$/);
    const ultimo = bloques[bloques.length - 1];
    if (!linea.trim()) {
      bloques.push({ tipo: "p", lineas: [] }); // separador de párrafo
    } else if (vineta || numero) {
      const tipo = vineta ? "ul" : "ol";
      const item = (vineta ?? numero)![1];
      if (ultimo && ultimo.tipo === tipo) ultimo.items.push(item);
      else bloques.push({ tipo, items: [item] });
    } else if (titulo) {
      bloques.push({ tipo: "h", texto: titulo[1] });
    } else if (ultimo && ultimo.tipo === "p") {
      ultimo.lineas.push(linea);
    } else {
      bloques.push({ tipo: "p", lineas: [linea] });
    }
  }
  return bloques.filter((b) => b.tipo !== "p" || b.lineas.length > 0);
}

export default function TextoMarkdown({ texto, className }: { texto: string; className?: string }) {
  return (
    <div className={className}>
      {aBloques(texto).map((b, i) => {
        if (b.tipo === "h") return <p key={i}><strong>{enLinea(b.texto)}</strong></p>;
        if (b.tipo !== "p") {
          const items = b.items.map((it, j) => <li key={j}>{enLinea(it)}</li>);
          return b.tipo === "ol" ? <ol key={i}>{items}</ol> : <ul key={i}>{items}</ul>;
        }
        return (
          <p key={i}>
            {b.lineas.map((l, j) => (
              <Fragment key={j}>{j > 0 && <br />}{enLinea(l)}</Fragment>
            ))}
          </p>
        );
      })}
    </div>
  );
}
