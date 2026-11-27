"""高容錯彩色 QR，中央放完整品名；自動檢查可讀性。"""
from pathlib import Path
import html
import math
import qrcode
from PIL import Image, ImageDraw, ImageFont
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

URL = 'https://github.com/idea168888/your-sticker-maker/releases/latest'
ROOT = Path(__file__).parent

def generate():
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=16, border=4)
    qr.add_data(URL)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    n = len(matrix)
    scale = 16
    side = n * scale
    image = Image.new('RGB', (side, side), 'white')
    d = ImageDraw.Draw(image)
    parts = []
    for y, row in enumerate(matrix):
        for x, on in enumerate(row):
            if not on:
                continue
            t = (x + y) / (2 * n)
            color = (int(22 + 8 * t), int(55 + 65 * t), int(150 + 35 * t))
            d.rectangle((x*scale, y*scale, (x+1)*scale-1, (y+1)*scale-1), fill=color)
            parts.append(f'<path fill="#{color[0]:02x}{color[1]:02x}{color[2]:02x}" d="M{x} {y}h1v1h-1z"/>')
    w, h = side * .30, side * .135
    x0, y0 = (side-w)/2, (side-h)/2
    d.rounded_rectangle((x0, y0, x0+w, y0+h), radius=10, fill='white', outline='#1d4ed8', width=3)
    fonts = ['C:/Windows/Fonts/msjhbd.ttc', 'C:/Windows/Fonts/msjh.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc']
    font_path = next((p for p in fonts if Path(p).exists()), None)
    if not font_path:
        raise RuntimeError('找不到可正確顯示繁體中文的字體。')
    font = ImageFont.truetype(font_path, int(side * .048))
    d.text((side/2, side/2-side*.03), '你的貼圖', font=font, anchor='mm', fill='#1e3a8a')
    d.text((side/2, side/2+side*.03), '製造機', font=font, anchor='mm', fill='#1e3a8a')
    image.save(ROOT / 'qr-color.png')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" width="{side}" height="{side}"><rect width="100%" height="100%" fill="white"/>' + ''.join(parts)
    svg += f'<rect x="{x0/scale}" y="{y0/scale}" width="{w/scale}" height="{h/scale}" rx=".6" fill="white" stroke="#1d4ed8" stroke-width=".18"/>'
    svg += f'<g text-anchor="middle" fill="#1e3a8a" font-family="Microsoft JhengHei,Noto Sans CJK TC,sans-serif" font-weight="700" font-size="{side*.048/scale}"><text x="{n/2}" y="{n/2-n*.03}" dominant-baseline="central">你的貼圖</text><text x="{n/2}" y="{n/2+n*.03}" dominant-baseline="central">製造機</text></g></svg>'
    (ROOT / 'qr-color.svg').write_text(svg, encoding='utf-8')
    try:
        import zxingcpp
    except ImportError:
        print('已產生 QR；此環境沒有 zxing-cpp，掃描驗證由 CI 執行。')
    else:
        result = zxingcpp.read_barcode(image)
        if not result or result.text != URL:
            raise RuntimeError('中央文字影響掃描，QR 不可發布。')
        print('彩色 QR 與中央文字已通過解碼驗證：' + result.text)

if __name__ == '__main__':
    generate()
