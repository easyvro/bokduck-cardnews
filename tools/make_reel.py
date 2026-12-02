"""카드뉴스 PNG(1080x1350)들을 인스타 릴스용 9:16 영상(1080x1920 mp4)으로 변환.
사용: python3 tools/make_reel.py <출력.mp4> <png1> <png2> ... [--sec 3]
- 크림색(#FFF4E6) 배경 가운데에 카드를 놓고, 장마다 SEC초 + 0.4초 페이드 전환
- 음원 없음(무음 트랙 포함). 저작권 문제로 음악은 넣지 않음
"""
import sys, subprocess
args = sys.argv[1:]
sec = 3.0
if '--sec' in args:
    i = args.index('--sec'); sec = float(args[i+1]); del args[i:i+2]
out, imgs = args[0], args[1:]
fade = 0.4
inputs, filt = [], []
for k, p in enumerate(imgs):
    d = sec + (0.5 if k == 0 else 0) + fade
    inputs += ['-loop', '1', '-t', f'{d}', '-i', p]
    filt.append(f'[{k}:v]scale=1080:1350,pad=1080:1920:0:285:color=0xFFF4E6,setsar=1,fps=30,format=yuv420p[v{k}]')
cur, off = 'v0', sec + 0.5
for k in range(1, len(imgs)):
    nxt = f'x{k}'
    filt.append(f'[{cur}][v{k}]xfade=transition=fade:duration={fade}:offset={off}[{nxt}]')
    cur, off = nxt, off + sec
total = off + fade
n = len(imgs)
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-f', 'lavfi', '-t', f'{total}', '-i', 'anullsrc=r=44100:cl=stereo',
       '-filter_complex', ';'.join(filt), '-map', f'[{cur}]', '-map', f'{n}:a',
       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
       '-c:a', 'aac', '-b:a', '64k', '-shortest', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)
print(out)
