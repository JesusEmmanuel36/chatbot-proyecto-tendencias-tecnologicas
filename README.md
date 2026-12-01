# ForgeMind AI

Asistente de manufactura con Python, SDK oficial de OpenAI y una interfaz web adaptable. La versión principal usa Flask para desplegar en Vercel. La interfaz original de Streamlit se conserva en `streamlit_app.py`.

## Desplegar en Vercel

1. Importa este repositorio, rama `main`, y usa la raíz del proyecto.
2. Framework: **Flask** (también declarado en `vercel.json`). No definas un Output Directory ni un Build Command personalizado.
3. En **Settings → Environment Variables**, añade:
   - `OPENAI_API_KEY`: tu clave de OpenAI.
   - `OPENAI_MODEL`: `gpt-4o-mini`.
4. Aplica las variables a Production (y Preview si lo necesitas) y ejecuta **Redeploy** sobre el último commit.

El `.env` local está excluido de Git y del despliegue: debes configurar la clave en Vercel. Nunca se envía al navegador. Se necesita acceso al modelo y saldo en la API de OpenAI.

El error `PYTHON_ENTRYPOINT_NOT_FOUND` queda resuelto porque `app.py` ahora exporta una instancia Flask llamada `app`. Los archivos públicos se encuentran en `public/`, según la [guía oficial de Flask en Vercel](https://vercel.com/docs/frameworks/backend/flask).

## Ejecutar localmente

Python 3.11–3.13 recomendado.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Introduce tu clave en `.env` (o copia `.env.example` si no existe) y abre http://localhost:8000. Las variables del entorno tienen prioridad.

## Streamlit original

```bash
python -m pip install -r requirements-streamlit.txt
python -m streamlit run streamlit_app.py
```

Esta versión se ejecuta localmente o en un servidor compatible con Streamlit; Vercel utiliza Flask.

## Historial y privacidad

La versión web guarda conversaciones en `sessionStorage` de la pestaña: sobreviven a una recarga y se eliminan al cerrar la sesión de la pestaña. No hay base de datos ni memoria entre usuarios o conversaciones. Se envían a OpenAI los últimos 19 mensajes (turnos completos y la pregunta actual). La interfaz muestra un indicador durante la generación y la respuesta completa al terminar; permite reintentar si ocurre un error sin duplicar la pregunta.

Las respuestas admiten Markdown y se sanitizan con DOMPurify antes de mostrarse. Marked y DOMPurify se distribuyen en `public/vendor/` con sus licencias originales. Los errores no muestran credenciales ni detalles internos.

El asistente no accede a maquinaria ni navega por internet. Verifica las recomendaciones antes de aplicarlas en planta. Si publicas el sitio sin restricciones de acceso, los visitantes podrán consumir la API configurada.

## Verificación

```bash
python -m unittest discover -s tests -v
node --check public/chat.js
```

Las pruebas usan respuestas simuladas y no consumen la API.
