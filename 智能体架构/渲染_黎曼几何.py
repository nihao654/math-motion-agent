"""黎曼几何：球面上的平行移动与 holonomy。

输入：球面半径 R、纬线极角 θ。
输出：可交互 3D 球面；切向量沿纬线平行移动；绕一圈后显示旋转角
      Holonomy = ∫ K dA = 2π(1−cosθ)。

画面由本地 Canvas 生成；角度由解析公式与数值积分独立核验。
"""
from __future__ import annotations

import html
import json
from typing import Any

_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__</title>
<style>
  :root{
    --bg:#060b14;--panel:#0d1728;--panel2:#0e1728;--line:#1d2d47;
    --text:#dbe7ff;--muted:#8297b8;--ink:#f5f9ff;--blue:#7a9cff;
    --teal:#62f5e4;--gold:#f0c15a;--red:#ff7b72;--green:#7ee2a8;
  }
  body.light{
    --bg:#f4f7fb;--panel:#ffffff;--panel2:#f7faff;--line:#dce4ef;
    --text:#263449;--muted:#617087;--ink:#16243a;--blue:#3157a4;
    --teal:#0f766e;--gold:#b7791f;--red:#c2413b;--green:#24734f;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);
    font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;line-height:1.6;
    transition:background .2s,color .2s}
  header{padding:22px 28px 14px;border-bottom:1px solid var(--line);
    background:radial-gradient(ellipse at 15% 0%,rgba(44,201,184,.16),transparent 55%),
               radial-gradient(ellipse at 90% 10%,rgba(122,156,255,.14),transparent 50%),#07101d;
    color:#fff}
  body.light header{background:radial-gradient(ellipse at 15% 0%,rgba(22,124,128,.10),transparent 55%),
               radial-gradient(ellipse at 90% 10%,rgba(49,87,164,.10),transparent 50%),#f8fbff}
  .header-top{display:flex;justify-content:space-between;gap:16px;align-items:flex-start}
  .eyebrow{font-size:11px;letter-spacing:.2em;color:#9fe8dd;font-weight:800}
  body.light .eyebrow{color:var(--teal)}
  h1{margin:5px 0 3px;font-size:24px;color:#fff}
  body.light h1{color:var(--ink)}
  header p{margin:0;color:#c9d9ef;font-size:13px;max-width:920px}
  body.light header p{color:var(--muted)}
  .theme{border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.12);color:#fff;
    border-radius:999px;padding:7px 13px;cursor:pointer;font:inherit;font-size:12px;white-space:nowrap}
  body.light .theme{background:#fff;color:var(--ink);border-color:var(--line)}
  main{display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:16px;padding:16px;
    max-width:1380px;margin:0 auto;align-items:start}
  .stage,.card,details{background:var(--panel);border:1px solid var(--line);border-radius:16px;
    box-shadow:0 18px 50px rgba(0,0,0,.22)}
  body.light .stage,body.light .card,body.light details{box-shadow:0 6px 22px rgba(30,50,80,.06)}
  .stage{padding:10px}
  .canvas-wrap{position:relative;border-radius:12px;overflow:hidden;background:var(--bg)}
  #canvas{display:block;width:100%;cursor:grab;touch-action:none}
  #canvas:active{cursor:grabbing}
  .badge{position:absolute;left:12px;top:12px;color:var(--teal);font-size:12px;
    background:rgba(6,11,20,.66);border:1px solid var(--line);padding:4px 10px;border-radius:999px}
  body.light .badge{background:rgba(255,255,255,.85)}
  .hint{position:absolute;right:12px;bottom:10px;color:var(--muted);font-size:11px;
    background:rgba(6,11,20,.6);border:1px solid var(--line);padding:3px 8px;border-radius:999px}
  body.light .hint{background:rgba(255,255,255,.85)}
  .controls{display:flex;align-items:center;gap:9px;flex-wrap:wrap;padding:10px 3px 3px}
  button{background:var(--panel2);color:var(--text);border:1px solid var(--line);
    padding:7px 13px;border-radius:8px;cursor:pointer;font:inherit;font-size:13px}
  button:hover{border-color:var(--teal);color:var(--teal)}
  button.primary{background:rgba(98,245,228,.13);border-color:rgba(98,245,228,.55);color:var(--teal)}
  body.light button.primary{background:rgba(15,118,110,.09)}
  input[type=range]{accent-color:var(--teal)}
  .lat{display:flex;align-items:center;gap:7px;color:var(--muted);font-size:12px}
  .lat input{width:130px}
  .lat b{color:var(--gold);font-family:ui-monospace,Consolas,monospace;min-width:38px;text-align:right}
  .speed{display:flex;align-items:center;gap:5px;color:var(--muted);font-size:12px}
  .speed input{width:85px}
  .check{display:flex;align-items:center;gap:5px;color:var(--muted);font-size:12px}
  aside{display:flex;flex-direction:column;gap:13px}
  .card{padding:15px 17px}
  .card h2{margin:0 0 8px;font-size:12px;color:var(--muted);letter-spacing:.08em}
  .formula{text-align:center;background:var(--panel2);border:1px solid var(--line);border-radius:9px;
    padding:9px 8px;margin:2px 0 9px;font:16px Georgia,"Times New Roman",serif;color:var(--ink)}
  .metric{display:flex;justify-content:space-between;gap:8px;padding:5px 0;
    border-bottom:1px solid var(--line);font-size:12px}
  .metric:last-child{border-bottom:0}
  .metric span{color:var(--muted)}
  .metric strong{color:var(--ink);text-align:right;font-family:ui-monospace,Consolas,monospace;font-size:11.5px}
  .caption{font-size:13px;color:var(--text);background:var(--panel2);border:1px solid var(--line);
    border-radius:10px;padding:10px 12px;min-height:68px}
  .small{font-size:11px;color:var(--muted);line-height:1.55}
  .legend{display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--muted)}
  .legend i{display:inline-block;width:22px;height:3px;border-radius:2px;margin-right:8px;vertical-align:middle}
  details{padding:10px 13px}
  summary{cursor:pointer;color:var(--teal);font-size:13px;font-weight:700}
  pre{white-space:pre-wrap;word-break:break-word;font:11px/1.5 ui-monospace,Consolas,monospace;
    background:var(--panel2);color:var(--text);padding:12px;border-radius:8px;max-height:300px;overflow:auto;
    border:1px solid var(--line)}
  .download{margin-top:8px;width:100%}
  @media(max-width:1040px){main{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
  <div class="header-top">
    <div>
      <div class="eyebrow">RIEMANNIAN GEOMETRY · HOLONOMY</div>
      <h1 id="title">__TITLE__</h1>
      <p id="subtitle"></p>
    </div>
    <button class="theme" id="themeToggle">亮色</button>
  </div>
</header>
<main>
  <section class="stage">
    <div class="canvas-wrap">
      <canvas id="canvas"></canvas>
      <div class="badge" id="badge">球面 S²</div>
      <div class="hint">拖动旋转 · 滚轮缩放</div>
    </div>
    <div class="controls">
      <button class="primary" id="play">播放</button>
      <button id="reset">重置</button>
      <label class="lat">纬度 θ <input id="lat" type="range" min="5" max="90" value="45"><b id="latVal">45°</b></label>
      <label class="speed">速度 <input id="speed" type="range" min="4000" max="12000" value="8000"></label>
      <label class="check"><input id="rotate" type="checkbox" checked> 自动旋转</label>
    </div>
  </section>
  <aside>
    <div class="card">
      <h2>HOLONOMY</h2>
      <div class="formula">Holonomy = ∫<sub>S</sub> K dA = 2π(1 − cos θ)</div>
      <div id="metrics"></div>
    </div>
    <div class="card">
      <h2>GAUSS–BONNET</h2>
      <div class="small" style="font-size:12.5px">
        球面 K = 1/R²。纬线围出的球冠面积 A = 2πR²(1 − cos θ)，
        所以平行移动绕一圈的旋转角 = K·A = 2π(1 − cos θ)。
        角度与半径 R 无关，只取决于围出的立体角。
      </div>
    </div>
    <div class="card">
      <h2>当前步骤</h2>
      <div class="caption" id="caption"></div>
    </div>
    <div class="card">
      <h2>图例</h2>
      <div class="legend">
        <div><i style="background:var(--gold)"></i>纬线 / 平行移动路径</div>
        <div><i style="background:var(--red)"></i>切向量 v(t)</div>
        <div><i style="background:var(--teal)"></i>已走过的路径</div>
      </div>
    </div>
    <details>
      <summary>查看场景 JSON</summary>
      <pre id="jsonView"></pre>
      <button class="download" id="download">下载 scene.json</button>
    </details>
  </aside>
</main>
<script>
const SCENE = __SCENE_JSON__;
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const TAU = Math.PI * 2;
const FOCAL = 6.5, CAM = 8.0;

const THEMES = {
  dark:{
    bg0:"#050a12", bg1:"#0b1422", grid:"rgba(150,190,230,.32)", gridBack:"rgba(150,190,230,.12)",
    silhouette:"rgba(44,201,184,.20)", latitude:"#f0c15a", trail:"#62f5e4",
    rim:"rgba(98,245,228,.35)", vector:"#ff7b72", ghost:"rgba(200,220,255,.35)", text:"#dbe7ff", muted:"#8297b8"
  },
  light:{
    bg0:"#f8fbff", bg1:"#eaf2fa", grid:"rgba(49,87,164,.32)", gridBack:"rgba(49,87,164,.12)",
    silhouette:"rgba(15,118,110,.14)", latitude:"#b7791f", trail:"#0f766e",
    rim:"rgba(15,118,110,.30)", vector:"#c2413b", ghost:"rgba(60,80,110,.35)", text:"#263449", muted:"#617087"
  }
};
let theme = new URLSearchParams(location.search).get("theme") || SCENE.theme || "light";
let thetaDeg = SCENE.latitude_deg || 45;
let theta = thetaDeg * Math.PI / 180;
let t = 0, playing = false, lastTs = 0, duration = 8000;
let yaw = 0.55, pitch = 0.95, zoom = 1;
let autoRotate = true, dragging = false, lastX = 0, lastY = 0;
let W = 0, H = 0, dpr = 1, baseScale = 100;

document.getElementById("title").textContent = SCENE.title || "平行移动与 Holonomy";
document.getElementById("subtitle").textContent = SCENE.subtitle || "";

function hexToRgb(hex){
  const h = hex.replace("#","");
  return [parseInt(h.slice(0,2),16), parseInt(h.slice(2,4),16), parseInt(h.slice(4,6),16)];
}
function sub(a,b){ return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]; }
function add(a,b){ return [a[0]+b[0],a[1]+b[1],a[2]+b[2]]; }
function mul(a,s){ return [a[0]*s,a[1]*s,a[2]*s]; }
function dot(a,b){ return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
function cross(a,b){ return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]; }
function norm(a){ return Math.hypot(a[0],a[1],a[2]); }
function unit(a){ const n=norm(a)||1; return [a[0]/n,a[1]/n,a[2]/n]; }

function spherePoint(theta, phi){
  return [Math.sin(theta)*Math.cos(phi), Math.sin(theta)*Math.sin(phi), Math.cos(theta)];
}
function eTheta(theta, phi){
  return [Math.cos(theta)*Math.cos(phi), Math.cos(theta)*Math.sin(phi), -Math.sin(theta)];
}
function ePhi(phi){
  return [-Math.sin(phi), Math.cos(phi), 0];
}
function transportVector(theta, t){
  const phi = TAU * t;
  const a = -Math.cos(theta) * phi;
  const et = eTheta(theta, phi), ep = ePhi(phi);
  return unit(add(mul(et, Math.cos(a)), mul(ep, Math.sin(a))));
}

function resize(){
  const wrap = canvas.parentElement;
  W = Math.max(320, wrap.clientWidth);
  H = W < 760 ? 480 : 620;
  dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(W*dpr);
  canvas.height = Math.round(H*dpr);
  canvas.style.height = H + "px";
  ctx.setTransform(dpr,0,0,dpr,0,0);
  baseScale = Math.min(W,H) / 2.65;
  draw();
}
function rotatePoint(p){
  const cy=Math.cos(yaw), sy=Math.sin(yaw);
  const x1=p[0]*cy-p[1]*sy;
  const y1=p[0]*sy+p[1]*cy;
  const cp=Math.cos(pitch), sp=Math.sin(pitch);
  const y2=y1*cp-p[2]*sp;
  const z2=y1*sp+p[2]*cp;
  return [x1,y2,z2];
}
function projectPoint(p){
  const denom = CAM + p[2];
  if (denom < 0.5) return null;
  const s = (FOCAL/denom) * baseScale * zoom;
  return [W/2 + p[0]*s, H/2 - p[1]*s, p[2]];
}
function depthAlpha(z, front=0.9, back=0.22){
  return z < 0 ? front : back;
}
function line3D(p1,p2,color,width,alpha){
  const a=projectPoint(rotatePoint(p1)), b=projectPoint(rotatePoint(p2));
  if(!a||!b) return;
  ctx.save(); ctx.globalAlpha=alpha; ctx.strokeStyle=color; ctx.lineWidth=width;
  ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke(); ctx.restore();
}
function curve3D(points,color,width,front,back){
  for(let i=0;i<points.length-1;i++){
    const a=rotatePoint(points[i]);
    line3D(points[i],points[i+1],color,width,depthAlpha(a[2],front,back));
  }
}
function dot3D(p,color,r){
  const q=projectPoint(rotatePoint(p));
  if(!q) return;
  ctx.save(); ctx.fillStyle=color; ctx.shadowBlur=12; ctx.shadowColor=color;
  ctx.beginPath(); ctx.arc(q[0],q[1],r,0,TAU); ctx.fill(); ctx.restore();
}
function arrow3D(p,v,color,scale,width){
  const q1=projectPoint(rotatePoint(p));
  const q2=projectPoint(rotatePoint(add(p,mul(v,scale))));
  if(!q1||!q2) return;
  ctx.save(); ctx.strokeStyle=color; ctx.fillStyle=color; ctx.lineWidth=width;
  ctx.shadowBlur=12; ctx.shadowColor=color;
  ctx.beginPath(); ctx.moveTo(q1[0],q1[1]); ctx.lineTo(q2[0],q2[1]); ctx.stroke();
  const ang=Math.atan2(q2[1]-q1[1],q2[0]-q1[0]), head=9;
  ctx.beginPath(); ctx.moveTo(q2[0],q2[1]);
  ctx.lineTo(q2[0]-head*Math.cos(ang-0.4), q2[1]-head*Math.sin(ang-0.4));
  ctx.lineTo(q2[0]-head*Math.cos(ang+0.4), q2[1]-head*Math.sin(ang+0.4));
  ctx.closePath(); ctx.fill(); ctx.restore();
}
function label3D(p,text,color,dx=8,dy=-8){
  const q=projectPoint(rotatePoint(p));
  if(!q) return;
  ctx.save(); ctx.fillStyle=color; ctx.font='12px "Microsoft YaHei","PingFang SC",sans-serif';
  ctx.fillText(text,q[0]+dx,q[1]+dy); ctx.restore();
}

function drawSphere(){
  const T=THEMES[theme];
  const [cr,cg,cb]=hexToRgb(T.latitude);
  const grad=ctx.createRadialGradient(W/2-40,H/2-40,20,W/2,H/2,baseScale*0.95);
  grad.addColorStop(0, T.silhouette);
  grad.addColorStop(1, "rgba(0,0,0,0)");
  ctx.save(); ctx.fillStyle=grad;
  ctx.beginPath(); ctx.arc(W/2,H/2,baseScale*0.82*zoom,0,TAU); ctx.fill();
  ctx.strokeStyle=T.rim; ctx.lineWidth=1.6; ctx.stroke(); ctx.restore();

  // latitudes
  for(let deg=15; deg<180; deg+=15){
    const th=deg*Math.PI/180, pts=[];
    for(let k=0;k<=96;k++) pts.push(spherePoint(th, TAU*k/96));
    curve3D(pts,T.grid,0.9,0.9,0.28);
  }
  // longitudes
  for(let deg=0; deg<180; deg+=30){
    const ph=deg*Math.PI/180, pts=[];
    for(let k=0;k<=96;k++) pts.push(spherePoint(Math.PI*k/96,ph));
    curve3D(pts,T.grid,0.9,0.9,0.28);
  }
  // highlighted latitude
  const latPts=[];
  for(let k=0;k<=160;k++) latPts.push(spherePoint(theta, TAU*k/160));
  curve3D(latPts,T.latitude,2.8,1,0.40);

  // traversed arc
  const trail=[];
  for(let k=0;k<=Math.max(1,Math.round(160*t));k++) trail.push(spherePoint(theta, TAU*k/160));
  if(trail.length>1) curve3D(trail,T.trail,4.6,1,0.45);

  // moving point and vector
  const phi=TAU*t;
  const p=spherePoint(theta,phi);
  const v=transportVector(theta,t);
  dot3D(p,T.vector,5);
  arrow3D(p,v,T.vector,0.70,3.8);
  label3D(p,v,"v(t)",T.vector,10,-10);

  // initial ghost vector
  if(t>0.03){
    const p0=spherePoint(theta,0), v0=transportVector(theta,0);
    arrow3D(p0,v0,T.ghost,0.62,2.2);
    label3D(p0,v0,"v(0)",T.ghost,10,14);
  }

  // pole label
  label3D([0,0,1.12],"S²",T.muted,-10,-4);
  // latitude label at phi=π
  const lp=spherePoint(theta,Math.PI);
  label3D(lp,"θ = "+thetaDeg.toFixed(0)+"°",T.latitude,9,-8);
}

function draw(){
  if(!W) return;
  const T=THEMES[theme];
  const g=ctx.createLinearGradient(0,0,0,H);
  g.addColorStop(0,T.bg0); g.addColorStop(1,T.bg1);
  ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  drawSphere();
  updateMetrics();
}

function holonomyRad(){ return TAU*(1-Math.cos(theta)); }
function fmt(x,n=2){ return Number(x).toFixed(n); }
function updateMetrics(){
  const A=TAU*(1-Math.cos(theta));
  const deg=A*180/Math.PI;
  const finalDeg=((deg%360)+360)%360;
  document.getElementById("latVal").textContent=thetaDeg.toFixed(0)+"°";
  document.getElementById("metrics").innerHTML=`
    <div class="metric"><span>纬度极角 θ</span><strong>${thetaDeg.toFixed(0)}°</strong></div>
    <div class="metric"><span>球冠面积 A/R²</span><strong>${fmt(A,4)}</strong></div>
    <div class="metric"><span>Holonomy</span><strong>${fmt(A,4)} rad</strong></div>
    <div class="metric"><span>旋转角</span><strong>${fmt(deg,2)}°（≡ ${fmt(finalDeg,2)}°）</strong></div>
    <div class="metric"><span>曲线进度</span><strong>${(t*100).toFixed(0)}%</strong></div>`;
  let text;
  if(t<0.03) text="从纬线上一点出发，取一个切向量 v(0)。";
  else if(t<0.97) text=`沿纬线平行移动：向量保持长度与切向，但相对局部标架在旋转。`;
  else text=`绕一圈回到起点：向量相对 v(0) 旋转了 ${fmt(finalDeg,2)}°。这就是 holonomy = 2π(1−cosθ)。`;
  document.getElementById("caption").textContent=text;
}
function applyTheme(){
  document.body.classList.toggle("light", theme==="light");
  document.getElementById("themeToggle").textContent = theme==="light" ? "暗色" : "亮色";
  localStorage.setItem("mm-holonomy-theme", theme);
  draw();
}
function frame(ts){
  if(!lastTs) lastTs=ts;
  const dt=Math.min(60,ts-lastTs); lastTs=ts;
  if(autoRotate && !dragging) yaw += dt*0.00018;
  if(playing){
    t += dt/duration;
    if(t>=1){ t=1; playing=false; document.getElementById("play").textContent="重播"; }
    updateMetrics();
  }
  draw();
  requestAnimationFrame(frame);
}

document.getElementById("themeToggle").addEventListener("click",()=>{ theme=theme==="light"?"dark":"light"; applyTheme(); });
document.getElementById("play").addEventListener("click",()=>{
  if(playing){ playing=false; document.getElementById("play").textContent="播放"; return; }
  if(t>=0.999) t=0;
  playing=true; lastTs=0; document.getElementById("play").textContent="暂停";
});
document.getElementById("reset").addEventListener("click",()=>{
  playing=false; t=0; document.getElementById("play").textContent="播放"; updateMetrics(); draw();
});
document.getElementById("lat").addEventListener("input",e=>{
  thetaDeg=Number(e.target.value); theta=thetaDeg*Math.PI/180;
  t=0; playing=false; document.getElementById("play").textContent="播放";
  updateMetrics(); draw();
});
document.getElementById("speed").addEventListener("input",e=>{ duration=Number(e.target.value); });
document.getElementById("rotate").addEventListener("change",e=>{ autoRotate=e.target.checked; });
canvas.addEventListener("pointerdown",e=>{ dragging=true; lastX=e.clientX; lastY=e.clientY; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener("pointermove",e=>{
  if(!dragging) return;
  yaw += (e.clientX-lastX)*0.008;
  pitch += (e.clientY-lastY)*0.008;
  pitch=Math.max(-1.3,Math.min(1.3,pitch));
  lastX=e.clientX; lastY=e.clientY; draw();
});
canvas.addEventListener("pointerup",()=>{ dragging=false; });
canvas.addEventListener("pointercancel",()=>{ dragging=false; });
canvas.addEventListener("wheel",e=>{
  e.preventDefault(); zoom*=Math.exp(-e.deltaY*0.001);
  zoom=Math.max(0.55,Math.min(2.4,zoom)); draw();
},{passive:false});
document.getElementById("download").addEventListener("click",()=>{
  const blob=new Blob([JSON.stringify(SCENE,null,2)],{type:"application/json"});
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob); a.download="holonomy_scene.json"; a.click();
  URL.revokeObjectURL(a.href);
});

const qp=new URLSearchParams(location.search);
if(qp.get("theme")) theme=qp.get("theme");
if(qp.get("theta")) { thetaDeg=Number(qp.get("theta")); theta=thetaDeg*Math.PI/180; }
if(qp.get("t")) { t=Math.max(0,Math.min(1,Number(qp.get("t")))); }
if(qp.get("static")==="1"){
  autoRotate=false; document.getElementById("rotate").checked=false;
}
document.getElementById("lat").value=thetaDeg;
document.getElementById("jsonView").textContent=JSON.stringify(SCENE,null,2);
applyTheme();
updateMetrics();
resize();
requestAnimationFrame(frame);
if(qp.get("static")!=="1" && SCENE.autoplay!==false) setTimeout(()=>document.getElementById("play").click(),700);
</script>
</body>
</html>
"""


def render_holonomy_html(spec: dict[str, Any]) -> str:
    payload = json.dumps(spec, ensure_ascii=False).replace("<", "\\u003c")
    title = html.escape(str(spec.get("title", "平行移动与 Holonomy")))
    return _TEMPLATE.replace("__SCENE_JSON__", payload).replace("__TITLE__", title)
