# Guía de evaluación (objetivo 5) – paso a paso

Esta guía explica cómo medir la plataforma y obtener las tablas del **capítulo 5 (Resultados)** del informe.

> **Pendiente de confirmar con el director:** el diseño propuesto es cuantitativo y preexperimental
> comparativo (búsqueda manual vs. plataforma), con las métricas P@k, R@k, MRR, Acierto@k, fidelidad,
> cita correcta y tiempo. Muéstrale esta guía antes de hacer la medición con personas.

## Qué hay en la carpeta `backend/evaluacion`

| Archivo | Para qué sirve |
|---|---|
| `corpus/pdf/` | 7 PDFs (28 páginas) de **Distribuciones La Ceiba S.A.S.**, una microempresa **ficticia** de Bucaramanga: reglamento interno, manual de procedimientos, política de pagos, política de datos personales, contrato tipo, catálogo de precios y manual de SST. |
| `banco_preguntas.csv` | **74 preguntas**: 46 directas, 16 parafraseadas (dicen lo mismo con otras palabras), 4 multipágina (la respuesta está en dos páginas o dos documentos) y 8 **sin respuesta** en los documentos. Cada una trae el documento, la página y la respuesta esperada. 20 están marcadas para la búsqueda manual (`muestra_manual = si`). |
| `evaluar.py` | Hace las 74 preguntas a la plataforma y calcula las métricas. Crea un Excel para calificar. |
| `plantilla_tiempos_manual.xlsx` | Plantilla para cronometrar a las personas (búsqueda manual y con la plataforma). |
| `resumen.py` | Junta todo y crea las tablas del capítulo 5 en `resumen_cap5.xlsx`. |
| `corpus/contenido.py` y `corpus/generar_corpus.py` | El texto de los PDFs y el script que los genera (solo si quieres cambiar el contenido). |

## Paso 1. Traer los cambios a tu computador

Abre PowerShell y ejecuta **uno por uno** (cambia la ruta por la carpeta donde tienes el proyecto):

```powershell
cd C:\ruta\a\ProyectoGradoUTSArquitecturaRAG
```

```powershell
git fetch origin
```

```powershell
git checkout claude/project-thread-8w3d47
```

```powershell
git pull
```

## Paso 2. Instalar la librería nueva (openpyxl, para los Excel)

```powershell
cd backend
```

Activa el entorno virtual como siempre (usa la línea que corresponda al nombre de tu carpeta):

```powershell
.\venv\Scripts\activate
```

(o `.\.venv\Scripts\activate` si tu carpeta se llama `.venv`). Luego:

```powershell
pip install -r requirements.txt
```

Comprueba que todo esté bien:

```powershell
python -m pytest
```

Deben pasar todas las pruebas.

## Paso 3. Dejar en la plataforma solo los 7 documentos de prueba

1. Arranca el backend (`uvicorn app.main:app --reload`) y el frontend (`npm run dev`) como siempre.
2. Abre http://127.0.0.1:3000, ve a **Documentos** y **elimina los PDFs que subiste antes**. Si quedan otros documentos, el buscador los mezcla y las métricas salen peores de lo real.
3. Sube los 7 PDFs de la carpeta `backend\evaluacion\corpus\pdf`. **Deja el campo de título vacío**: el título se toma del nombre del archivo y debe coincidir exactamente con el del banco de preguntas.
4. Espera a que los 7 digan **Indexado**.

## Paso 4. Prueba corta (3 preguntas)

Abre **otra** terminal de PowerShell (deja el backend corriendo en la primera):

```powershell
cd C:\ruta\a\ProyectoGradoUTSArquitecturaRAG\backend
```

```powershell
.\venv\Scripts\activate
```

```powershell
python -m evaluacion.evaluar evaluacion\banco_preguntas.csv --limite 3
```

Debe mostrar 3 líneas con `P@5=...` y al final dónde guardó los resultados. Si sale un error de Gemini, revisa el `.env`.

## Paso 5. Corrida completa (74 preguntas, unos 10 minutos)

```powershell
python -m evaluacion.evaluar evaluacion\banco_preguntas.csv --k 5
```

- Espera 4 segundos entre preguntas para no agotar la cuota gratuita de Gemini. Si aun así se agota, el script espera un minuto y reintenta solo.
- Al final imprime P@5, R@5, MRR, Acierto@5, abstención correcta y tiempo promedio.
- Guarda `evaluacion\resultados\resultados_AAAAMMDD_HHMM.xlsx` (y un `.csv` igual).

**Anota para el capítulo 4/5 la configuración usada:** modelo de generación (`gemini-3.5-flash-lite`), modelo de embeddings (`gemini-embedding-001`, 768 dimensiones), k = 5, fragmentos de 1000 caracteres con solapamiento de 200, y la fecha de la corrida.

