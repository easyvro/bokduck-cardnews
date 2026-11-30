"""카드뉴스 .dc.html 파일을 1080x1350 PNG로 변환.
사용: python3 tools/render.py <출력폴더> <html파일> [<html파일> ...]
"""
import re, sys, os, asyncio
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'fonts', 'PretendardVariable.woff2')
out_dir, files = sys.argv[1], sys.argv[2:]
os.makedirs(out_dir, exist_ok=True)
def chrome():
    for p in ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser']:
        if os.path.exists(p): return p
    return None
async def main():
    async with async_playwright() as p:
        exe = chrome()
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for f in files:
            s = open(f, encoding='utf-8').read()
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
            out = os.path.join(out_dir, os.path.basename(f).replace('.dc.html', '.png'))
            await pg.screenshot(path=out, clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1350})
            print(out)
        os.remove(os.path.join(out_dir, '_tmp.html'))
        await b.close()
asyncio.run(main())
