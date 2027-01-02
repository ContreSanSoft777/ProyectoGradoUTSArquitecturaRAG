# Plataforma de gestión documental con RAG para microempresas

Trabajo de grado – Tecnología en Desarrollo de Sistemas Informáticos, Unidades Tecnológicas de Santander (UTS).

La plataforma permite a una microempresa **cargar sus documentos PDF** y **hacer preguntas en lenguaje natural**. Las respuestas se generan con Gemini usando solo el contenido de los documentos (RAG: *Retrieval-Augmented Generation*) y **citan el documento y la página** de donde sale cada dato.

## Arquitectura

```
Navegador (Next.js) ──HTTP──► API (FastAPI, Python) ──► Supabase Postgres + pgvector
                                     │
                                     └──► Gemini API (embeddings y generación)
```

| Objetivo | Dónde está |
|---|---|
| 1. Modelo de datos | `supabase/migrations/0001_esquema_inicial.sql` |
| 2. Backend de indexación | `backend/app/services/` (`extraccion.py`, `fragmentacion.py`, `indexacion.py`) |
| 3. Motor RAG con citación | `backend/app/services/rag.py`, endpoint `POST /consultas` |
| 4. Interfaz web | `frontend/` |
| 5. Validación con métricas | `backend/evaluacion/` (corpus de prueba, 74 preguntas, P@k, R@k, MRR, tiempos). Guía: [docs/guia-evaluacion.md](docs/guia-evaluacion.md) |

Ver [docs/arquitectura.md](docs/arquitectura.md) para los diagramas.

## Puesta en marcha

La guía paso a paso (migración en Supabase y ejecución local) está en [docs/guia-instalacion.md](docs/guia-instalacion.md).

Resumen:

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # y llenar DATABASE_URL y GEMINI_API_KEY
uvicorn app.main:app --reload

# Frontend (otra terminal)
cd frontend
npm install
cp .env.example .env.local
npm run dev                 # http://localhost:3000
```

## Pruebas

```bash
cd backend && python -m pytest
```

## Pendiente (siguientes iteraciones)

- Inicio de sesión con Supabase Auth (hoy todo se guarda en la "Microempresa Demo").
- OCR para PDFs escaneados.
- Guardar el archivo original en Supabase Storage para poder descargarlo.
- Otros formatos (DOCX, XLSX).