## Paso 6. Calificar las respuestas a mano

Abre el Excel de resultados. Las columnas **amarillas** se califican con la lista desplegable; la hoja **Rúbrica** explica cada valor:

- **respuesta_correcta** (Sí / Parcial / No): compara `respuesta` con `respuesta_esperada`.
- **fidelidad** (Fiel / Parcial / No fiel): ¿todo lo que dice está en los fragmentos recuperados, o inventa algo?
- **cita_correcta** (Sí / Parcial / No): abre el PDF en la página que muestra `fuentes_citadas` y revisa que el dato esté ahí.
- Las 8 preguntas sin respuesta ya vienen con `N/A`; para ellas cuenta la columna `abstencion` (automática).

Consejo: para dar más rigor, pide a un compañero que califique también 15 o 20 preguntas y compara si coinciden (lo puedes mencionar como validación por un segundo evaluador). Guarda el Excel al terminar.

## Paso 7. Medir la búsqueda manual con personas

1. Busca 3 personas que **no conozcan** los documentos (si consigues más, crea la plantilla con más participantes: `python -m evaluacion.plantilla_tiempos evaluacion\banco_preguntas.csv --participantes 5`).
2. Abre `evaluacion\plantilla_tiempos_manual.xlsx` y lee la hoja **Instrucciones** (protocolo completo).
3. Copia la carpeta `corpus\pdf` en el computador donde harán la prueba.
4. Hoja **Manual**: la persona busca en los PDFs (puede usar Ctrl+F). Tú lees la pregunta y cronometras con el celular hasta que diga la respuesta y la página. Máximo 300 segundos.
5. Hoja **Plataforma**: la misma persona hace las otras preguntas en la plataforma web, también cronometrada.
6. Cada persona hace la mitad de las preguntas con cada método (ya vienen repartidas). Así ninguna pregunta se responde dos veces por la misma persona.
7. Guarda el archivo con el mismo nombre.

## Paso 8. Generar las tablas del capítulo 5

```powershell
python -m evaluacion.resumen evaluacion\resultados\resultados_AAAAMMDD_HHMM.xlsx --tiempos evaluacion\plantilla_tiempos_manual.xlsx
```

(Cambia `AAAAMMDD_HHMM` por el nombre real del archivo. Tip: escribe `evaluacion\resultados\res` y presiona **Tab** para que PowerShell lo complete.)

Crea `evaluacion\resultados\resumen_cap5.xlsx` con 4 hojas, listas para copiar y pegar en Word:

| Tabla | Qué muestra | Responde a |
|---|---|---|
| A | P@5, R@5, MRR y Acierto@5, en total y por tipo de pregunta | ¿El buscador trae las páginas correctas? |
| B | % de respuestas correctas, fieles y con cita correcta; abstención en preguntas sin respuesta | ¿Las respuestas son confiables y verificables? |
| C | Tiempos: del sistema (recuperación + generación), de las personas con búsqueda manual y con la plataforma | ¿Cuánto tarda cada método? |
| D | Comparación manual vs. plataforma: tiempo medio, % de reducción y % de aciertos | ¿La plataforma mejora la búsqueda? |

## Cómo interpretar las métricas (para la discusión)

- **Acierto@5**: % de preguntas en las que al menos una de las 5 fuentes recuperadas es la página correcta. Es la más fácil de explicar.
- **MRR**: qué tan arriba aparece la primera página correcta (1 = siempre de primera; 0,5 = en promedio de segunda).
- **R@5**: qué parte de las páginas relevantes se recuperó (importa en las multipágina).
- **P@5**: qué parte de las 5 fuentes son relevantes. Como casi todas las preguntas tienen **una sola** página relevante, P@5 sale baja aunque el sistema funcione bien (si 2 de 5 fragmentos son de la página correcta, P@5 = 0,4). Explícalo en la discusión para que no parezca un mal resultado.
- **Abstención correcta**: en las 8 preguntas sin respuesta, cuántas veces el sistema dijo "No encontré esa información" en lugar de inventar. Es la evidencia directa de que el RAG reduce las alucinaciones.
- Limitaciones que conviene mencionar: corpus ficticio y pequeño (7 documentos), pocos participantes, una sola corrida del modelo (las respuestas de un LLM pueden variar un poco entre corridas) y calificación manual por el mismo autor.

## Si quieres usar documentos reales

Puedes reemplazar los PDFs por los de una microempresa real (con su permiso y sin datos personales). Tendrías que escribir un banco de preguntas nuevo con el mismo formato que `banco_preguntas.csv` (separado por `;`): `id;pregunta;documentos_relevantes;paginas_relevantes;respuesta_esperada;tipo;muestra_manual`.
