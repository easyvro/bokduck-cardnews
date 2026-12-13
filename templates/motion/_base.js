const cl=x=>Math.max(0,Math.min(1,x)), pr=(t,a,b)=>cl((t-a)/(b-a));
const eo=x=>1-Math.pow(1-x,3), bo=x=>{const c1=1.9,c3=c1+1;return x<=0?0:1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const $=id=>document.getElementById(id);
function show(id,t,a,d=0.45,dy=60){const e=eo(pr(t,a,a+d)),el=$(id);el.style.opacity=e;el.style.transform=`translateY(${(1-e)*dy}px)`;return e}
function pop(id,t,a,d=0.5){const x=pr(t,a,a+d),el=$(id);el.style.opacity=cl(x*3);el.style.transform=`scale(${x<=0?0.6:0.6+0.4*bo(x)})`;return x}
function hide(id,t,a,d=0.3){const e=pr(t,a,a+d),el=$(id);if(e>0){el.style.opacity=Math.min(+el.style.opacity||1,1-e)}}
function won(man){man=Math.round(man);const e=Math.floor(man/10000),m=man%10000;return (e?e+'억 ':'')+(m?m.toLocaleString('ko-KR')+'만':'')+'원'}
const LOGO='<svg viewBox="0 0 184 184" width="52" height="52"><g transform="translate(-22 -8)"><path fill="#FFB547" d="M140 102 C168 96 194 100 197 114 C199 128 176 134 140 136Z"/><path fill="#E8603C" d="M86 20 C93 15 103 15 110 20 L158 56 C163 60 166 66 166 72 V166 C166 177 157 186 146 186 H50 C39 186 30 177 30 166 V72 C30 66 33 60 38 56Z"/><circle fill="#2B1D16" cx="120" cy="92" r="11"/></g></svg>';
document.addEventListener('DOMContentLoaded',()=>{const d=document.createElement('div');d.id='deco';d.style.cssText='position:absolute;right:-160px;bottom:220px;width:760px;height:760px;opacity:.055;z-index:-1';d.innerHTML=LOGO.replace('width="52" height="52"','width="760" height="760"');document.body.prepend(d);
const r=document.createElement('div');r.id='ring';r.style.cssText='position:absolute;left:-220px;top:900px;width:520px;height:520px;border-radius:50%;border:40px solid #FFB547;opacity:.12;z-index:-1';document.body.prepend(r)});
function deco(t){const d=$('deco'),r=$('ring');if(d)d.style.transform=`translateY(${Math.sin(t*0.8)*24}px) rotate(${Math.sin(t*0.5)*4}deg)`;if(r)r.style.transform=`scale(${1+0.06*Math.sin(t*1.1)}) translateX(${t*6}px)`}
document.addEventListener('DOMContentLoaded',()=>{const w=document.createElement('div');w.id='wipe';w.style.cssText='position:absolute;left:0;top:0;width:1080px;height:1920px;background:#E8603C;z-index:50;transform:translateX(-110%);display:flex;align-items:center;justify-content:center';w.innerHTML=LOGO.replace('width="52" height="52"','width="220" height="220"').replace('fill="#E8603C"','fill="#FFF4E6"');document.body.appendChild(w)});
function wipe(t,a,d=0.5){const x=pr(t,a,a+d),w=$('wipe');if(!w)return x;const e=x<0.5?eo(x*2)*0.5:0.5+(1-Math.pow(1-(x-0.5)*2,3))*0.5;w.style.transform=`translateX(${-110+220*e}%)`;return x}
function count(id,t,a,d,from,to,fmt){const k=eo(pr(t,a,a+d));$(id).textContent=fmt(from+(to-from)*k)}
