import io
import json
import unittest
from unittest.mock import patch

from native_audio import understand_command


class NativeAudioTest(unittest.TestCase):
    @patch('urllib.request.urlopen')
    def test_request_and_wake_word(self, send):
        for text, expected in [('Jarvis, play a song', 'play a song'), ('NONE', ''),
                               ('play music', ''), ('Jarvis delete files', ''),
                               ('Jarvis time\nsearch private', '')]:
            send.return_value = io.BytesIO(json.dumps({
                'status': 'completed', 'output': [{'type': 'reasoning'}, {
                    'type': 'message', 'content': [{'type': 'output_text', 'text': text}]
                }]
            }).encode())
            self.assertEqual(understand_command(b'wav', 'fake'), expected)
        request = send.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(body['input'][0]['content'][0]['audio_url'], 'data:audio/wav;base64,d2F2')
        self.assertFalse(body['store'])

    @patch('urllib.request.urlopen')
    def test_errors(self, send):
        with self.assertRaises(ValueError):
            understand_command(b'wav', '')
        send.assert_not_called()
        send.return_value = io.BytesIO(b'{"status":"incomplete"}')
        with self.assertRaises(ValueError):
            understand_command(b'wav', 'fake')

    def test_dispatch(self):
        from unittest.mock import MagicMock
        modules = {name: MagicMock() for name in (
            'speech_recognition', 'pyttsx3', 'pywhatkit', 'wikipedia', 'pyjokes'
        )}
        with patch.dict('sys.modules', modules), patch.dict('os.environ', JARVIS_AUDIO='openai'):
            import main
            with patch.object(main, 'take_command', side_effect=['', 'search play time', 'play time']):
                main.run_jarvis()
                modules['pywhatkit'].search.assert_not_called()
                main.run_jarvis()
                modules['pywhatkit'].search.assert_called_once_with('play time')
                main.run_jarvis()
                modules['pywhatkit'].playonyt.assert_called_once_with('time')
