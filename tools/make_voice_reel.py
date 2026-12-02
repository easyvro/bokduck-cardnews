"""카드뉴스 PNG + 내레이션 원고 → 음성·자막이 들어간 릴스(1080x1920 mp4).
사용: python3 tools/make_voice_reel.py <spec.json>
spec.json 예:
{"out": "폴더/2026-12-03-주제-reel.mp4",
 "hook": "월 62만원, 이수역 1분 청년주택",
 "slides": [{"img": "폴더/...-1.png", "say": "읽을 문장(숫자는 한글로)", "sub": "화면 자막(숫자 그대로)"}, ...]}
- 음성: 오프라인 TTS(sherpa-onnx + mimic3 한국어 kss 모델, GitHub에서 받음). 처음 실행 때 자동 설치
- 화면: 위 훅 문구 + 진행 막대 / 가운데 카드 / 아래 자막. 글꼴 Pretendard
"""
import json, os, sys, subprocess, wave, asyncio, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'fonts', 'PretendardVariable.woff2')
MD = '/tmp/tts/vits-mimic3-ko_KO-kss_low'
def ensure_tts():
    try:
        import sherpa_onnx  # noqa
        v = __import__('sherpa_onnx').__version__ if hasattr(__import__('sherpa_onnx'), '__version__') else ''
    except ImportError:
        v = None
    if v is None or v.startswith('2.'):
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'sherpa-onnx==1.12.40'], check=True)
    if not os.path.exists(MD + '/ko_KO-kss_low.onnx'):
        os.makedirs('/tmp/tts', exist_ok=True)
        subprocess.run('curl -sL -o /tmp/tts/ko.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-mimic3-ko_KO-kss_low.tar.bz2 && tar xjf /tmp/tts/ko.tar.bz2 -C /tmp/tts', shell=True, check=True)
def tts_all(lines, outdir):
    import sherpa_onnx, numpy as np
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
        model=MD + '/ko_KO-kss_low.onnx', tokens=MD + '/tokens.txt', data_dir=MD + '/espeak-ng-data'), num_threads=2))
    t = sherpa_onnx.OfflineTts(cfg); res = []
    for i, s in enumerate(lines):
        a = t.generate(s, sid=0, speed=1.05)
        pcm = (np.clip(np.array(a.samples), -1, 1) * 32767).astype('<i2')
        p = os.path.join(outdir, f'a{i}.wav'); w = wave.open(p, 'wb')
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(a.sample_rate); w.writeframes(pcm.tobytes()); w.close()
        res.append((p, len(pcm) / a.sample_rate))
    return res
HTML = '''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:P;src:url("file://%(font)s") format("woff2");font-weight:45 920}
body{margin:0}*{box-sizing:border-box}
.f{width:1080px;height:1920px;background:#FFF4E6;font-family:P,sans-serif;color:#2B1D16;display:flex;flex-direction:column;align-items:center;word-break:keep-all}
.bar{width:960px;height:10px;margin-top:70px;display:flex;gap:10px}.bar i{flex:1;border-radius:9px;background:#E9D9C6}.bar i.on{background:#E8603C}
.hook{width:960px;height:200px;display:flex;align-items:center;font-size:66px;font-weight:900;letter-spacing:-.03em;line-height:1.18;color:#B83A22}
.card{width:960px;height:1200px;border-radius:28px;overflow:hidden;box-shadow:0 8px 30px rgba(43,29,22,.12)}.card img{width:100%%;height:100%%;display:block}
.sub{width:960px;flex:1;display:flex;align-items:center;justify-content:center;text-align:center;font-size:50px;font-weight:800;line-height:1.35;padding:0 10px}
.sub span{background:#2B1D16;color:#fff;padding:14px 28px;border-radius:18px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
</style></head><body><div class="f"><div class="bar">%(bar)s</div><div class="hook">%(hook)s</div>
<div class="card"><img src="file://%(img)s"></div><div class="sub"><span>%(sub)s</span></div></div></body></html>'''
async def frames(spec, outdir):
    from playwright.async_api import async_playwright
    exe = next((p for p in ['/usr/bin/google-chrome', '/usr/bin/chromium'] if os.path.exists(p)), None)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920}); out = []; n = len(spec['slides'])
        for i, s in enumerate(spec['slides']):
            bar = ''.join('<i class="on"></i>' if k <= i else '<i></i>' for k in range(n))
            h = HTML % dict(font=FONT, bar=bar, hook=spec['hook'], img=os.path.abspath(s['img']), sub=s['sub'])
            hp = os.path.join(outdir, f'f{i}.html'); open(hp, 'w', encoding='utf-8').write(h)
            await pg.goto('file://' + hp); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(250)
            fp = os.path.join(outdir, f'f{i}.png'); await pg.screenshot(path=fp); out.append(fp)
        await b.close(); return out
def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    ensure_tts(); d = tempfile.mkdtemp()
    aud = tts_all([s['say'] for s in spec['slides']], d)
    fr = asyncio.run(frames(spec, d))
    lst = open(os.path.join(d, 'v.txt'), 'w'); alst = open(os.path.join(d, 'a.txt'), 'w')
    for i, (f, (a, dur)) in enumerate(zip(fr, aud)):
        seg = dur + 0.6
        lst.write(f"file '{f}'\nduration {seg:.3f}\n")
        sil = os.path.join(d, f's{i}.wav')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', a, '-af', f'apad=whole_dur={seg:.3f}', '-ar', '22050', '-ac', '1', sil], check=True)
        alst.write(f"file '{sil}'\n")
    lst.write(f"file '{fr[-1]}'\n"); lst.close(); alst.close()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(d, 'v.txt'),
                    '-f', 'concat', '-safe', '0', '-i', os.path.join(d, 'a.txt'),
                    '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                    '-af', 'loudnorm=I=-16:TP=-1.5', '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-ac', '2',
                    '-shortest', '-movflags', '+faststart', spec['out']], check=True)
    print(spec['out'])
main()
