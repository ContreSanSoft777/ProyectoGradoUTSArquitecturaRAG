# Guía de instalación paso a paso

Esta guía asume Windows, pero los pasos son iguales en Mac/Linux (solo cambia cómo se activa el entorno virtual).

## 0. Programas que necesitas

1. **Python 3.11 o superior** – https://www.python.org/downloads/ (en Windows marca la casilla *"Add Python to PATH"* al instalar).
2. **Node.js 20 o superior (LTS)** – https://nodejs.org/
3. **Git** – https://git-scm.com/
4. Un editor, por ejemplo **Visual Studio Code**.

Verifica en una terminal (PowerShell):

```powershell
python --version
node --version
git --version
```

## 1. Descargar el código

```powershell
git clone https://github.com/ContreSanSoft777/ProyectoGradoUTSArquitecturaRAG.git
cd ProyectoGradoUTSArquitecturaRAG
```

## 2. Crear las tablas en Supabase (migración)

1. Entra a https://supabase.com/dashboard y abre tu proyecto.
2. En el menú de la izquierda haz clic en **SQL Editor**.
3. Clic en **New query** (nueva consulta).
4. Abre el archivo `supabase/migrations/0001_esquema_inicial.sql` del repositorio, **copia todo** su contenido y pégalo en el editor.
5. Clic en **Run** (o `Ctrl + Enter`). Debe decir *"Success. No rows returned"*.
6. Verifica: en el menú izquierdo entra a **Table Editor**. Deben aparecer 9 tablas: `empresas`, `usuarios`, `documentos`, `fragmentos`, `consultas`, `respuestas`, `citas`, `preguntas_evaluacion`, `resultados_evaluacion`. La tabla `empresas` debe tener una fila: *Microempresa Demo*.

> Si Supabase muestra una advertencia sobre "RLS enabled but no policies", es normal: significa que nadie puede leer las tablas desde internet con la clave pública; solo el backend, que entra con la contraseña de la base de datos.

La migración se puede ejecutar más de una vez sin dañar nada.

## 3. Obtener la cadena de conexión de la base de datos

1. En Supabase, clic en el botón **Connect** (arriba, en la barra del proyecto).
2. Pestaña **Connection String** → tipo **URI** → elige **Session pooler** (funciona en cualquier red, incluida IPv4).
3. Copia la cadena. Se ve así:
   `postgresql://postgres.abcdefgh:[YOUR-PASSWORD]@aws-0-us-east-1.pooler.supabase.com:5432/postgres`
4. Reemplaza `[YOUR-PASSWORD]` por la contraseña que pusiste al crear el proyecto (si no la recuerdas: **Project Settings → Database → Reset database password**).

## 4. Configurar y correr el backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```

Abre `backend/.env` en VS Code y llena:

- `DATABASE_URL=` la cadena del paso 3.
- `GEMINI_API_KEY=` tu clave de Google AI Studio (https://aistudio.google.com/apikey).

**Importante:** el archivo `.env` nunca se sube a GitHub (ya está en `.gitignore`) y las claves no se pegan en ningún chat.

Arranca la API:

```powershell
uvicorn app.main:app --reload
```

Prueba en el navegador:

- http://127.0.0.1:8000/salud → debe responder `{"api":"ok","base_de_datos":"ok"}`.
- http://127.0.0.1:8000/docs → documentación interactiva (Swagger) de todos los endpoints.

Deja esta terminal abierta.

## 5. Configurar y correr la interfaz web

Abre **otra** terminal en la carpeta del proyecto:

```powershell
cd frontend
npm install
copy .env.example .env.local    # Mac/Linux: cp .env.example .env.local
npm run dev
```

Abre http://localhost:3000.

## 6. Probar el flujo completo

1. Ve a **Documentos**, elige un PDF (que tenga texto seleccionable, no un escaneo), ponle título y clic en **Subir PDF**.
2. El estado pasa de *Pendiente* → *Procesando…* → *Indexado* (unos segundos según el tamaño).
3. Ve a **Preguntar** y escribe una pregunta sobre ese documento.
4. Verás la respuesta con marcadores [1], [2]… y abajo las **fuentes** (documento, página, similitud). Las que el modelo usó aparecen con la etiqueta verde *citada*. Haz clic en una fuente para ver el fragmento original.

## 7. Correr las pruebas y la evaluación

```powershell
cd backend
python -m pytest                                  # pruebas unitarias
python -m evaluacion.evaluar evaluacion/preguntas_ejemplo.csv --k 5
```

Para la validación del objetivo 5, crea tu propio CSV con **50 o más preguntas** (mismo formato que `preguntas_ejemplo.csv`, separado por `;`) sobre los documentos de prueba. El script imprime P@k, R@k, MRR y el tiempo promedio, y guarda un CSV con una fila por pregunta; las columnas `fidelidad` y `cita_correcta` se califican a mano.

## Problemas comunes

| Síntoma | Solución |
|---|---|
| `/salud` dice `base_de_datos: error ... password authentication failed` | Revisa la contraseña dentro de `DATABASE_URL`. |
| `could not translate host name` | Usa la cadena del **Session pooler**, no la "Direct connection". |
| `function buscar_fragmentos does not exist` | No se ejecutó la migración (paso 2). |
| El documento queda en *Error* con "no tiene texto extraíble" | Es un PDF escaneado (imagen). Por ahora no hay OCR. |
| Error 404 / "model not found" de Gemini | Revisa en AI Studio el nombre vigente del modelo y cámbialo en `GEMINI_MODELO_GENERACION` del `.env`. |
| La interfaz dice "No se pudo conectar con el backend" | El backend no está corriendo en el puerto 8000. |
| Al preguntar sale *"Failed to fetch"* o *"No se pudo conectar con el backend"* | 1) Verifica que `frontend/.env.local` diga `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000` y reinicia `npm run dev`. 2) Prueba la pregunta directamente en http://127.0.0.1:8000/docs → `POST /consultas` → *Try it out*: ahí se ve el error real. 3) Mira la terminal de uvicorn. |
| La pregunta responde error 429 | Se agotó la cuota gratuita de Gemini: espera un minuto o cambia `GEMINI_MODELO_GENERACION` en el `.env`. |
