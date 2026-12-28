"""키네틱 릴스(2026-12-26 새 기본 형식): 풀스크린 큰 글자 + 1.5초 안팎 장면 전환 + 직접 그린 부동산 배경 + 루프 엔딩.
사용: python3 tools/make_kinetic_reel.py <spec.json> [--still]
spec 예:
{"out": "폴더/YYYY-MM-DD-주제-reel.mp4",
 "src": "출처 · 기관 자료명(날짜) · 보도",
 "bg": "rail",   # 주제별 배경: city(기본, 공고·통계) / rail(교통) / key(전세·계약·이사) / coin(세금·대출·지원금) / doc(판례·서류·퀴즈)
 "scenes": [
  {"type": "hook",   "theme": "o", "l1": "3호선이", "l2": "하남까지?", "sub": "언제 타는지 10초 정리", "sec": 1.5},
  {"type": "big",    "theme": "c", "k": "작은 제목", "v": "큰 한 줄", "d": "설명", "sec": 1.7},
  {"type": "strike", "theme": "c", "k": "청년 나이", "old": "만 34세", "new": "만 39세", "d": "설명", "sec": 1.8},
  {"type": "count",  "theme": "d", "k": "보증금 기준", "pre": "수도권 ", "from": 3, "to": 4, "dec": 0, "unit": "억", "d": "설명", "sec": 1.8},
  {"type": "two",    "theme": "d", "k1": "착공 목표", "v1": "2027", "k2": "개통 목표", "v2": "2032", "sec": 1.8},
  {"type": "map",    "theme": "c", "km": 11.7, "from": "오금", "to": "하남시청", "n": 7, "k": "오금역 → 하남시청역", "d": "새 역 6곳", "sec": 1.9},
  {"type": "cta",    "theme": "d", "v": "하남 사는<br>친구한테<br><y>보내주세요</y>", "d": "정리본은 댓글에 \\"정리\\"", "loop": "그래서 3호선이 하남까지…", "sec": 1.7}
 ]}
- theme: o 주황 / c 크림 / d 어두움(창문 불빛). 배경은 직접 그린 아파트 스카이라인(+크레인)이 천천히 흐름 — 남의 사진 안 씀
- 텍스트 안 <y>..</y>는 노랑, <r>..</r>는 빨강 강조
- 7~12초 권장, 첫 장면은 hook, 마지막은 cta(loop 문구가 첫 화면 질문으로 이어지게)
- 첫 장면(hook)은 0초 프레임부터 글자가 다 보임(썸네일 비지 않게, 2026-12-28) — 큰 글자가 살짝 커졌다 줄어드는 효과. Buffer 업로드 시 video.metadata.thumbnailOffset 1200도 함께 지정
- --still: 장면마다 중간 프레임 PNG만 저장(<out>-sN.png)
"""
import json, os, sys, subprocess, html as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tx(s): return str(s).replace('<y>', '<span class="y">').replace('</y>', '</span>').replace('<r>', '<span class="r">').replace('</r>', '</span>')
CSS = '''
.sc{position:absolute;left:0;top:0;width:1080px;height:1920px;display:none;flex-direction:column;justify-content:flex-start;padding:430px 90px 0;overflow:hidden}
.o{background:#E8603C;color:#fff}.c{background:#FFF4E6}.d{background:#2B1D16;color:#FFF4E6}
.sc>*{position:relative;z-index:2}.sc>.sky{position:absolute;left:0;bottom:0;z-index:0}.sc>.mot{position:absolute;left:0;bottom:0;z-index:1}
.h1{font-size:170px;font-weight:900;letter-spacing:-.05em;line-height:1.05}.h2{font-size:116px;font-weight:900;letter-spacing:-.04em;line-height:1.1}
.m{font-size:56px;font-weight:800;line-height:1.3}.y{color:#FFB547}.r{color:#B83A22}.o .r{color:#2B1D16}.w{display:inline-block}
.k{font-size:52px;font-weight:800;margin-bottom:18px}.o .k{color:#2B1D16}.c .k{color:#B83A22}
.strike{position:relative;display:inline-block;opacity:.7}.strike i{position:absolute;left:-6px;top:52%;height:14px;background:#FFB547;border-radius:7px}
.map{position:relative;height:300px;margin:40px 0}.ln{position:absolute;left:40px;top:120px;height:26px;background:#E8603C;border-radius:13px}
.st{position:absolute;top:104px;width:58px;height:58px;border-radius:50%;background:#fff;border:12px solid #E8603C}.lb{position:absolute;top:196px;font-size:44px;font-weight:900;white-space:nowrap}
#src{position:absolute;left:70px;right:70px;bottom:110px;font-size:26px;font-weight:600;line-height:1.4;z-index:5;background:rgba(255,244,230,.92);color:#6B5648;padding:10px 20px;border-radius:14px}
'''
SKY = '''function rnd(seed){let x=seed;return()=>{x=(x*16807)%2147483647;return x/2147483647}}
function skyline(fill,win,winOn,seed,crane){const r=rnd(seed);let g='',x=-40;
 while(x<1400){const w=90+r()*110,h=380+r()*620,y=1920-h;g+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`;
  for(let wy=y+40;wy<1880;wy+=70)for(let wx=x+18;wx<x+w-30;wx+=42){if(r()<winOn)g+=`<rect x="${wx}" y="${wy}" width="20" height="30" rx="3" fill="${win}"/>`}
  if(r()<0.35)g+=`<rect x="${x+w/2-4}" y="${y-60}" width="8" height="60" fill="${fill}"/>`;x+=w+8+r()*20}
 if(crane)g+=`<g fill="none" stroke="${fill}" stroke-width="14"><path d="M980 1920V900"/><path d="M700 920H1260"/><path d="M980 900L760 920M980 900L1200 920"/><path d="M760 920V1060"/></g><rect x="735" y="1060" width="50" height="40" fill="${fill}"/>`;
 return `<svg class="sky" width="1400" height="1920" viewBox="0 0 1400 1920">${g}</svg>`}
function punch(id,t,a,d){const x=pr(t,a,a+d),el=$(id);el.style.opacity=1;el.style.transform=`scale(${1.12-0.12*eo(x)})`}
const MOT={
 key:(f,h)=>`<circle cx="0" cy="0" r="62" fill="none" stroke="${f}" stroke-width="34"/><rect x="58" y="-16" width="190" height="32" rx="8" fill="${f}"/><rect x="180" y="10" width="28" height="52" fill="${f}"/><rect x="224" y="10" width="24" height="38" fill="${f}"/>`,
 coin:(f,h)=>`<circle r="92" fill="${f}"/><circle r="70" fill="none" stroke="${h}" stroke-width="9"/><path d="M-38 -26L-19 30L0 -20L19 30L38 -26M-46 0H46" fill="none" stroke="${h}" stroke-width="10" stroke-linejoin="round"/>`,
 doc:(f,h)=>`<rect x="-80" y="-105" width="160" height="210" rx="14" fill="${f}"/><path d="M-50 -60H50M-50 -20H50M-50 20H20" stroke="${h}" stroke-width="12" stroke-linecap="round"/><circle cx="42" cy="66" r="20" fill="none" stroke="${h}" stroke-width="8"/>`};
function motif(kind,f,h){
 if(kind==='rail')return `<svg class="mot" data-k="rail" width="1080" height="1920" viewBox="0 0 1080 1920"><rect x="0" y="1560" width="1080" height="18" fill="${f}"/><g id="x">${[0,1,2].map(i=>`<g transform="translate(${-1000+i*330} 1400)"><rect width="316" height="150" rx="26" fill="${f}"/>${[0,1,2,3].map(k=>`<rect x="${26+k*70}" y="32" width="50" height="52" rx="8" fill="${h}"/>`).join('')}<circle cx="70" cy="152" r="16" fill="${f}"/><circle cx="246" cy="152" r="16" fill="${f}"/></g>`).join('')}</g></svg>`;
 if(!MOT[kind])return '';
 return `<svg class="mot" data-k="${kind}" width="1080" height="1920" viewBox="0 0 1080 1920">${[[190,1330,-18,1],[800,1250,14,1.15],[500,1500,-8,.9]].map(([x,y,r,c])=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${c})">${MOT[kind](f,h)}</g>`).join('')}</svg>`}
document.addEventListener('DOMContentLoaded',()=>{const P={o:['#D4512F','#FFB547',.25],c:['#F1E1CC','#FFFFFF',0],d:['#3A2A21','#FFB547',.35]};
 document.querySelectorAll('.sc').forEach((el,i)=>{const k=el.dataset.th;const [f,w,on]=P[k];const M={o:['#BE4425','#F6A98F'],c:['#E3CBAA','#FFF4E6'],d:['#57443A','#FFB547']}[k];el.insertAdjacentHTML('afterbegin',skyline(f,w,on,1234+i*77,i%2==0)+motif(BG,M[0],M[1]))})});'''
