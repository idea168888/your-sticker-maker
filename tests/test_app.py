import base64
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('sticker_app', ROOT / 'app.py')
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)

class AppTests(unittest.TestCase):
    def test_page_content_and_sticker_theme(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn('<title>你的貼圖</title>', html)
        self.assertNotIn('你的貼圖製造機', html)
        self.assertNotIn('設計者：Anny Lu', html)
        self.assertNotIn('請尊重創作者的智慧創作', html)
        self.assertNotIn('妮的貼圖製造機', html)
        self.assertNotIn('__initial_auth_token', html)
        self.assertNotIn('data-bard-client-injected', html)
        for feature in ('characterImageUpload', 'styleOptions', 'modifierOptions', 'actionPrompt8', 'downloadSticker'):
            self.assertIn(feature, html)
        self.assertIn('face-one', html)
        self.assertIn('local-ai.js', html)

    def test_generation_requires_engine(self):
        with patch.dict(app.STATE, {'ready': False}):
            self.assertIn('首次準備', app.API().request('generate', {})['error'])

    def test_generate_returns_result_and_removes_private_temporary_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            def fake_run(args, **kwargs):
                (Path(args[2]) / 'output.png').write_bytes(b'PNG-result')
                return type('Result', (), {'returncode': 0})()
            with patch.object(app, 'DATA', root), patch.object(app, 'LOG', root / 'setup.log'), patch.dict(app.STATE, {'ready': True}), patch.object(app.subprocess, 'run', fake_run):
                result = app.API().request('generate', {'prompt': 'sticker', 'image': base64.b64encode(b'input').decode()})
                self.assertEqual(base64.b64decode(result['image']), b'PNG-result')
                self.assertEqual(list(root.glob('job-*')), [])

    def test_generate_failure_is_reported_and_unlocks(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with patch.object(app, 'DATA', root), patch.object(app, 'LOG', root / 'setup.log'), patch.dict(app.STATE, {'ready': True}):
                result = app.API().request('generate', {'image': 'invalid base64', 'prompt': 'x'})
                self.assertIn('error', result)
                self.assertFalse(app.LOCK.locked())

if __name__ == '__main__':
    unittest.main()
