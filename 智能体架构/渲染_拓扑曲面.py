"""3D 拓扑曲面播放器。

Möbius 带、环面、球面全部由参数方程在本地 Canvas 上生成网格、旋转、
投影和着色。场景 JSON 只描述曲面类型、参数和拓扑事实，帧不经过模型。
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
  :root {
    --bg:#080c12; --panel:#101923; --panel2:#0c141d; --line:rgba(148,163,184,.16);
    --text:#e9f0f8; --muted:#93a4b8; --cyan:#59e3ff; --gold:#c400ff;
    --red:#ff6b6b; --blue:#8fc7ff; --ink:#f5f9ff;
  }
  body.light {
    --bg:#f7f8fa; --panel:#ffffff; --panel2:#f1f4f7; --line:#d7dfe7;
    --text:#1b2733; --muted:#556675; --cyan:#3c5488; --gold:#111c28;
    --red:#b2182b; --blue:#4dbbd5; --ink:#111c28;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
    font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif; line-height:1.6; }
  header { padding:24px 30px 14px; background:
    radial-gradient(ellipse at 20% 0%,rgba(89,227,255,.10),transparent 55%),
    radial-gradient(ellipse at 90% 10%,rgba(196,0,255,.08),transparent 50%),
    #07101d; border-bottom:1px solid var(--line); }
  .eyebrow { font-size:11px; letter-spacing:.2em; color:#7fe9dd; font-weight:800; }
  header h1 { margin:6px 0 4px; font-size:25px; color:var(--ink); letter-spacing:.01em; }
  header p { margin:0; color:#a9bddb; font-size:13px; max-width:980px; }
  .header-top { display:flex; justify-content:space-between; gap:16px; align-items:flex-start; }
  .theme { background:rgba(255,255,255,.04); color:var(--text); border:1px solid var(--line);
    padding:7px 13px; border-radius:999px; cursor:pointer; font:inherit; font-size:12px; white-space:nowrap; }
  .theme:hover { border-color:var(--cyan); color:var(--cyan); }
  body.light header { background:#ffffff; border-bottom:1px solid var(--line); }
  body.light header p { color:var(--muted); }
  body.light .eyebrow { color:var(--cyan); }
  body.light .tabs button { background:#fff; color:#40536d; border-color:var(--line); }
  body.light .tabs button.active { background:#eef3f7; color:var(--cyan); border-color:#b9c7d6; box-shadow:none; }
  body.light .stage, body.light .card, body.light details { box-shadow:0 6px 22px rgba(30,50,80,.06); }
  body.light .canvas-wrap { background:#f8fbff; }
  body.light .hint, body.light .badge { background:rgba(255,255,255,.85); border-color:var(--line); color:var(--muted); }
  body.light .badge { color:var(--cyan); }
  body.light button { background:#fff; color:var(--text); border-color:var(--line); }
  body.light button:hover { border-color:var(--cyan); color:var(--cyan); }
  body.light button.primary { background:#eef3f7; border-color:#b9c7d6; color:var(--cyan); }
  body.light .card h2 { color:#40536d; }
  body.light .fact { border-bottom-color:var(--line); }
  body.light .fact strong { color:var(--ink); }
  body.light .caption { background:#f7f9fc; color:var(--text); border-color:var(--line); }
  body.light .legend { color:#40536d; }
  body.light summary { color:var(--cyan); }
  body.light pre { background:#f7f9fc; color:#263449; border:1px solid var(--line); }
  .tabs { display:flex; gap:8px; flex-wrap:wrap; margin-top:14px; }
  .tabs button { background:rgba(255,255,255,.04); color:#b8cbe8;
    border:1px solid #223554; padding:7px 14px; border-radius:999px;
    cursor:pointer; font:inherit; font-size:13px; }
  .tabs button.active { background:rgba(89,227,255,.13); color:var(--cyan);
    border-color:rgba(89,227,255,.55); box-shadow:0 0 18px rgba(89,227,255,.10); }
  main { display:grid; grid-template-columns:minmax(0,1fr) 350px; gap:16px;
    padding:16px; max-width:1360px; margin:0 auto; align-items:start; }
  .stage, .card, details { background:var(--panel); border:1px solid var(--line);
    border-radius:16px; box-shadow:0 18px 50px rgba(0,0,0,.25); }
  .stage { padding:10px; }
  .canvas-wrap { position:relative; border-radius:12px; overflow:hidden; background:#060b14; }
  #canvas { display:block; width:100%; cursor:grab; touch-action:none; }
  #canvas:active { cursor:grabbing; }
  .hint { position:absolute; right:12px; bottom:10px; color:#6f86a8; font-size:11px;
    background:rgba(6,11,20,.65); border:1px solid #1a2a42; padding:3px 8px; border-radius:999px; }
  .badge { position:absolute; left:12px; top:12px; color:#bfe9e3; font-size:12px;
    background:rgba(6,11,20,.7); border:1px solid #1e3f4a; padding:4px 10px; border-radius:999px;
    letter-spacing:.06em; }
  .controls { display:flex; align-items:center; gap:9px; flex-wrap:wrap; padding:10px 3px 3px; }
  button { background:#101c30; color:#c6d8f2; border:1px solid #223554;
    padding:7px 13px; border-radius:8px; cursor:pointer; font:inherit; font-size:13px; }
  button:hover { border-color:#3b5f8f; color:#fff; }
  button.primary { background:#123c46; border-color:#1f6d70; color:#bdfcf3; }
  button.primary:hover { background:#17515a; }
  .check { display:flex; align-items:center; gap:5px; color:var(--muted); font-size:12px; }
  .check input { accent-color:#49e0c2; }
  aside { display:flex; flex-direction:column; gap:14px; }
  .card { padding:15px 17px; }
  .card h2 { margin:0 0 9px; font-size:13px; color:#9fc4e8; letter-spacing:.08em; }
  .fact { display:flex; justify-content:space-between; gap:10px; padding:6px 0;
    border-bottom:1px solid #17263d; font-size:12px; }
  .fact:last-child { border-bottom:0; }
  .fact span { color:var(--muted); }
  .fact strong { color:#eaf3ff; text-align:right; }
  .caption { font-size:13px; color:#c8d8ef; background:#0a1424;
    border:1px solid #182842; border-radius:10px; padding:10px 12px; min-height:70px; }
  .muted { color:var(--muted); font-size:11px; margin-top:8px; }
  .legend { display:flex; flex-direction:column; gap:7px; font-size:12px; color:#a9bddb; }
  .legend i { display:inline-block; width:22px; height:3px; border-radius:2px;
    margin-right:8px; vertical-align:middle; }
  details { padding:10px 13px; }
  summary { cursor:pointer; color:#8fd7ff; font-size:13px; font-weight:700; }
  pre { white-space:pre-wrap; word-break:break-word; font:11px/1.5 ui-monospace,Consolas,monospace;
    background:#04080f; color:#cfe4ff; padding:12px; border-radius:8px; max-height:320px; overflow:auto; }
  .download { margin-top:8px; width:100%; }
  @media (max-width:1020px) { main { grid-template-columns:1fr; } }
</style>
</head>
<body>
<header>
  <div class="header-top">
    <div>
      <div class="eyebrow">MATH MOTION · 3D TOPOLOGY</div>
      <h1 id="title">__TITLE__</h1>
      <p id="subtitle"></p>
    </div>
    <button class="theme" id="themeToggle">亮色</button>
  </div>
  <div class="tabs" id="tabs"></div>
</header>
<main>
  <section class="stage">
    <div class="canvas-wrap">
      <canvas id="canvas"></canvas>
      <div class="badge" id="badge">Möbius 带</div>
      <div class="hint">拖动旋转 · 滚轮缩放</div>
    </div>
    <div class="controls">
      <button class="primary" id="pause">暂停旋转</button>
      <button id="reset">重置视角</button>
      <button id="walk">沿中线走一圈</button>
      <label class="check"><input type="checkbox" id="wire" checked> 网格</label>
      <label class="check"><input type="checkbox" id="highlight" checked> 高亮曲线</label>
    </div>
  </section>
  <aside>
    <div class="card">
      <h2>拓扑事实</h2>
      <div id="facts"></div>
    </div>
    <div class="card">
      <h2>当前观察</h2>
      <div class="caption" id="caption"></div>
      <div class="muted" id="description"></div>
    </div>
    <div class="card">
      <h2>图例</h2>
      <div class="legend">
        <div><i style="background:var(--cyan)"></i>中线 / 回路 / 经线 / 赤道</div>
        <div><i style="background:var(--gold)"></i>边界 / 纬线</div>
        <div><i style="background:var(--red)"></i>法向量（走一圈会反向）</div>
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
const tabs = document.getElementById("tabs");
const LIGHT = (() => { const v=[-0.45,-0.6,-1]; const n=Math.hypot(...v); return v.map(x=>x/n); })();
const TAU = Math.PI*2;
const THEMES = {
  dark: { bg0:"#050a12", bg1:"#0b1422", wire:"rgba(180,220,255,0.10)",
    center:"#59e3ff", boundary:"#c400ff", crossStart:"rgba(255,107,107,.85)",
    cross:"rgba(225,240,255,.42)", normal:"#ff6b6b", normalLabel:"#ff9a9a",
    point:"#eafffd", glow:"#59e3ff" },
  light: { bg0:"#ffffff", bg1:"#f8fbfd", wire:"rgba(40,70,100,.14)",
    center:"#3c5488", boundary:"#111c28", crossStart:"rgba(178,24,43,.85)",
    cross:"rgba(30,70,110,.40)", normal:"#b2182b", normalLabel:"#8e1b2a",
    point:"#111c28", glow:"#3c5488" }
};
let theme = new URLSearchParams(location.search).get("theme") || SCENE.theme || localStorage.getItem("mm-topology-theme") || "dark";

let W=0, H=0, dpr=1, baseScale=100;
let surfaceKey = SCENE.default || Object.keys(SCENE.surfaces)[0];
let surface = SCENE.surfaces[surfaceKey];
let mesh = null;
let yaw=0.90, pitch=0.70, zoom=1;
let autoRotate=true, showWire=true, showHighlight=true, dragging=false;
let pathT=0, pathAnim=false, pathStart=0, lastTs=0;
let lastX=0, lastY=0;

document.getElementById("title").textContent = SCENE.title || "3D 拓扑";
document.getElementById("subtitle").textContent = SCENE.subtitle || "";

function hexToRgb(hex) {
  const h=(hex||"#0072b2").replace("#","");
  return [parseInt(h.slice(0,2),16), parseInt(h.slice(2,4),16), parseInt(h.slice(4,6),16)];
}
function sub(a,b){ return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]; }
function cross(a,b){ return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]; }
function norm(v){ const n=Math.hypot(...v)||1; return [v[0]/n,v[1]/n,v[2]/n]; }

function mobiusPoint(u,v,R) {
  const rad = R + v*Math.cos(u/2);
  return [rad*Math.cos(u), rad*Math.sin(u), v*Math.sin(u/2)];
}
function mobiusNormal(u,R) {
  const ru = [-R*Math.sin(u), R*Math.cos(u), 0];
  const rv = [Math.cos(u/2)*Math.cos(u), Math.cos(u/2)*Math.sin(u), Math.sin(u/2)];
  return norm(cross(ru,rv));
}
function kleinPoint(u,v,R) {
  const c=Math.cos(u/2), s=Math.sin(u/2);
  const rad=R + c*Math.sin(v) - s*Math.sin(2*v);
  return [rad*Math.cos(u), rad*Math.sin(u), s*Math.sin(v) + c*Math.sin(2*v)];
}
function kleinNormal(u,v,R) {
  const h=1e-5;
  const pu=[0,0,0], pv=[0,0,0];
  for (let i=0;i<3;i++) {
    pu[i]=(kleinPoint(u+h,v,R)[i]-kleinPoint(u-h,v,R)[i])/(2*h);
    pv[i]=(kleinPoint(u,v+h,R)[i]-kleinPoint(u,v-h,R)[i])/(2*h);
  }
  return norm(cross(pu,pv));
}
function torusPoint(u,v,R,r) {
  const rad = R + r*Math.cos(v);
  return [rad*Math.cos(u), rad*Math.sin(u), r*Math.sin(v)];
}
function spherePoint(theta,phi,r) {
  const s=Math.sin(theta);
  return [r*s*Math.cos(phi), r*s*Math.sin(phi), r*Math.cos(theta)];
}

function buildMobius(s) {
  const uSeg=s.uSegments, vSeg=s.vSegments, R=s.R, w=s.w;
  const rows=[], faces=[];
  for (let i=0; i<uSeg; i++) {
    const u=TAU*i/uSeg, row=[];
    for (let j=0; j<=vSeg; j++) row.push(mobiusPoint(u, -w + 2*w*j/vSeg, R));
    rows.push(row);
  }
  for (let i=0; i<uSeg; i++) {
    const ni=(i+1)%uSeg;
    for (let j=0; j<vSeg; j++) {
      let a=rows[i][j], b, c, d;
      if (i === uSeg-1) {
        const jj=vSeg-j;
        b=rows[0][jj];
        c=rows[0][jj-1];
        d=rows[i][j+1];
      } else {
        b=rows[ni][j];
        c=rows[ni][j+1];
        d=rows[i][j+1];
      }
      faces.push([a,b,c,d]);
    }
  }
  const center=[], boundary=[];
  for (let k=0; k<=uSeg; k++) {
    const u=TAU*k/uSeg;
    center.push(mobiusPoint(u,0,R));
    boundary.push(mobiusPoint(u,w,R));
  }
  // 边界是一条连续闭曲线：走完 +w 边后，从 -w 边回到起点
  for (let k=uSeg; k>=0; k--) {
    const u=TAU*k/uSeg;
    boundary.push(mobiusPoint(u,-w,R));
  }
  // 横截面：让“带子在扭转”这件事肉眼可见
  const cross=[];
  for (let k=0; k<8; k++) {
    const u=TAU*k/8;
    cross.push([mobiusPoint(u,-w,R), mobiusPoint(u,w,R)]);
  }
  return {faces, twoSided:true, highlights:{center, boundary:[boundary], cross}};
}

function buildKlein(s) {
  const uSeg=s.uSegments, vSeg=s.vSegments, R=s.R;
  const rows=[], faces=[];
  for (let i=0; i<uSeg; i++) {
    const u=TAU*i/uSeg, row=[];
    for (let j=0; j<vSeg; j++) row.push(kleinPoint(u, TAU*j/vSeg, R));
    rows.push(row);
  }
  for (let i=0; i<uSeg; i++) {
    const ni=(i+1)%uSeg;
    for (let j=0; j<vSeg; j++) {
      const nj=(j+1)%vSeg;
      let a=rows[i][j], b, c, d;
      if (i === uSeg-1) {
        // F(2π,v)=F(0,−v)：接缝处把 v 方向反过来
        const jj=(vSeg - j) % vSeg;
        const jjn=(vSeg - ((j+1)%vSeg)) % vSeg;
        b=rows[0][jj];
        c=rows[0][jjn];
        d=rows[i][nj];
      } else {
        b=rows[ni][j];
        c=rows[ni][nj];
        d=rows[i][nj];
      }
      faces.push([a,b,c,d]);
    }
  }
  const loop=[];
  for (let k=0; k<=160; k++) {
    const t=k/160;
    loop.push(kleinPoint(0.7 + TAU*t, 0.45*(1-2*t), R));
  }
  return {faces, twoSided:true, highlights:{loop}};
}

function buildTorus(s) {
  const uSeg=s.uSegments, vSeg=s.vSegments, R=s.R, r=s.r;
  const rows=[], faces=[];
  for (let i=0; i<uSeg; i++) {
    const u=TAU*i/uSeg, row=[];
    for (let j=0; j<vSeg; j++) row.push(torusPoint(u, TAU*j/vSeg, R, r));
    rows.push(row);
  }
  for (let i=0; i<uSeg; i++) {
    const ni=(i+1)%uSeg;
    for (let j=0; j<vSeg; j++) {
      const nj=(j+1)%vSeg;
      faces.push([rows[i][j], rows[ni][j], rows[ni][nj], rows[i][nj]]);
    }
  }
  const meridian=[], longitude=[];
  for (let k=0; k<=vSeg; k++) meridian.push(torusPoint(0, TAU*k/vSeg, R, r));
  for (let k=0; k<=uSeg; k++) longitude.push(torusPoint(TAU*k/uSeg, 0, R, r));
  return {faces, twoSided:false, highlights:{meridian, longitude}};
}

function buildSphere(s) {
  const uSeg=s.uSegments, vSeg=s.vSegments, r=s.radius;
  const rows=[], faces=[];
  for (let i=0; i<=uSeg; i++) {
    const theta=Math.PI*i/uSeg, row=[];
    for (let j=0; j<vSeg; j++) row.push(spherePoint(theta, TAU*j/vSeg, r));
    rows.push(row);
  }
  for (let i=0; i<uSeg; i++) {
    for (let j=0; j<vSeg; j++) {
      const nj=(j+1)%vSeg;
      const a=rows[i][j], b=rows[i+1][j], c=rows[i+1][nj], d=rows[i][nj];
      if (Math.hypot(...cross(sub(b,a), sub(d,a))) < 1e-7) continue;
      faces.push([a,b,c,d]);
    }
  }
  const equator=[];
  for (let k=0; k<=vSeg; k++) equator.push(spherePoint(Math.PI/2, TAU*k/vSeg, r));
  return {faces, twoSided:false, highlights:{equator}};
}

function buildMesh(s) {
  if (s.kind === "mobius") return buildMobius(s);
  if (s.kind === "klein") return buildKlein(s);
  if (s.kind === "torus") return buildTorus(s);
  return buildSphere(s);
}

function rotatePoint(p) {
  const cy=Math.cos(yaw), sy=Math.sin(yaw);
  const x1=p[0]*cy - p[1]*sy;
  const y1=p[0]*sy + p[1]*cy;
  const cp=Math.cos(pitch), sp=Math.sin(pitch);
  const y2=y1*cp - p[2]*sp;
  const z2=y1*sp + p[2]*cp;
  return [x1,y2,z2];
}
function projectPoint(p) {
  const denom=8.0 + p[2];
  if (denom < 0.6) return null;
  const s=(6.5/denom) * baseScale * zoom;
  return [W/2 + p[0]*s, H/2 - p[1]*s];
}

function resize() {
  const wrap=canvas.parentElement;
  W=Math.max(320, wrap.clientWidth);
  H=W < 760 ? 470 : 620;
  dpr=window.devicePixelRatio || 1;
  canvas.width=Math.round(W*dpr);
  canvas.height=Math.round(H*dpr);
  canvas.style.height=H+"px";
  ctx.setTransform(dpr,0,0,dpr,0,0);
  baseScale=Math.min(W,H)/5.2;
  draw();
}

function drawCurve(points, color, width, glow) {
  const pts=points.map(p => projectPoint(rotatePoint(p))).filter(Boolean);
  if (pts.length < 2) return;
  ctx.save();
  ctx.strokeStyle=color; ctx.lineWidth=width; ctx.lineJoin="round"; ctx.lineCap="round";
  if (glow) { ctx.shadowBlur=14; ctx.shadowColor=color; }
  ctx.beginPath();
  pts.forEach(([x,y],i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
  ctx.stroke();
  ctx.restore();
}

function drawHighlights() {
  const T=THEMES[theme];
  const h=mesh.highlights || {};
  if (h.center) drawCurve(h.center, T.center, 2.2, true);
  if (h.boundary) h.boundary.forEach(c => drawCurve(c, T.boundary, 1.2, false));
  if (h.cross) h.cross.forEach((seg, i) =>
    drawCurve(seg, i === 0 ? T.crossStart : T.cross, 1.2, false));
  if (h.meridian) drawCurve(h.meridian, T.boundary, 1.8, true);
  if (h.longitude) drawCurve(h.longitude, T.center, 1.8, true);
  if (h.equator) drawCurve(h.equator, T.center, 1.8, true);
  if (h.loop) drawCurve(h.loop, T.boundary, 1.8, true);
}

function drawMobiusMarker() {
  const u=TAU*pathT;
  const p=mobiusPoint(u,0,surface.R);
  const n=mobiusNormal(u,surface.R);
  const pr=rotatePoint(p), nr=rotatePoint(n);
  const ps=projectPoint(pr);
  const pe=projectPoint([pr[0]+nr[0]*0.9, pr[1]+nr[1]*0.9, pr[2]+nr[2]*0.9]);
  if (!ps || !pe) return;
  const T=THEMES[theme];
  ctx.save();
  ctx.shadowBlur=18; ctx.shadowColor=T.glow;
  ctx.fillStyle=T.point; ctx.beginPath(); ctx.arc(ps[0],ps[1],5,0,TAU); ctx.fill();
  ctx.restore();
  ctx.save();
  ctx.strokeStyle=T.normal; ctx.fillStyle=T.normal; ctx.lineWidth=2.2;
  ctx.shadowBlur=10; ctx.shadowColor=T.normal;
  ctx.beginPath(); ctx.moveTo(ps[0],ps[1]); ctx.lineTo(pe[0],pe[1]); ctx.stroke();
  const ang=Math.atan2(pe[1]-ps[1], pe[0]-ps[0]), head=8;
  ctx.beginPath(); ctx.moveTo(pe[0],pe[1]);
  ctx.lineTo(pe[0]-head*Math.cos(ang-0.4), pe[1]-head*Math.sin(ang-0.4));
  ctx.lineTo(pe[0]-head*Math.cos(ang+0.4), pe[1]-head*Math.sin(ang+0.4));
  ctx.closePath(); ctx.fill();
  ctx.restore();
  ctx.save(); ctx.fillStyle=T.normalLabel;
  ctx.font='12px "Microsoft YaHei","PingFang SC",sans-serif';
  ctx.fillText("法向量", pe[0]+8, pe[1]-8); ctx.restore();
}

function arrow3D(p, n, color, label, length, alpha) {
  const pr=rotatePoint(p), nr=rotatePoint(n);
  const ps=projectPoint(pr);
  const pe=projectPoint([pr[0]+nr[0]*length, pr[1]+nr[1]*length, pr[2]+nr[2]*length]);
  if (!ps || !pe) return;
  ctx.save();
  ctx.globalAlpha=alpha==null?1:alpha;
  ctx.strokeStyle=color; ctx.fillStyle=color; ctx.lineWidth=2.2;
  ctx.shadowBlur=10; ctx.shadowColor=color;
  ctx.beginPath(); ctx.moveTo(ps[0],ps[1]); ctx.lineTo(pe[0],pe[1]); ctx.stroke();
  const ang=Math.atan2(pe[1]-ps[1], pe[0]-ps[0]), head=8;
  ctx.beginPath(); ctx.moveTo(pe[0],pe[1]);
  ctx.lineTo(pe[0]-head*Math.cos(ang-0.4), pe[1]-head*Math.sin(ang-0.4));
  ctx.lineTo(pe[0]-head*Math.cos(ang+0.4), pe[1]-head*Math.sin(ang+0.4));
  ctx.closePath(); ctx.fill();
  if (label) {
    ctx.shadowBlur=0;
    ctx.font='12px "Microsoft YaHei","PingFang SC",sans-serif';
    ctx.fillText(label, pe[0]+8, pe[1]-8);
  }
  ctx.restore();
}

function drawKleinMarker() {
  const R=surface.R;
  const u0=0.7, v0=0.45;
  const u=u0 + TAU*pathT;
  const v=v0*(1-2*pathT);
  const T=THEMES[theme];
  const p=kleinPoint(u,v,R);
  const n=kleinNormal(u,v,R);
  const p0=kleinPoint(u0,v0,R);
  const n0=kleinNormal(u0,v0,R);
  const startColor=theme==="light" ? "#6b7280" : "#aab6c8";
  // 起点法向量：灰色；当前法向量：红色
  if (pathT > 0.03) {
    arrow3D(p0, n0, startColor, pathT > 0.97 ? "起点法向量" : null, 0.8, 0.38);
  }
  arrow3D(p, n, T.normal, "法向量", 0.9, 1);
  const ps=projectPoint(rotatePoint(p));
  if (ps) {
    ctx.save(); ctx.shadowBlur=18; ctx.shadowColor=T.glow;
    ctx.fillStyle=T.point; ctx.beginPath(); ctx.arc(ps[0],ps[1],5,0,TAU); ctx.fill();
    ctx.restore();
  }
}

function draw() {
  if (!W) return;
  ctx.clearRect(0,0,W,H);
  const T=THEMES[theme];
  const surfaceColor = theme==="light" ? (surface.lightColor || surface.color) : surface.color;
  const [cr,cg,cb]=hexToRgb(surfaceColor);
  const grad=ctx.createRadialGradient(W/2,H/2,20,W/2,H/2,Math.max(W,H)*0.62);
  grad.addColorStop(0, theme==="light" ? T.bg0 : `rgba(${cr},${cg},${cb},0.14)`);
  grad.addColorStop(1, T.bg1);
  ctx.fillStyle=T.bg0; ctx.fillRect(0,0,W,H);
  ctx.fillStyle=grad; ctx.fillRect(0,0,W,H);

  const items=[];
  for (const face of mesh.faces) {
    const pts=face.map(rotatePoint);
    const n=norm(cross(sub(pts[1],pts[0]), sub(pts[3],pts[0])));
    if (!mesh.twoSided && n[2] > 0) continue;
    const depth=(pts[0][2]+pts[1][2]+pts[2][2]+pts[3][2])/4;
    const light=Math.max(0, n[0]*LIGHT[0]+n[1]*LIGHT[1]+n[2]*LIGHT[2]);
    items.push({pts, depth, light});
  }
  items.sort((a,b) => b.depth - a.depth);

  for (const item of items) {
    const screen=item.pts.map(projectPoint);
    if (screen.some(p => !p)) continue;
    const ambient = theme === "light" ? 0.62 : 0.20;
    const bright = ambient + (1-ambient)*item.light;
    ctx.beginPath();
    screen.forEach(([x,y],i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
    ctx.closePath();
    ctx.fillStyle=`rgba(${Math.round(cr*bright)},${Math.round(cg*bright)},${Math.round(cb*bright)},0.94)`;
    ctx.fill();
    if (showWire) {
      ctx.strokeStyle=T.wire;
      ctx.lineWidth=0.6;
      ctx.stroke();
    }
  }

  if (showHighlight) drawHighlights();
  if (surfaceKey === "mobius") drawMobiusMarker();
  if (surfaceKey === "klein") drawKleinMarker();
}

function applyTheme() {
  document.body.classList.toggle("light", theme === "light");
  document.getElementById("themeToggle").textContent = theme === "light" ? "暗色" : "亮色";
  localStorage.setItem("mm-topology-theme", theme);
  draw();
}

function renderTabs() {
  const labels={klein:"Klein 瓶", mobius:"Möbius 带", torus:"环面", sphere:"球面"};
  tabs.innerHTML=Object.keys(SCENE.surfaces).map(k =>
    `<button data-surface="${k}" class="${k===surfaceKey?"active":""}">${labels[k]||k}</button>`
  ).join("");
  tabs.querySelectorAll("button").forEach(b => {
    b.addEventListener("click", () => setSurface(b.dataset.surface));
  });
}
function renderFacts() {
  const f=surface.facts || {};
  const rows=[
    ["欧拉示性数 χ", f.chi],
    ["可定向", f.orientable],
    ["边界分量", f.boundary],
    ["亏格", f.genus],
  ];
  document.getElementById("facts").innerHTML=rows.map(([k,v]) =>
    `<div class="fact"><span>${k}</span><strong>${v == null ? "—" : v}</strong></div>`
  ).join("");
}
function updateCaption() {
  let text=surface.caption || "";
  if (surfaceKey === "mobius" && pathAnim) {
    text=`沿中线走一圈：${(pathT*100).toFixed(0)}%。注意法向量在转。`;
  } else if (surfaceKey === "mobius" && pathT > 0.985) {
    text="回到起点：法向量指向了相反方向 → 这条带子只有一个面。";
  } else if (surfaceKey === "klein" && pathAnim) {
    text=`沿闭合回路走一圈：${(pathT*100).toFixed(0)}%。观察红色法向量。`;
  } else if (surfaceKey === "klein" && pathT > 0.985) {
    text="回到起点：红色法向量与灰色起点法向量方向相反 → Klein 瓶只有一个面。";
  }
  document.getElementById("caption").textContent=text;
  document.getElementById("description").textContent=surface.description || "";
}
function setSurface(key) {
  if (!SCENE.surfaces[key]) return;
  surfaceKey=key;
  surface=SCENE.surfaces[key];
  mesh=buildMesh(surface);
  pathT=0; pathAnim=false;
  yaw = key === "klein" ? 0.0 : -0.68;
  pitch = key === "klein" ? 0.85 : 0.48;
  zoom = key === "klein" ? 1.15 : 1;
  document.getElementById("badge").textContent=surface.label || key;
  const walkBtn=document.getElementById("walk");
  const canWalk = key === "mobius" || key === "klein";
  walkBtn.style.display = canWalk ? "" : "none";
  walkBtn.textContent = key === "klein" ? "沿回路走一圈" : "沿中线走一圈";
  renderTabs(); renderFacts(); updateCaption();
  draw();
}
let pathDuration=4200;
function walkLoop() {
  if (surfaceKey !== "mobius" && surfaceKey !== "klein") return;
  pathT=0; pathAnim=true; pathStart=performance.now();
  pathDuration = surfaceKey === "klein" ? 5200 : 4200;
  autoRotate=false;
  document.getElementById("pause").textContent="继续旋转";
  updateCaption();
}

function frame(ts) {
  if (!lastTs) lastTs=ts;
  const dt=Math.min(60, ts-lastTs);
  lastTs=ts;
  if (autoRotate && !dragging) yaw += dt*0.00028;
  if (pathAnim) {
    pathT=Math.min(1, (ts-pathStart)/pathDuration);
    if (pathT >= 1) { pathAnim=false; updateCaption(); }
    else updateCaption();
  }
  draw();
  requestAnimationFrame(frame);
}

canvas.addEventListener("pointerdown", e => {
  dragging=true; lastX=e.clientX; lastY=e.clientY;
  canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener("pointermove", e => {
  if (!dragging) return;
  yaw += (e.clientX-lastX)*0.008;
  pitch += (e.clientY-lastY)*0.008;
  pitch=Math.max(-1.25, Math.min(1.25, pitch));
  lastX=e.clientX; lastY=e.clientY;
  draw();
});
canvas.addEventListener("pointerup", e => { dragging=false; });
canvas.addEventListener("pointercancel", () => { dragging=false; });
canvas.addEventListener("wheel", e => {
  e.preventDefault();
  zoom *= Math.exp(-e.deltaY*0.001);
  zoom=Math.max(0.55, Math.min(2.5, zoom));
  draw();
}, {passive:false});

document.getElementById("pause").addEventListener("click", e => {
  autoRotate=!autoRotate;
  e.target.textContent=autoRotate ? "暂停旋转" : "继续旋转";
});
document.getElementById("reset").addEventListener("click", () => {
  yaw=0.90; pitch=0.70; zoom=1; pathT=0; pathAnim=false;
  updateCaption(); draw();
});
document.getElementById("themeToggle").addEventListener("click", () => {
  theme = theme === "light" ? "dark" : "light";
  applyTheme();
});
document.getElementById("walk").addEventListener("click", walkLoop);
document.getElementById("wire").addEventListener("change", e => { showWire=e.target.checked; draw(); });
document.getElementById("highlight").addEventListener("change", e => { showHighlight=e.target.checked; draw(); });
document.getElementById("download").addEventListener("click", () => {
  const blob=new Blob([JSON.stringify(SCENE,null,2)], {type:"application/json"});
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob);
  a.download="topology_scene.json";
  a.click();
  URL.revokeObjectURL(a.href);
});

document.getElementById("jsonView").textContent=JSON.stringify(SCENE,null,2);
window.addEventListener("resize", resize);
const qp=new URLSearchParams(location.search);
const qSurface=qp.get("surface");
setSurface(qSurface && SCENE.surfaces[qSurface] ? qSurface : surfaceKey);
if (qp.has("yaw")) yaw=Number(qp.get("yaw"));
if (qp.has("pitch")) pitch=Number(qp.get("pitch"));
if (qp.has("zoom")) zoom=Number(qp.get("zoom"));
if (qp.get("path") === "1") pathT=1;
if (qp.get("theme")) theme=qp.get("theme");
if (qp.get("static") === "1") {
  autoRotate=false;
  document.getElementById("pause").textContent="继续旋转";
}
applyTheme();
updateCaption();
resize();
requestAnimationFrame(frame);
</script>
</body>
</html>
"""


def render_topology_html(spec: dict[str, Any]) -> str:
    payload = json.dumps(spec, ensure_ascii=False).replace("<", "\\u003c")
    title = html.escape(str(spec.get("title", "3D 拓扑")))
    return _TEMPLATE.replace("__SCENE_JSON__", payload).replace("__TITLE__", title)
