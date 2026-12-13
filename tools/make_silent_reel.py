"""카드뉴스 PNG + 자막 → 음성 없는 릴스(1080x1920 mp4). 훅 문구·진행 막대·자막 포함.
사용: python3 tools/make_silent_reel.py <spec.json>
spec.json 예:
{"out": "폴더/2026-12-13-주제-reel.mp4",
 "hook": "하남 미사 전세 2억대, 월세 0원",
 "slides": [{"img": "폴더/...-1.png", "sub": "화면 자막", "sec": 3.5}, ...]}
- 릴스 전용형(7~10초): img 대신 {"k": "작은 제목", "v": "큰 숫자·한 줄", "d": "설명", "sub": "자막", "sec": 2.5}로 주황 글자 화면을 만듦. 2~3장 권장
- sec를 빼면 자막 길이로 자동(글자당 0.14초, 2.8~5초)
- 음성·음악 없음(무음 트랙). 저작권 문제로 음악은 넣지 않음
- 화면 구성은 make_voice_reel.py와 같음(위 진행 막대·훅 / 가운데 카드 / 아래 자막)
"""
import json, os, sys, subprocess, asyncio, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'fonts', 'PretendardVariable.woff2')
HTML = '''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:P;src:url("file://%(font)s") format("woff2");font-weight:45 920}
body{margin:0}*{box-sizing:border-box}
.f{width:1080px;height:1920px;background:#FFF4E6;font-family:P,sans-serif;color:#2B1D16;display:flex;flex-direction:column;align-items:center;word-break:keep-all}
.bar{width:960px;height:10px;margin-top:70px;display:flex;gap:10px}.bar i{flex:1;border-radius:9px;background:#E9D9C6}.bar i.on{background:#E8603C}
.hook{width:960px;height:200px;display:flex;align-items:center;font-size:66px;font-weight:900;letter-spacing:-.03em;line-height:1.18;color:#B83A22}
.card{width:960px;height:1200px;border-radius:28px;overflow:hidden;box-shadow:0 8px 30px rgba(43,29,22,.12)}.card img{width:100%%;height:100%%;display:block}
.big{width:100%%;height:100%%;background:#E8603C;color:#fff;display:flex;flex-direction:column;justify-content:center;padding:80px;gap:28px}
.big .k{font-size:44px;font-weight:800;color:#2B1D16}.big .v{font-size:130px;font-weight:900;line-height:1.08;letter-spacing:-.04em}.big .d{font-size:52px;font-weight:800;line-height:1.3}
.sub{width:960px;flex:1;display:flex;align-items:center;justify-content:center;text-align:center;font-size:50px;font-weight:800;line-height:1.35;padding:0 10px}
.sub span{background:#2B1D16;color:#fff;padding:14px 28px;border-radius:18px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
</style></head><body><div class="f"><div class="bar">%(bar)s</div><div class="hook">%(hook)s</div>
<div class="card">%(body)s</div><div class="sub"><span>%(sub)s</span></div></div></body></html>'''
async def frames(spec, outdir):
    from playwright.async_api import async_playwright
    exe = next((p for p in ['/usr/bin/google-chrome', '/usr/bin/chromium'] if os.path.exists(p)), None)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920}); out = []; n = len(spec['slides'])
        for i, s in enumerate(spec['slides']):
            bar = ''.join('<i class="on"></i>' if k <= i else '<i></i>' for k in range(n))
            if 'img' in s:
                body = '<img src="file://%s">' % os.path.abspath(s['img'])
            else:
                body = '<div class="big"><div class="k">%s</div><div class="v">%s</div><div class="d">%s</div></div>' % (s.get('k', ''), s.get('v', ''), s.get('d', ''))
            h = HTML % dict(font=FONT, bar=bar, hook=spec['hook'], body=body, sub=s['sub'])
            hp = os.path.join(outdir, f'f{i}.html'); open(hp, 'w', encoding='utf-8').write(h)
            await pg.goto('file://' + hp); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(250)
            fp = os.path.join(outdir, f'f{i}.png'); await pg.screenshot(path=fp); out.append(fp)
        await b.close(); return out
def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    d = tempfile.mkdtemp(); fr = asyncio.run(frames(spec, d))
    lst = open(os.path.join(d, 'v.txt'), 'w'); total = 0
    for f, s in zip(fr, spec['slides']):
        sec = s.get('sec') or min(5.0, max(2.8, len(s['sub']) * 0.14))
        total += sec; lst.write(f"file '{f}'\nduration {sec:.3f}\n")
    lst.write(f"file '{fr[-1]}'\n"); lst.close()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(d, 'v.txt'),
                    '-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=44100:cl=stereo',
                    '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                    '-c:a', 'aac', '-b:a', '64k', '-shortest', '-movflags', '+faststart', spec['out']], check=True)
    print(spec['out'], f'{total:.1f}s')
main()
