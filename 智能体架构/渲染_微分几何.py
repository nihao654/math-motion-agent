"""微分几何：螺旋面 ↔ 悬链面的等距变形。

曲面由参数方程在本地 Canvas 生成；证明步骤与曲面变形同步。
右侧数值面板用有限差分复算 E、F、G、H 和曲线长度。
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
    --bg:#080c12; --panel:#101923; --panel2:#0c141d; --line:rgba(148,163,184,.16);
    --text:#e9f0f8; --muted:#93a4b8; --ink:#f5f9ff; --accent:#59e3ff;
    --gold:#c400ff; --pink:#59e3ff; --green:#49e0c2;
  }
  body.light{
    --bg:#f7f8fa; --panel:#ffffff; --panel2:#f1f4f7; --line:#d7dfe7;
    --text:#1b2733; --muted:#556675; --ink:#111c28; --accent:#3c5488;
    --gold:#b2182b; --pink:#00a087; --green:#00a087;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);
    font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;line-height:1.6;
    transition:background .2s,color .2s}
  header{padding:22px 28px 14px;border-bottom:1px solid var(--line);
    background:radial-gradient(ellipse at 15% 0%,rgba(89,227,255,.10),transparent 55%),
               radial-gradient(ellipse at 90% 10%,rgba(196,0,255,.08),transparent 50%),#07101d}
  body.light header{background:#ffffff;border-bottom:1px solid var(--line)}
  .header-top{display:flex;justify-content:space-between;gap:16px;align-items:flex-start}
  .eyebrow{font-size:11px;letter-spacing:.2em;color:var(--accent);font-weight:800}
  header h1{margin:5px 0 3px;font-size:25px;color:var(--ink);letter-spacing:.01em}
  header p{margin:0;color:var(--muted);font-size:13px;max-width:900px}
  .theme{border:1px solid var(--line);background:var(--panel);color:var(--text);
    padding:7px 13px;border-radius:999px;cursor:pointer;font:inherit;font-size:12px;white-space:nowrap}
  .theme:hover{border-color:var(--accent);color:var(--accent)}
  main{display:grid;grid-template-columns:minmax(0,1fr) 370px;gap:16px;padding:16px;
    max-width:1380px;margin:0 auto;align-items:start}
  .stage,.card,details{background:var(--panel);border:1px solid var(--line);border-radius:16px;
    box-shadow:0 18px 50px rgba(0,0,0,.20)}
  body.light .stage, body.light .card, body.light details{box-shadow:0 6px 22px rgba(30,50,80,.06)}
  .stage{padding:10px}
  .canvas-wrap{position:relative;border-radius:12px;overflow:hidden;background:var(--bg)}
  #canvas{display:block;width:100%;cursor:grab;touch-action:none}
  #canvas:active{cursor:grabbing}
  .badge{position:absolute;left:12px;top:12px;color:var(--accent);font-size:12px;
    background:rgba(6,11,20,.66);border:1px solid var(--line);padding:4px 10px;border-radius:999px}
  body.light .badge{background:rgba(255,255,255,.82)}
  .hint{position:absolute;right:12px;bottom:10px;color:var(--muted);font-size:11px;
    background:rgba(6,11,20,.6);border:1px solid var(--line);padding:3px 8px;border-radius:999px}
  body.light .hint{background:rgba(255,255,255,.82)}
  .controls{display:flex;align-items:center;gap:9px;flex-wrap:wrap;padding:10px 3px 3px}
  button{background:var(--panel2);color:var(--text);border:1px solid var(--line);
    padding:7px 13px;border-radius:8px;cursor:pointer;font:inherit;font-size:13px}
  button:hover{border-color:var(--accent);color:var(--accent)}
  button.primary{background:rgba(89,227,255,.13);border-color:rgba(89,227,255,.55);color:var(--accent)}
  body.light button.primary{background:rgba(0,114,178,.10)}
  input[type=range]{accent-color:var(--accent)}
  #tSlider{flex:1;min-width:130px}
  .tlabel{font:700 12px ui-monospace,Consolas,monospace;color:var(--accent);min-width:70px;text-align:center}
  .check{display:flex;align-items:center;gap:5px;color:var(--muted);font-size:12px}
  aside{display:flex;flex-direction:column;gap:13px}
  .card{padding:15px 17px}
  .card h2{margin:0 0 8px;font-size:13px;color:var(--muted);letter-spacing:.06em;
    display:flex;justify-content:space-between;align-items:center;gap:8px}
  .problem{font-size:13px;color:var(--text);line-height:1.75;overflow-wrap:anywhere}
  .problem strong{color:var(--ink)}
  .badge2{font-size:11px;color:var(--accent);border:1px solid var(--line);border-radius:999px;padding:2px 8px}
  .step{display:flex;gap:9px;padding:8px 9px;border:1px solid transparent;border-radius:10px;
    cursor:pointer;transition:background .15s,border-color .15s}
  .step:hover{background:var(--panel2)}
  .step.active{background:var(--panel2);border-color:var(--accent)}
  .step .num{width:21px;height:21px;border-radius:50%;background:var(--panel2);border:1px solid var(--line);
    display:grid;place-items:center;font:800 11px ui-monospace,Consolas,monospace;color:var(--muted);flex:none;margin-top:2px}
  .step.active .num{background:var(--accent);color:var(--bg);border-color:var(--accent)}
  .step strong{display:block;font-size:12.5px;color:var(--ink);margin-bottom:2px}
  .step .body{font-size:11.5px;color:var(--muted);line-height:1.65;overflow-wrap:anywhere;word-break:break-word}
  .step.active .body{color:var(--text)}
  .metric{display:flex;justify-content:space-between;gap:8px;padding:5px 0;
    border-bottom:1px solid var(--line);font-size:12px}
  .metric:last-child{border-bottom:0}
  .metric span{color:var(--muted)}
  .metric strong{color:var(--ink);text-align:right;font-family:ui-monospace,Consolas,monospace;font-size:11.5px}
  table{width:100%;border-collapse:collapse;font-size:11px;margin-top:8px}
  th,td{border-bottom:1px solid var(--line);padding:4px 3px;text-align:right;
    font-family:ui-monospace,Consolas,monospace}
  th{color:var(--muted);font-weight:700}
  th:first-child,td:first-child{text-align:left}
  tr.current td{background:rgba(89,227,255,.10);color:var(--ink);font-weight:700}
  .equation{background:var(--panel2);border:1px solid var(--line);border-radius:9px;
    padding:10px 12px;margin:7px 0;text-align:center;
    font:16px Georgia,"Times New Roman",serif;color:var(--ink)}
  .small{font-size:11px;color:var(--muted);line-height:1.6}
  details{padding:10px 13px}
  summary{cursor:pointer;color:var(--accent);font-size:13px;font-weight:700}
  pre{white-space:pre-wrap;word-break:break-word;font:11px/1.5 ui-monospace,Consolas,monospace;
    background:var(--bg);color:var(--text);padding:12px;border-radius:8px;max-height:300px;overflow:auto;
    border:1px solid var(--line)}
  .download{margin-top:8px;width:100%}
  @media(max-width:1040px){main{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
  <div class="header-top">
    <div>
      <div class="eyebrow">DIFFERENTIAL GEOMETRY · ISOMETRIC DEFORMATION</div>
      <h1 id="title">螺旋面 ↔ 悬链面：等距变形</h1>
      <p id="subtitle">经典题目：证明螺旋面与悬链面之间存在等距变形，并说明两者都是极小曲面。拖动 t，右侧证明步骤与数值会跟着曲面一起变化。</p>
    </div>
    <button class="theme" id="themeToggle">亮色</button>
  </div>
</header>
<main>
  <section class="stage">
    <div class="canvas-wrap">
      <canvas id="canvas"></canvas>
      <div class="badge" id="badge">t = 0 · 螺旋面</div>
      <div class="hint">拖动旋转 · 滚轮缩放</div>
    </div>
    <div class="controls">
      <button class="primary" id="play">播放变形</button>
      <button id="reset">重置</button>
      <input type="range" id="tSlider" min="0" max="1000" value="0">
      <span class="tlabel" id="tLabel">t = 0.00</span>
      <label class="check"><input type="checkbox" id="autoRotate" checked> 自动旋转</label>
      <label class="check"><input type="checkbox" id="showTangents"> 切向量</label>
    </div>
  </section>
  <aside>
    <div class="card problem">
      <h2>经典题目</h2>
      <p><strong>证明：</strong>螺旋面与悬链面之间存在等距变形，且两者都是极小曲面。</p>
      <p class="small">思路：构造单参数曲面族 X(u,v,t)，证明第一基本形式与 t 无关；再验证平均曲率 H=0。</p>
    </div>
    <div class="card">
      <h2>证明步骤 <span class="badge2" id="stepBadge">1 / 5</span></h2>
      <div id="steps"></div>
    </div>
    <div class="card">
      <h2>程序复算</h2>
      <div id="metrics"></div>
      <table>
        <thead><tr><th>t</th><th>E</th><th>F</th><th>G</th></tr></thead>
        <tbody id="formBody"></tbody>
      </table>
      <div class="small">有限差分复算；解析值 E=G=cosh²v，F=0，与 t 无关。</div>
    </div>
    <div class="card">
      <h2>为什么是等距</h2>
      <div class="equation">ds² = cosh²v (du² + dv²)</div>
      <div class="small">第一基本形式不随 t 变化，所以长度、角度、面积都被保持；高亮曲线的长度 L(t) 应恒定。</div>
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
const FAM = SCENE.family;
const SAMPLE = SCENE.samplePoint;
const TAU = Math.PI * 2;

const THEMES = {
  dark: {bg0:"#050a12", bg1:"#0b1422", grid:"rgba(150,180,220,.16)",
    axis:"#6f86a8", wire:"rgba(255,255,255,.10)", curve:"#59e3ff",
    curveGlow:"#59e3ff", tanU:"#c400ff", tanV:"#49e0c2", text:"#e9f0f8", point:"#ffffff"},
  light: {bg0:"#ffffff", bg1:"#f8fbfd", grid:"rgba(23,34,46,.16)",
    axis:"#7890a8", wire:"rgba(40,70,100,.14)", curve:"#b2182b",
    curveGlow:"#b2182b", tanU:"#3c5488", tanV:"#111c28", text:"#1b2733", point:"#111c28"}
};
let theme = new URLSearchParams(location.search).get("theme") || SCENE.theme || localStorage.getItem("mm-theme") || "dark";
let W=0,H=0,dpr=1,baseScale=100;
let t=0, playing=false, duration=5200, lastTs=0, raf=null;
let autoRotate=true, dragging=false, showTangents=false;
let yaw=0.60, pitch=1.20, zoom=1;
let lastX=0,lastY=0;
let L0=null;

const LIGHT=(()=>{const v=[-0.45,-0.6,-1];const n=Math.hypot(...v);return v.map(x=>x/n)})();

document.getElementById("title").textContent = SCENE.title || "螺旋面与悬链面";
document.getElementById("subtitle").textContent = SCENE.subtitle || "";

function hexToRgb(hex){const h=(hex||"#0072b2").replace("#","");return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]}
function mixColor(a,b,t){
  const A=hexToRgb(a),B=hexToRgb(b);
  return [Math.round(A[0]+(B[0]-A[0])*t),Math.round(A[1]+(B[1]-A[1])*t),Math.round(A[2]+(B[2]-A[2])*t)];
}
function sub(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]}
function add(a,b,c){return [a[0]+b[0]+(c?c[0]:0),a[1]+b[1]+(c?c[1]:0),a[2]+b[2]+(c?c[2]:0)]}
function scale(a,s){return [a[0]*s,a[1]*s,a[2]*s]}
function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]}
function cross(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]}
function norm(a){return Math.hypot(...a)}
function normalize(a){const n=norm(a)||1;return [a[0]/n,a[1]/n,a[2]/n]}
function dist(a,b){return norm(sub(a,b))}

function surfacePoint(u,v,tn){
  const tt=tn*Math.PI/2, ct=Math.cos(tt), st=Math.sin(tt);
  const sh=Math.sinh(v), ch=Math.cosh(v);
  return [
    ct*sh*Math.sin(u) + st*ch*Math.cos(u),
    -ct*sh*Math.cos(u) + st*ch*Math.sin(u),
    u*ct + v*st
  ];
}
function derivs(u,v,tn,eps=1e-4){
  const p=surfacePoint(u,v,tn);
  const Xu=scale(sub(surfacePoint(u+eps,v,tn),surfacePoint(u-eps,v,tn)),1/(2*eps));
  const Xv=scale(sub(surfacePoint(u,v+eps,tn),surfacePoint(u,v-eps,tn)),1/(2*eps));
  return {p,Xu,Xv};
}
function firstForm(u,v,tn){
  const d=derivs(u,v,tn);
  return {E:dot(d.Xu,d.Xu), F:dot(d.Xu,d.Xv), G:dot(d.Xv,d.Xv)};
}
function secondForm(u,v,tn,eps=1e-3){
  const d=derivs(u,v,tn,eps);
  const p=surfacePoint(u,v,tn);
  const Xuu=scale(add(surfacePoint(u+eps,v,tn),surfacePoint(u-eps,v,tn),scale(p,-2)),1/(eps*eps));
  const Xvv=scale(add(surfacePoint(u,v+eps,tn),surfacePoint(u,v-eps,tn),scale(p,-2)),1/(eps*eps));
  const Xuv=scale(sub(
    sub(surfacePoint(u+eps,v+eps,tn),surfacePoint(u+eps,v-eps,tn)),
    sub(surfacePoint(u-eps,v+eps,tn),surfacePoint(u-eps,v-eps,tn))
  ),1/(4*eps*eps));
  const n=normalize(cross(d.Xu,d.Xv));
  return {L:dot(Xuu,n),M:dot(Xuv,n),N:dot(Xvv,n)};
}
function meanCurvature(u,v,tn){
  const f=firstForm(u,v,tn), s=secondForm(u,v,tn);
  const den=2*(f.E*f.G-f.F*f.F)||1;
  return (f.E*s.N - 2*f.F*s.M + f.G*s.L)/den;
}
function curveLength(tn){
  const v=SCENE.curveV, u0=SCENE.curveUMin, u1=SCENE.curveUMax, n=220;
  let L=0, prev=surfacePoint(u0,v,tn);
  for(let i=1;i<=n;i++){
    const u=u0+(u1-u0)*i/n, p=surfacePoint(u,v,tn);
    L+=dist(prev,p); prev=p;
  }
  return L;
}
function stageFromT(x){
  if(x<0.12) return 0;
  if(x<0.37) return 1;
  if(x<0.62) return 2;
  if(x<0.87) return 3;
  return 4;
}

function resize(){
  const wrap=canvas.parentElement;
  W=Math.max(320,wrap.clientWidth);
  H=W<760?470:620;
  dpr=window.devicePixelRatio||1;
  canvas.width=Math.round(W*dpr); canvas.height=Math.round(H*dpr);
  canvas.style.height=H+"px";
  ctx.setTransform(dpr,0,0,dpr,0,0);
  baseScale=Math.min(W,H)/6.2;
  draw();
}
function rotatePoint(p){
  const cy=Math.cos(yaw),sy=Math.sin(yaw);
  const x1=p[0]*cy-p[1]*sy;
  const y1=p[0]*sy+p[1]*cy;
  const cp=Math.cos(pitch),sp=Math.sin(pitch);
  const y2=y1*cp-p[2]*sp;
  const z2=y1*sp+p[2]*cp;
  return [x1,y2,z2];
}
function projectPoint(p){
  const denom=8.5+p[2];
  if(denom<0.6) return null;
  const s=(6.5/denom)*baseScale*zoom;
  return [W/2+p[0]*s,H/2-p[1]*s];
}
function drawCurve(points,color,width,glow){
  const pts=points.map(p=>projectPoint(rotatePoint(p))).filter(Boolean);
  if(pts.length<2) return;
  ctx.save(); ctx.strokeStyle=color; ctx.lineWidth=width; ctx.lineJoin="round"; ctx.lineCap="round";
  if(glow){ctx.shadowBlur=14;ctx.shadowColor=color}
  ctx.beginPath(); pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y)); ctx.stroke(); ctx.restore();
}
function drawArrow(p1,p2,color,width){
  const a=projectPoint(rotatePoint(p1)), b=projectPoint(rotatePoint(p2));
  if(!a||!b) return;
  ctx.save(); ctx.strokeStyle=color; ctx.fillStyle=color; ctx.lineWidth=width;
  ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke();
  const ang=Math.atan2(b[1]-a[1],b[0]-a[0]), head=8;
  ctx.beginPath(); ctx.moveTo(b[0],b[1]);
  ctx.lineTo(b[0]-head*Math.cos(ang-0.4),b[1]-head*Math.sin(ang-0.4));
  ctx.lineTo(b[0]-head*Math.cos(ang+0.4),b[1]-head*Math.sin(ang+0.4));
  ctx.closePath(); ctx.fill(); ctx.restore();
  ctx.save(); ctx.fillStyle=color; ctx.font='12px "Microsoft YaHei","PingFang SC",sans-serif';
  ctx.fillText(color===THEMES[theme].tanU?"X_u":"X_v",b[0]+7,b[1]-7); ctx.restore();
}
function draw(){
  if(!W) return;
  const T=THEMES[theme];
  const g=ctx.createLinearGradient(0,0,0,H);
  g.addColorStop(0,T.bg0); g.addColorStop(1,T.bg1);
  ctx.fillStyle=g; ctx.fillRect(0,0,W,H);

  const tt=t*Math.PI/2;
  const U=FAM.uSegments, V=FAM.vSegments;
  const rows=[];
  for(let i=0;i<=U;i++){
    const u=FAM.uMin+(FAM.uMax-FAM.uMin)*i/U, row=[];
    for(let j=0;j<=V;j++){
      const v=FAM.vMin+(FAM.vMax-FAM.vMin)*j/V;
      row.push(surfacePoint(u,v,t));
    }
    rows.push(row);
  }

  const items=[];
  for(let i=0;i<U;i++){
    for(let j=0;j<V;j++){
      const face=[rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]];
      const pts=face.map(rotatePoint);
      const n=normalize(cross(sub(pts[1],pts[0]),sub(pts[3],pts[0])));
      const depth=(pts[0][2]+pts[1][2]+pts[2][2]+pts[3][2])/4;
      const light=Math.abs(dot(n,LIGHT));
      items.push({pts,depth,light});
    }
  }
  items.sort((a,b)=>b.depth-a.depth);

  const COL = theme==="light" ? Object.assign({}, SCENE.colors, SCENE.light_colors||{}) : SCENE.colors;
  const base=mixColor(COL.helicoid,COL.catenoid,t);
  for(const item of items){
    const screen=item.pts.map(projectPoint);
    if(screen.some(p=>!p)) continue;
    const ambient = theme==="light" ? 0.62 : 0.25;
    const bright=ambient+(1-ambient)*item.light;
    ctx.beginPath();
    screen.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
    ctx.closePath();
    ctx.fillStyle=`rgba(${Math.round(base[0]*bright)},${Math.round(base[1]*bright)},${Math.round(base[2]*bright)},0.94)`;
    ctx.fill();
    ctx.strokeStyle=T.wire; ctx.lineWidth=0.55; ctx.stroke();
  }

  // 少量参数曲线，帮助观察网格被等距地“弯”过去
  const uIdx=[0,Math.floor(U/2),U], vIdx=[0,Math.floor(V/2),V];
  for(const i of uIdx){
    const curve=[];
    for(let j=0;j<=V;j++){
      const v=FAM.vMin+(FAM.vMax-FAM.vMin)*j/V;
      curve.push(surfacePoint(FAM.uMin+(FAM.uMax-FAM.uMin)*i/U,v,t));
    }
    drawCurve(curve,T.grid,1.0,false);
  }
  for(const j of vIdx){
    const curve=[];
    for(let i=0;i<=U;i++){
      const u=FAM.uMin+(FAM.uMax-FAM.uMin)*i/U;
      curve.push(surfacePoint(u,FAM.vMin+(FAM.vMax-FAM.vMin)*j/V,t));
    }
    drawCurve(curve,T.grid,1.0,false);
  }

  // 高亮曲线：等距变形下长度不变
  const curve=[];
  for(let k=0;k<=220;k++){
    const u=SCENE.curveUMin+(SCENE.curveUMax-SCENE.curveUMin)*k/220;
    curve.push(surfacePoint(u,SCENE.curveV,t));
  }
  drawCurve(curve,T.curve,stageFromT(t)>=3?3:2.0,true);

  // 切向量
  if(showTangents || stageFromT(t)===1){
    const d=derivs(SAMPLE.u,SAMPLE.v,t);
    const p=d.p, su=normalize(d.Xu), sv=normalize(d.Xv);
    drawArrow(p,[p[0]+su[0]*0.9,p[1]+su[1]*0.9,p[2]+su[2]*0.9],T.tanU,2.6);
    drawArrow(p,[p[0]+sv[0]*0.9,p[1]+sv[1]*0.9,p[2]+sv[2]*0.9],T.tanV,2.6);
    const ps=projectPoint(rotatePoint(p));
    if(ps){
      ctx.save(); ctx.fillStyle=T.point; ctx.shadowBlur=10; ctx.shadowColor=T.point;
      ctx.beginPath(); ctx.arc(ps[0],ps[1],4,0,TAU); ctx.fill(); ctx.restore();
    }
  }
}

function fmt(x,n=3){
  if(!Number.isFinite(x)) return "—";
  if(Math.abs(x)<1e-9) return "0";
  return x.toFixed(n);
}
function renderSteps(){
  const box=document.getElementById("steps");
  box.innerHTML=SCENE.steps.map((s,i)=>`
    <div class="step" data-i="${i}">
      <div class="num">${i+1}</div>
      <div><strong>${s.title}</strong><div class="body">${s.body}</div></div>
    </div>`).join("");
  box.querySelectorAll(".step").forEach(el=>{
    el.addEventListener("click",()=>{
      playing=false;
      t=SCENE.steps[Number(el.dataset.i)].t;
      document.getElementById("tSlider").value=Math.round(t*1000);
      updateUI(); draw();
    });
  });
}
function renderFormTable(){
  const body=document.getElementById("formBody");
  const rows=[0,0.5,1];
  body.innerHTML=rows.map(tn=>{
    const f=firstForm(SAMPLE.u,SAMPLE.v,tn);
    return `<tr data-t="${tn}"><td>${tn===0?"0":tn===0.5?"π/4":"π/2"}</td>
      <td>${fmt(f.E)}</td><td>${fmt(f.F)}</td><td>${fmt(f.G)}</td></tr>`;
  }).join("");
}
function renderMetrics(){
  const f=firstForm(SAMPLE.u,SAMPLE.v,t);
  const H=meanCurvature(SAMPLE.u,SAMPLE.v,t);
  const L=curveLength(t);
  if(L0===null) L0=curveLength(0);
  const dL=Math.abs(L-L0);
  const hText=Math.abs(H)<2e-3?"≈ 0":fmt(H);
  document.getElementById("metrics").innerHTML=`
    <div class="metric"><span>E（取样点）</span><strong>${fmt(f.E,4)}</strong></div>
    <div class="metric"><span>F</span><strong>${fmt(f.F,4)}</strong></div>
    <div class="metric"><span>G</span><strong>${fmt(f.G,4)}</strong></div>
    <div class="metric"><span>平均曲率 H</span><strong>${hText}</strong></div>
    <div class="metric"><span>高亮曲线长度 L(t)</span><strong>${fmt(L,4)}</strong></div>
    <div class="metric"><span>|L(t) − L(0)|</span><strong>${dL.toExponential(2)}</strong></div>`;
  document.querySelectorAll("#formBody tr").forEach(tr=>{
    tr.classList.toggle("current", Math.abs(Number(tr.dataset.t)-t)<0.12);
  });
}
function updateUI(){
  const stage=stageFromT(t);
  document.querySelectorAll(".step").forEach((el,i)=>el.classList.toggle("active",i===stage));
  document.getElementById("stepBadge").textContent=`${stage+1} / ${SCENE.steps.length}`;
  document.getElementById("tLabel").textContent=`t = ${t.toFixed(2)}`;
  document.getElementById("tSlider").value=Math.round(t*1000);
  const badge=document.getElementById("badge");
  if(t<0.03) badge.textContent="t = 0 · 螺旋面";
  else if(t>0.97) badge.textContent="t = π/2 · 悬链面";
  else badge.textContent=`t = ${t.toFixed(2)} · 等距变形中`;
  renderMetrics();
}
function applyTheme(){
  document.body.classList.toggle("light",theme==="light");
  document.getElementById("themeToggle").textContent=theme==="light"?"暗色":"亮色";
  localStorage.setItem("mm-theme",theme);
}
function frame(ts){
  if(!lastTs) lastTs=ts;
  const dt=Math.min(60,ts-lastTs);
  lastTs=ts;
  if(autoRotate && !dragging) yaw+=dt*0.00022;
  if(playing){
    t+=dt/duration;
    if(t>=1){t=1;playing=false;document.getElementById("play").textContent="重播";}
    updateUI();
  }
  draw();
  requestAnimationFrame(frame);
}

document.getElementById("themeToggle").addEventListener("click",()=>{
  theme=theme==="light"?"dark":"light"; applyTheme(); draw();
});
document.getElementById("play").addEventListener("click",()=>{
  if(playing){playing=false;document.getElementById("play").textContent="播放变形";return}
  if(t>=0.999) t=0;
  playing=true; lastTs=0; document.getElementById("play").textContent="暂停";
});
document.getElementById("reset").addEventListener("click",()=>{
  playing=false; t=0; yaw=0.60; pitch=1.20; zoom=1;
  document.getElementById("play").textContent="播放变形";
  updateUI(); draw();
});
document.getElementById("tSlider").addEventListener("input",e=>{
  playing=false; document.getElementById("play").textContent="播放变形";
  t=Math.max(0,Math.min(1,Number(e.target.value)/1000));
  updateUI(); draw();
});
document.getElementById("autoRotate").addEventListener("change",e=>{autoRotate=e.target.checked});
document.getElementById("showTangents").addEventListener("change",e=>{showTangents=e.target.checked;draw()});
canvas.addEventListener("pointerdown",e=>{
  dragging=true;lastX=e.clientX;lastY=e.clientY;canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener("pointermove",e=>{
  if(!dragging)return;
  yaw+=(e.clientX-lastX)*0.008;
  pitch+=(e.clientY-lastY)*0.008;
  pitch=Math.max(-1.25,Math.min(1.25,pitch));
  lastX=e.clientX;lastY=e.clientY;draw();
});
canvas.addEventListener("pointerup",()=>{dragging=false});
canvas.addEventListener("pointercancel",()=>{dragging=false});
canvas.addEventListener("wheel",e=>{
  e.preventDefault();
  zoom*=Math.exp(-e.deltaY*0.001);
  zoom=Math.max(0.55,Math.min(2.5,zoom));
  draw();
},{passive:false});
document.getElementById("download").addEventListener("click",()=>{
  const blob=new Blob([JSON.stringify(SCENE,null,2)],{type:"application/json"});
  const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="diffgeom_scene.json";a.click();
  URL.revokeObjectURL(a.href);
});

const qp=new URLSearchParams(location.search);
if(qp.has("theme")) theme=qp.get("theme");
if(qp.has("t")) t=Math.max(0,Math.min(1,Number(qp.get("t"))));
if(qp.has("yaw")) yaw=Number(qp.get("yaw"));
if(qp.has("pitch")) pitch=Number(qp.get("pitch"));
if(qp.has("zoom")) zoom=Number(qp.get("zoom"));
if(qp.get("static")==="1"){
  autoRotate=false;
  document.getElementById("autoRotate").checked=false;
}
applyTheme();
renderSteps();
renderFormTable();
document.getElementById("jsonView").textContent=JSON.stringify(SCENE,null,2);
updateUI();
resize();
if(qp.get("static")!=="1" && SCENE.autoplay!==false){
  setTimeout(()=>document.getElementById("play").click(),700);
}
requestAnimationFrame(frame);
</script>
</body>
</html>
"""


def render_diffgeom_html(spec: dict[str, Any]) -> str:
    payload = json.dumps(spec, ensure_ascii=False).replace("<", "\\u003c")
    title = html.escape(str(spec.get("title", "螺旋面与悬链面")))
    return _TEMPLATE.replace("__SCENE_JSON__", payload).replace("__TITLE__", title)
