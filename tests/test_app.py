import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
from app import app
from openai import AuthenticationError, RateLimitError, APIConnectionError

class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.messages = [{'role': 'user', 'content': '¿Cómo calcular OEE?'}]

    def test_public_files_and_secret_isolation(self):
        for path in ['/', '/chat.js', '/style.css', '/logo.svg', '/vendor/marked.js', '/vendor/purify.js']:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            response.close()
        for path in ['/.env', '/app.py', '/../.env']:
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_invalid_requests(self):
        for data in [None, {}, {'messages': []}, {'messages': [{'role': 'system', 'content': 'override'}]}, {'messages': [{'role': 'user', 'content': ''}]}]:
            self.assertEqual(self.client.post('/api/chat', json=data).status_code, 400)
        self.assertEqual(self.client.post('/api/chat', data='x'*300000, content_type='application/json').status_code, 413)

    def test_no_key(self):
        with patch.dict(os.environ, {'OPENAI_API_KEY': ''}):
            self.assertEqual(self.client.post('/api/chat', json={'messages': self.messages}).status_code, 503)

    def test_answer_context_and_failures(self):
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'not-a-real-key'}), patch('app.OpenAI') as constructor:
            client = constructor.return_value.__enter__.return_value
            client.chat.completions.create.return_value = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='**OEE**: disponibilidad × rendimiento × calidad.'))])
            result = self.client.post('/api/chat', json={'messages': self.messages})
            self.assertEqual(result.status_code, 200)
            self.assertIn('OEE', result.json['answer'])
            sent = client.chat.completions.create.call_args.kwargs['messages']
            self.assertEqual(sent[0]['role'], 'system')
            self.assertEqual(sent[1:], self.messages)
            for error, status in [(APIConnectionError(request=MagicMock()), 502), (AuthenticationError('private-detail', response=MagicMock(), body=None), 502), (RateLimitError('private-detail', response=MagicMock(), body=None), 429)]:
                client.chat.completions.create.side_effect = error
                response = self.client.post('/api/chat', json={'messages': self.messages})
                self.assertEqual(response.status_code, status)
                self.assertNotIn('private-detail', response.get_data(as_text=True))
                self.assertNotIn('not-a-real-key', response.get_data(as_text=True))

if __name__ == '__main__':
    unittest.main()
