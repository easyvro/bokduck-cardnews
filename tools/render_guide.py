"""정리본 등 크기가 다른 .dc.html을 PNG로 변환. 크기는 파일 안 $preview(width/height)를 읽음.
사용: python3 tools/render_guide.py <출력폴더> <html파일> [<html파일> ...]
"""
import re, sys, os, json, asyncio
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'fonts', 'PretendardVariable.woff2')
out_dir, files = sys.argv[1], sys.argv[2:]
os.makedirs(out_dir, exist_ok=True)
def chrome():
    for p in ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser']:
        if os.path.exists(p): return p
async def main():
    async with async_playwright() as p:
        exe = chrome()
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else await p.chromium.launch()
        for f in files:
            s = open(f, encoding='utf-8').read()
            m = re.search(r"data-props='(.*?)'", s)
            prev = json.loads(m.group(1)).get('$preview', {}) if m else {}
            w, h = prev.get('width', 1080), prev.get('height', 1350)
            pg = await b.new_page(viewport={'width': w, 'height': h})
            body = re.search(r'<x-dc>(.*)</x-dc>', s, re.S).group(1)
            body = re.sub(r'<helmet>.*?</helmet>', '', body, flags=re.S)
            html = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>'
                    '@font-face{font-family:"Pretendard";src:url("file://%s") format("woff2");font-weight:45 920}'
                    'body{margin:0}</style></head><body>%s</body></html>') % (FONT, body)
            tmp = os.path.join(out_dir, '_tmp.html')
            open(tmp, 'w', encoding='utf-8').write(html)
            await pg.goto('file://' + tmp)
            await pg.evaluate('document.fonts.ready')
            await pg.wait_for_timeout(300)
            sh = await pg.evaluate('document.body.firstElementChild.scrollHeight')
            out = os.path.join(out_dir, os.path.basename(f).replace('.dc.html', '.png'))
            await pg.screenshot(path=out, clip={'x': 0, 'y': 0, 'width': w, 'height': h})
            print(out, 'OVERFLOW' if sh > h else 'ok', sh, h)
            os.remove(tmp); await pg.close()
        await b.close()
asyncio.run(main())