def build(spec):
    sc, js, t = [], [], 0.0
    for i, s in enumerate(spec['scenes']):
        a, d = t, float(s.get('sec', 1.7)); t += d; th = s.get('theme', 'c'); p = f's{i}'
        ty = s['type']
        if ty == 'hook':
            body = f'<div class="h1"><span class="w" id="{p}a">{tx(s["l1"])}</span><br><span class="w" id="{p}b">{tx(s.get("l2",""))}</span></div><div class="m" id="{p}c" style="margin-top:40px;{"color:#2B1D16" if th=="o" else ""}">{tx(s.get("sub",""))}</div>'
            js.append(f"punch('{p}a',t,{a},0.45);punch('{p}b',t,{a+0.1},0.5);show('{p}c',t,{a-1},0.01);")
        elif ty == 'big':
            body = f'<div class="k" id="{p}a">{tx(s.get("k",""))}</div><div class="h2" id="{p}b">{tx(s["v"])}</div><div class="m" id="{p}c" style="margin-top:40px">{tx(s.get("d",""))}</div>'
            js.append(f"show('{p}a',t,{a},0.25);pop('{p}b',t,{a+0.1},0.4);show('{p}c',t,{a+0.6},0.3);")
        elif ty == 'strike':
            body = f'<div class="k" id="{p}a">{tx(s.get("k",""))}</div><div class="h2" id="{p}b"><span class="strike">{tx(s["old"])}<i id="{p}i"></i></span></div><div class="h1" id="{p}c" style="margin-top:20px">{tx(s["new"])}</div><div class="m" id="{p}d" style="margin-top:40px">{tx(s.get("d",""))}</div>'
            js.append(f"show('{p}a',t,{a},0.25);show('{p}b',t,{a+0.1},0.3);$('{p}i').style.width=(eo(pr(t,{a+0.45},{a+0.75}))*100+4)+'%';pop('{p}c',t,{a+0.7},0.4);show('{p}d',t,{a+1.1},0.3);")
        elif ty == 'count':
            dec = int(s.get('dec', 0))
            body = f'<div class="k" id="{p}a">{tx(s.get("k",""))}</div><div class="h1">{H.escape(s.get("pre",""))}<span id="{p}n">0</span>{H.escape(s.get("unit",""))}</div><div class="m" id="{p}c" style="margin-top:40px">{tx(s.get("d",""))}</div>'
            js.append(f"show('{p}a',t,{a},0.25);count('{p}n',t,{a+0.1},0.8,{s['from']},{s['to']},x=>x.toFixed({dec}));show('{p}c',t,{a+0.8},0.3);")
        elif ty == 'two':
            body = f'<div class="m" id="{p}a">{tx(s["k1"])}</div><div class="h1 y" id="{p}b">{tx(s["v1"])}</div><div class="m" id="{p}c" style="margin-top:60px">{tx(s["k2"])}</div><div class="h1" id="{p}d">{tx(s["v2"])}</div>'
            js.append(f"show('{p}a',t,{a},0.25);pop('{p}b',t,{a+0.1},0.4);show('{p}c',t,{a+0.7},0.25);pop('{p}d',t,{a+0.8},0.45);")
        elif ty == 'map':
            n = int(s.get('n', 7)); xs = [20 + round(830 * k / (n - 1)) for k in range(n)]
            dots = ''.join(f'<div class="st" id="{p}d{k}" style="left:{x}px"></div>' for k, x in enumerate(xs))
            body = f'<div class="h2"><span id="{p}n">0</span>km</div><div class="m r" id="{p}a">{tx(s.get("k",""))}</div><div class="map"><div class="ln" id="{p}l"></div>{dots}<div class="lb" style="left:0">{tx(s["from"])}</div><div class="lb" style="right:60px">{tx(s["to"])}</div></div><div class="m" id="{p}c">{tx(s.get("d",""))}</div>'
            js.append(f"show('{p}a',t,{a+0.05},0.3);count('{p}n',t,{a+0.1},0.9,0,{s['km']},x=>x.toFixed(1));$('{p}l').style.width=(40+820*eo(pr(t,{a+0.1},{a+1.0})))+'px';" +
                      ''.join(f"(()=>{{const x=pr(t,{a+0.1+k*0.12},{a+0.3+k*0.12});$('{p}d{k}').style.transform=`scale(${{x<=0?0:bo(x)}})`}})();" for k in range(n)) +
                      f"show('{p}c',t,{a+1.0},0.3);")
        elif ty == 'cta':
            body = f'<div class="h2" id="{p}a">{tx(s["v"])}</div><div class="m" id="{p}b" style="margin-top:50px">{tx(s.get("d",""))}</div><div class="m" id="{p}c" style="margin-top:30px;color:#E8603C">{tx(s.get("loop",""))}</div>'
            js.append(f"pop('{p}a',t,{a},0.45);show('{p}b',t,{a+0.6},0.3);show('{p}c',t,{a+max(0.9,d-0.6)},0.35);")
        else:
            raise SystemExit('unknown type ' + ty)
        sc.append((a, t, p, th, body))
    html = '<!doctype html><html><head><meta charset="utf-8"><!--BASE--><style>' + CSS + '</style></head><body>'
    html += ''.join(f'<div class="sc {th}" data-th="{th}" id="{p}">{b}</div>' for a, e, p, th, b in sc)
    html += f'<div id="src">{tx(spec.get("src",""))}</div><script>const BG={json.dumps(spec.get("bg","city"))};\n{SKY}\nconst SC={json.dumps([[a, e, p] for a, e, p, th, b in sc])};\n'
    html += 'function draw(t){for(const [a,b,id] of SC){$(id).style.display=(t>=a&&t<b)?"flex":"none"}document.querySelectorAll(".sky").forEach(e=>e.style.transform=`translateX(${-t*28}px)`);document.querySelectorAll(".mot").forEach(e=>{if(e.dataset.k==="rail")e.querySelector("#x").setAttribute("transform",`translate(${(t*420)%2200} 0)`);else e.style.transform=`translateY(${Math.sin(t*2.2)*22}px)`});' + ''.join(f'if(t>={a}&&t<{e}){{{j}}}' for (a, e, p, th, b), j in zip(sc, js)) + '}</script></body></html>'
    return html, t, [(a + e) / 2 + 0.25 for a, e, p, th, b in sc]
def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    html, dur, mids = build(spec)
    hp = spec['out'][:-4] + '.scene.html'; open(hp, 'w', encoding='utf-8').write(html)
    cmd = ['python3', os.path.join(ROOT, 'tools', 'make_motion_reel.py'), hp, spec['out'], f'{dur:.2f}']
    if '--still' in sys.argv: cmd += ['--still', ','.join(f'{m:.2f}' for m in mids)]
    subprocess.run(cmd, check=True); os.remove(hp)
    print(spec['out'], f'{dur:.1f}s')
main()
