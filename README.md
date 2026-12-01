# ForgeMind AI

Chatbot de manufactura en Python y Streamlit, con respuestas Markdown en streaming mediante el SDK oficial de OpenAI. Incluye navegación por conversaciones de sesión, sugerencias industriales, diseño adaptable y configuración con python-dotenv.

## Instalación

Recomendado: Python 3.11–3.13.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En Windows activa el entorno con `.venv\Scripts\activate`.

## Configuración

El archivo `.env` ya está creado en la raíz:

```ini
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
```

Introduce tu clave después de `OPENAI_API_KEY=`. Nunca la compartas ni la subas a Git: `.gitignore` excluye `.env`. Para una instalación nueva puedes copiar `.env.example` a `.env`. Las variables del entorno del proceso tienen prioridad. La clave nunca se muestra en la interfaz.

## Ejecución

```bash
python -m streamlit run app.py
```

Abre http://localhost:8501. Si cambias `.env`, recarga la página. Sin clave puedes explorar la interfaz; para generar respuestas necesitas una clave válida, acceso al modelo y saldo en tu cuenta de la API.

## Comportamiento

- Nueva conversación crea un chat independiente; la barra lateral permite regresar a los anteriores.
- El historial vive en la sesión de Streamlit y puede perderse al cerrar o recargar la sesión. No hay base de datos.
- Se envían los últimos 20 mensajes a OpenAI, además de las instrucciones industriales. El historial visual se conserva durante la sesión.
- Los fallos conservan la pregunta y permiten reintentar, sin incluir respuestas parciales en el contexto.
- No tiene acceso a maquinaria, documentos internos ni navegación web. Verifica las recomendaciones antes de aplicarlas en planta.

Implementación basada en la [documentación oficial del SDK de OpenAI](https://github.com/openai/openai-python) y su [guía de streaming](https://developers.openai.com/api/docs/guides/streaming-responses).
