"""Windows 原生視窗與首次 AI 設定。資料不傳至雲端。"""
import base64
import io
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import threading
import urllib.request
import zipfile

ROOT = Path(getattr(sys, '_MEIPASS', Path(__file__).parent))
DATA = Path(os.getenv('LOCALAPPDATA', str(Path.home()))) / 'YourStickerMaker'
ENGINE = DATA / 'engine'
PYTHON = ENGINE / 'python.exe'
LOG = DATA / 'setup.log'
STATE = {'message': '歡迎！首次請按「首次準備免費 AI」。不需要 API 金鑰。', 'busy': False, 'ready': False}
LOCK = threading.Lock()
WINDOW = None

def status(message):
    STATE['message'] = message
    DATA.mkdir(parents=True, exist_ok=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(message + '\n')

def run_command(args):
    with LOG.open('a', encoding='utf-8') as f:
        result = subprocess.run(args, stdout=f, stderr=f, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if result.returncode:
        raise RuntimeError('下載或安裝失敗，請確認網路與可用空間後重試。詳細記錄：' + str(LOG))

def download(url, dest):
    with urllib.request.urlopen(url, timeout=90) as r, open(dest, 'wb') as f:
        while chunk := r.read(1024 * 1024):
            f.write(chunk)

def prepare():
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        ENGINE.mkdir(parents=True, exist_ok=True)
        if not PYTHON.exists():
            status('正在下載官方 Python 執行環境…')
            archive = DATA / 'python.zip'
            download('https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip', archive)
            with zipfile.ZipFile(archive) as z:
                z.extractall(ENGINE)
            pth = ENGINE / 'python312._pth'
            pth.write_text('python312.zip\n.\nLib/site-packages\nimport site\n', encoding='utf-8')
        if not (ENGINE / 'Lib/site-packages/pip').exists():
            status('正在準備官方 Python 套件安裝器…')
            script = DATA / 'get-pip.py'
            download('https://bootstrap.pypa.io/get-pip.py', script)
            run_command([str(PYTHON), str(script), '--disable-pip-version-check', '--no-warn-script-location'])
        status('正在下載免費 AI 引擎，檔案較大，請保持網路連線…')
        run_command([str(PYTHON), '-m', 'pip', 'install', '--disable-pip-version-check', 'torch', 'torchvision', '--index-url', 'https://download.pytorch.org/whl/cu128'])
        run_command([str(PYTHON), '-m', 'pip', 'install', '--disable-pip-version-check', 'diffusers>=0.35,<0.37', 'transformers>=4.51,<5', 'accelerate>=1.0,<2', 'safetensors', 'pillow', 'rembg[cpu]', 'sentencepiece'])
        status('正在下載 SDXL 模型（首次數 GB），下載完成後可在本機生成…')
        env = os.environ.copy()
        env['HF_HOME'] = str(DATA / 'models')
        run_command([str(PYTHON), str(ROOT / 'worker.py'), '--download', str(DATA)])
        (DATA / 'ready.json').write_text(json.dumps({'engine_version': 1}), encoding='utf-8')
        STATE['ready'] = True
        status('免費本機 AI 已就緒。請上傳照片並選擇風格；首次生成載入模型會較久。')
    except Exception as e:
        status('準備尚未完成：' + str(e))
    finally:
        STATE['busy'] = False

class API:
    def request(self, action, data):
        if action == 'status':
            return dict(STATE)
        if action == 'prepare':
            if not STATE['busy'] and not STATE['ready']:
                STATE['busy'] = True
                threading.Thread(target=prepare, daemon=True).start()
            return dict(STATE)
        if action != 'generate':
            return {'error': '不支援的操作。'}
        if not STATE['ready']:
            return {'error': '請先完成上方「首次準備免費 AI」，再生成貼圖。'}
        if not LOCK.acquire(blocking=False):
            return {'error': '前一張圖片仍在生成，請稍候。'}
        job = DATA / ('job-' + secrets.token_hex(8))
        try:
            job.mkdir(parents=True)
            image = base64.b64decode(data['image'], validate=True)
            if len(image) > 5 * 1024 * 1024:
                raise ValueError('照片不可超過 5 MB。')
            (job / 'input.png').write_bytes(image)
            (job / 'prompt.txt').write_text(data['prompt'][:12000], encoding='utf-8')
            status('正在本機生成貼圖。照片不會上傳至雲端，請稍候…')
            with LOG.open('a', encoding='utf-8') as log:
                result = subprocess.run([str(PYTHON), str(ROOT / 'worker.py'), str(job), str(DATA)], stdout=log, stderr=log, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            if result.returncode:
                error_file = job / 'error.txt'
                raise RuntimeError(error_file.read_text(encoding='utf-8') if error_file.exists() else '生成失敗，請查看 ' + str(LOG))
            output = (job / 'output.png').read_bytes()
            status('本機生成完成。請確認人物相似度，並在編輯器加入正確文字。')
            return {'image': base64.b64encode(output).decode('ascii')}
        except Exception as e:
            status('生成尚未完成：' + str(e))
            return {'error': str(e)}
        finally:
            for name in ('input.png', 'prompt.txt', 'output.png', 'error.txt'):
                (job / name).unlink(missing_ok=True)
            if job.exists():
                job.rmdir()
            LOCK.release()

def main():
    import webview
    STATE['ready'] = (DATA / 'ready.json').exists() and PYTHON.exists()
    if STATE['ready']:
        STATE['message'] = '免費本機 AI 已就緒。請上傳照片並選擇風格。'
    webview.settings['ALLOW_DOWNLOADS'] = True
    webview.create_window('你的貼圖製造機', str(ROOT / 'index.html'), js_api=API(), width=1120, height=850, min_size=(760, 600))
    webview.start(gui='edgechromium', private_mode=True)

if __name__ == '__main__':
    main()
