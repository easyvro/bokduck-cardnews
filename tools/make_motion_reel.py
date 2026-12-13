"""모션 릴스: window.draw(t)를 가진 HTML을 프레임마다 그려 1080x1920 mp4로 만듦(무음 트랙 포함).
사용: python3 tools/make_motion_reel.py <scene.html> <out.mp4> <초> [--still 초,초,...]
- HTML 안 {{FONT}}는 Pretendard 경로로 바뀜. 화면 크기 1080x1920, 30fps
- --still: 그 시각의 정지 화면만 PNG로 저장(<out>-t<초>.png) — 전체 렌더 전 확인용
- 음원은 넣지 않음(인스타 앱에서 트렌드 음원을 얹음)
"""
import os, sys, subprocess, asyncio
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'fonts', 'PretendardVariable.woff2')
FPS = 30
async def main():
    from playwright.async_api import async_playwright
    args = sys.argv[1:]
    still = None
    if '--still' in args:
        i = args.index('--still'); still = [float(x) for x in args[i + 1].split(',')]; del args[i:i + 2]
    src, out, dur = args[0], args[1], float(args[2])
    md = os.path.join(ROOT, 'templates', 'motion')
    base = '<style>' + open(os.path.join(md, '_base.css'), encoding='utf-8').read() + '</style><script>' + open(os.path.join(md, '_base.js'), encoding='utf-8').read() + '</script>'
    html = open(src, encoding='utf-8').read().replace('<!--BASE-->', base).replace('{{FONT}}', 'file://' + FONT)
    tmp_html = out + '.tmp.html'; open(tmp_html, 'w', encoding='utf-8').write(html)
    exe = next((p for p in ['/usr/bin/google-chrome', '/usr/bin/chromium'] if os.path.exists(p)), None)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.goto('file://' + os.path.abspath(tmp_html)); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
        if still:
            for t in still:
                await pg.evaluate(f'draw({t})')
                await pg.screenshot(path=f'{out}-t{t}.png')
                print(f'{out}-t{t}.png')
        else:
            part = out[:-4] + '.part.mp4'
            ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-',
                                   '-f', 'lavfi', '-t', f'{dur}', '-i', 'anullsrc=r=44100:cl=stereo',
                                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                                   '-c:a', 'aac', '-b:a', '64k', '-shortest', '-movflags', '+faststart', part], stdin=subprocess.PIPE)
            n = int(dur * FPS)
            for k in range(n):
                await pg.evaluate(f'draw({k / FPS})')
                ff.stdin.write(await pg.screenshot(type='jpeg', quality=92))
            ff.stdin.close(); rc = ff.wait()
            if rc == 0:
                os.replace(part, out); print(out, f'{dur}s')
            else:
                print('ffmpeg failed', rc)
        await b.close()
    os.remove(tmp_html)
asyncio.run(main())
