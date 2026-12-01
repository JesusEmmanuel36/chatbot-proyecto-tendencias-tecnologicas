"""ForgeMind AI: Flask entrypoint for Vercel."""
import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from openai import OpenAI, AuthenticationError, RateLimitError, APIConnectionError, APIStatusError
from industrial import SYSTEM_PROMPT

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')
app = Flask(__name__, static_folder=None)
app.config['MAX_CONTENT_LENGTH'] = 256 * 1024

@app.get('/')
def index():
    return send_from_directory(ROOT / 'public', 'index.html')

@app.get('/<path:filename>')
def assets(filename):
    return send_from_directory(ROOT / 'public', filename)

@app.errorhandler(413)
def too_large(error):
    return jsonify(error='La consulta es demasiado extensa.'), 413

@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True)
    messages = data.get('messages') if isinstance(data, dict) else None
    if not isinstance(messages, list) or not 1 <= len(messages) <= 19:
        return jsonify(error='Envía entre 1 y 19 mensajes.'), 400
    for i, message in enumerate(messages):
        if (not isinstance(message, dict)
            or message.get('role') != ('user' if i % 2 == 0 else 'assistant')
            or not isinstance(message.get('content'), str)
            or not 1 <= len(message['content'].strip()) <= 16000):
            return jsonify(error='El historial de mensajes no es válido.'), 400
    if messages[-1]['role'] != 'user':
        return jsonify(error='La última entrada debe ser una pregunta.'), 400
    api_key = os.getenv('OPENAI_API_KEY', '').strip()
    if not api_key:
        return jsonify(error='Configura OPENAI_API_KEY en las variables de entorno de Vercel y vuelve a desplegar.'), 503
    try:
        with OpenAI(api_key=api_key, timeout=45, max_retries=0) as client:
            result = client.chat.completions.create(
                model=os.getenv('OPENAI_MODEL', 'gpt-4o-mini').strip() or 'gpt-4o-mini',
                messages=[{'role': 'system', 'content': SYSTEM_PROMPT},
                          *[{'role': m['role'], 'content': m['content']} for m in messages]],
                max_completion_tokens=2500)
        answer = result.choices[0].message.content
        if not answer:
            return jsonify(error='No se recibió contenido. Vuelve a intentarlo.'), 502
        return jsonify(answer=answer)
    except AuthenticationError:
        return jsonify(error='La API Key configurada no es válida.'), 502
    except RateLimitError:
        return jsonify(error='Se alcanzó el límite de solicitudes o saldo de OpenAI.'), 429
    except APIConnectionError:
        return jsonify(error='No se pudo conectar con OpenAI. Vuelve a intentarlo.'), 502
    except APIStatusError:
        return jsonify(error='OpenAI no pudo completar la solicitud. Revisa el modelo configurado.'), 502
    except Exception:
        return jsonify(error='No se pudo generar la respuesta. Vuelve a intentarlo.'), 502

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000)
