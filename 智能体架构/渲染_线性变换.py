"""2×2 矩阵几何变换播放器。

场景 JSON 只描述矩阵、示例点和说明；网格、基向量、单位正方形、
特征方向的逐帧插值全部由本地 Canvas 完成。视频帧不经过模型。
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
    --ink:#17222e; --blue:#3c5488; --teal:#00a087; --bg:#f7f8fa;
    --line:#d7dfe7; --text:#1b2733; --muted:#556675; --gold:#007a68;
    --green:#007a68; --red:#b2182b; --white:#fff;
    --panel2:#f1f4f7; --mark-bg:#eaf6f3;
  }
  body.dark {
    --ink:#e9f0f8; --blue:#59e3ff; --teal:#49e0c2; --bg:#080c12;
    --line:rgba(148,163,184,.16); --text:#e9f0f8; --muted:#93a4b8; --gold:#8fc7ff;
    --green:#49e0c2; --red:#ff6b6b; --white:#101923;
    --panel2:#0c141d; --mark-bg:rgba(73,224,194,.12);
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
    font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif; line-height:1.6; }
  header { background:linear-gradient(125deg,#243a5e,#3c5488 58%,#007a68);
    color:#fff; padding:24px 30px 20px; }
  .header-top { display:flex; justify-content:space-between; gap:16px; align-items:flex-start; }
  .eyebrow { font-size:11px; letter-spacing:.18em; color:#c9ddff; font-weight:800; }
  header h1 { margin:6px 0 4px; font-size:24px; letter-spacing:.01em; }
  header p { margin:0; color:#dce9ff; font-size:13px; max-width:900px; }
  .theme { border:1px solid rgba(255,255,255,.3); background:rgba(255,255,255,.12);
    color:#fff; border-radius:999px; padding:7px 13px; cursor:pointer; font:inherit;
    font-size:12px; white-space:nowrap; }
  .theme:hover { border-color:#fff; }
  main { display:grid; grid-template-columns:minmax(0,1fr) 370px; gap:18px;
    padding:18px; align-items:start; max-width:1340px; margin:0 auto; }
  .stage-card, .card { background:var(--white); border:1px solid var(--line);
    border-radius:16px; box-shadow:0 6px 22px rgba(30,50,80,.06); }
  .stage-card { padding:12px; }
  .canvas-wrap { background:var(--panel2); border-radius:12px; overflow:hidden; }
  #canvas { display:block; width:100%; }
  .controls { display:flex; align-items:center; gap:9px; flex-wrap:wrap; margin:11px 2px 0; }
  button { border:1px solid var(--line); background:var(--white); color:var(--ink);
    padding:7px 12px; border-radius:8px; cursor:pointer; font:inherit; font-size:13px; }
  button:hover { border-color:var(--blue); color:var(--blue); }
  button.primary { background:var(--blue); border-color:var(--blue); color:#fff; }
  button.primary:hover { background:#24467a; }
  body.dark button.primary { color:#0b1220; }
  input[type=range] { accent-color:var(--blue); }
  #progress { flex:1; min-width:140px; }
  .tlabel { font:700 12px ui-monospace,Consolas,monospace; color:var(--blue);
    min-width:66px; text-align:center; }
  .speed { display:flex; align-items:center; gap:5px; color:var(--muted); font-size:12px; }
  .speed input { width:92px; }
  .presets { display:flex; gap:7px; flex-wrap:wrap; margin:10px 2px 2px; }
  .presets button { font-size:12px; padding:5px 10px; border-radius:999px; }
  .check { display:flex; align-items:center; gap:5px; color:var(--muted); font-size:12px; }
  aside { display:flex; flex-direction:column; gap:14px; }
  .card { padding:15px 17px; }
  .card h2 { margin:0 0 9px; font-size:14px; color:var(--ink); letter-spacing:.04em; }
  .matrix { display:flex; align-items:center; justify-content:center; gap:2px; margin:4px 0 10px; }
  .matrix .bracket { font:300 58px/1 Georgia,serif; color:var(--blue); }
  .matrix .entries { display:grid; grid-template-columns:repeat(2,74px); gap:2px 10px;
    font:700 20px ui-monospace,Consolas,monospace; color:var(--ink); text-align:center; }
  .matrix-inputs { display:grid; grid-template-columns:repeat(4,1fr); gap:7px; align-items:end; }
  .matrix-inputs label { font-size:11px; color:var(--muted); display:flex; flex-direction:column; gap:3px; }
  .matrix-inputs input { width:100%; border:1px solid var(--line); border-radius:6px;
    background:var(--white); padding:5px 6px; font:13px ui-monospace,Consolas,monospace; color:var(--ink); }
  .matrix-inputs button { grid-column:1 / -1; }
  .metric { display:flex; justify-content:space-between; gap:10px; padding:5px 0;
    border-bottom:1px solid var(--line); font-size:12px; }
  .metric:last-child { border-bottom:0; }
  .metric span { color:var(--muted); }
  .metric strong { color:var(--ink); text-align:right; }
  .inv { display:flex; gap:8px; padding:7px 0; border-bottom:1px solid var(--line); font-size:12px; }
  .inv:last-child { border-bottom:0; }
  .inv .mark { width:19px; height:19px; border-radius:50%; display:grid; place-items:center;
    background:var(--mark-bg); color:var(--green); font-weight:900; font-size:12px; flex:none; }
  .inv code { color:var(--muted); font-size:11px; }
  .caption { font-size:13px; color:var(--text); background:var(--panel2); border:1px solid var(--line);
    border-radius:10px; padding:10px 12px; min-height:64px; }
  details { background:var(--white); border:1px solid var(--line); border-radius:12px; padding:10px 13px; }
  summary { cursor:pointer; color:var(--blue); font-size:13px; font-weight:700; }
  pre { white-space:pre-wrap; word-break:break-word; font:11px/1.5 ui-monospace,Consolas,monospace;
    background:#172438; color:#e8effb; padding:12px; border-radius:8px; max-height:340px; overflow:auto; }
  .download { margin-top:8px; width:100%; }
  .hint { font-size:11px; color:var(--muted); margin-top:7px; }
  @media (max-width:1000px) {
    main { grid-template-columns:1fr; }
    .stage-card { padding:9px; }
  }
</style>
</head>
<body>
<header>
  <div class="header-top">
    <div>
      <div class="eyebrow">MATH MOTION · 几何变换</div>
      <h1 id="title">__TITLE__</h1>
      <p id="subtitle"></p>
    </div>
    <button class="theme" id="themeToggle">暗色</button>
  </div>
</header>
<main>
  <section class="stage-card">
    <div class="canvas-wrap"><canvas id="canvas"></canvas></div>
    <div class="controls">
      <button class="primary" id="play">播放</button>
      <button id="reset">回到 t=0</button>
      <input type="range" id="progress" min="0" max="1000" value="0">
      <span class="tlabel" id="tLabel">t = 0.00</span>
      <label class="speed">速度 <input type="range" id="speed" min="900" max="4200" value="2400"></label>
      <label class="check"><input type="checkbox" id="showEigen" checked> 特征方向</label>
    </div>
    <div class="presets" id="presets"></div>
  </section>
  <aside>
    <div class="card">
      <h2>当前矩阵 A</h2>
      <div class="matrix" id="matrix"></div>
      <div class="matrix-inputs">
        <label>a<input id="in-a" type="number" step="0.1" value="1.4"></label>
        <label>b<input id="in-b" type="number" step="0.1" value="0.8"></label>
        <label>c<input id="in-c" type="number" step="0.1" value="0.2"></label>
        <label>d<input id="in-d" type="number" step="0.1" value="1.1"></label>
        <button id="apply">应用自定义矩阵</button>
      </div>
      <div class="hint">矩阵按列作用：A·e₁ = 第一列，A·e₂ = 第二列。</div>
    </div>
    <div class="card">
      <h2>当前步骤</h2>
      <div class="caption" id="caption"></div>
    </div>
    <div class="card">
      <h2>度量</h2>
      <div id="metrics"></div>
    </div>
    <div class="card">
      <h2>程序核验</h2>
      <div id="invariants"></div>
      <div class="hint">数值关系由程序复算；这是核验，不是数学证明。</div>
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
const SVG_NS = null;
const PRESETS = SCENE.presets || {};
const RANGE = 2.6;
const THEMES = {
  light: {
    grid:"#e6edf3", gridTrans:"rgba(60,84,136,.22)", axis:"#8b9bad", axis2:"#556675",
    squareDash:"#b9c8db", squareRGB:"0,160,135", squareStroke:"#007a68",
    e1:"#b2182b", e2:"#3c5488", point:"#9aa8ba", sample:"#4dbbd5",
    sampleLine:"rgba(77,187,213,.35)", sampleLabel:"#556675", origin:"#17222e",
    eigen:"#00a087", eigenLine:"rgba(0,160,135,.55)"
  },
  dark: {
    grid:"rgba(148,163,184,.18)", gridTrans:"rgba(89,227,255,.30)", axis:"#4f6484", axis2:"#8fc7ff",
    squareDash:"#314666", squareRGB:"73,224,194", squareStroke:"#49e0c2",
    e1:"#ff6b6b", e2:"#8fc7ff", point:"#6f86a8", sample:"#c400ff",
    sampleLine:"rgba(196,0,255,.35)", sampleLabel:"#c400ff", origin:"#e9f0f8",
    eigen:"#49e0c2", eigenLine:"rgba(73,224,194,.55)"
  }
};
let theme = new URLSearchParams(location.search).get("theme")
  || SCENE.theme || localStorage.getItem("mm-linear-theme") || "light";

let W = 0, H = 0, dpr = 1;
let A = (SCENE.matrix || [[1,0],[0,1]]).map(row => row.map(Number));
let M = metrics(A);
let t = 0, playing = false, duration = 2400, raf = null, lastTs = 0;
let showEigen = true;

document.getElementById("title").textContent = SCENE.title || "几何变换";
document.getElementById("subtitle").textContent = SCENE.subtitle || "";

function fmt(x) {
  if (!Number.isFinite(x)) return "—";
  if (Math.abs(x) < 1e-9) return "0";
  const s = x.toFixed(2);
  return s.replace(/\.00$/, "").replace(/(\.\d)0$/, "$1");
}
function ease(x) {
  return x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x + 2, 3) / 2;
}
function mv(M, p) {
  return [M[0][0]*p[0] + M[0][1]*p[1], M[1][0]*p[0] + M[1][1]*p[1]];
}
function lerpMatrix(A, s) {
  return [
    [1 + (A[0][0]-1)*s, A[0][1]*s],
    [A[1][0]*s, 1 + (A[1][1]-1)*s]
  ];
}
function det2(M) { return M[0][0]*M[1][1] - M[0][1]*M[1][0]; }

function eigvec(A, lambda) {
  const [[a,b],[c,d]] = A;
  if (Math.abs(b) < 1e-9 && Math.abs(c) < 1e-9) {
    return Math.abs(a-lambda) <= Math.abs(d-lambda) ? [1,0] : [0,1];
  }
  let v;
  if (Math.abs(b) > 1e-9) v = [b, lambda-a];
  else v = [lambda-d, c];
  const n = Math.hypot(v[0], v[1]) || 1;
  return [v[0]/n, v[1]/n];
}
function metrics(A) {
  const [[a,b],[c,d]] = A;
  const det = a*d - b*c, tr = a+d, disc = tr*tr - 4*det;
  let eigen;
  if (disc > 1e-9) {
    const s = Math.sqrt(disc), l1 = (tr+s)/2, l2 = (tr-s)/2;
    eigen = {type:"real", values:[l1,l2], vectors:[eigvec(A,l1), eigvec(A,l2)]};
  } else if (disc > -1e-9) {
    const l = tr/2;
    eigen = {type:"repeated", values:[l,l], vectors:[eigvec(A,l), null]};
  } else {
    eigen = {type:"complex", real:tr/2, imag:Math.sqrt(-disc)/2};
  }
  return {
    det, tr, area:Math.abs(det),
    orientation: det > 1e-9 ? "保持" : det < -1e-9 ? "翻转" : "压扁",
    eigen
  };
}

function resize() {
  const wrap = canvas.parentElement;
  W = Math.max(320, wrap.clientWidth);
  H = W < 680 ? 430 : 560;
  dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(W*dpr);
  canvas.height = Math.round(H*dpr);
  canvas.style.height = H + "px";
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  draw();
}
function view() {
  const scale = Math.min(W, H) / 5.8;
  return {scale, cx: W/2, cy: H/2 + 8};
}
function toScreen(p) {
  const v = view();
  return [v.cx + p[0]*v.scale, v.cy - p[1]*v.scale];
}
function line(p1, p2, color, width=1, dash=[]) {
  const [x1,y1] = toScreen(p1), [x2,y2] = toScreen(p2);
  ctx.save(); ctx.strokeStyle=color; ctx.lineWidth=width; ctx.setLineDash(dash);
  ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); ctx.restore();
}
function poly(points, fill, stroke, width=2, dash=[]) {
  ctx.save(); ctx.beginPath();
  points.forEach((p, i) => { const [x,y] = toScreen(p); i ? ctx.lineTo(x,y) : ctx.moveTo(x,y); });
  ctx.closePath();
  if (fill) { ctx.fillStyle=fill; ctx.fill(); }
  if (stroke) { ctx.strokeStyle=stroke; ctx.lineWidth=width; ctx.setLineDash(dash); ctx.stroke(); }
  ctx.restore();
}
function dot(p, color, r=4) {
  const [x,y] = toScreen(p);
  ctx.save(); ctx.fillStyle=color; ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2); ctx.fill(); ctx.restore();
}
function text(p, str, color, dx=0, dy=0, align="center") {
  const [x,y] = toScreen(p);
  ctx.save(); ctx.fillStyle=color;
  ctx.font = '12px "Microsoft YaHei","PingFang SC",sans-serif';
  ctx.textAlign=align; ctx.textBaseline="middle";
  ctx.fillText(str, x+dx, y+dy); ctx.restore();
}
function boxedText(p, str, color, dx=0, dy=0, align="center") {
  const [x,y] = toScreen(p);
  ctx.save();
  ctx.font = '12px "Microsoft YaHei","PingFang SC",sans-serif';
  ctx.textAlign=align; ctx.textBaseline="middle";
  const w = ctx.measureText(str).width;
  let bx = x + dx;
  if (align === "left") bx -= 4;
  else if (align === "right") bx = bx - w - 4;
  else bx = bx - w/2 - 4;
  ctx.fillStyle = "rgba(251,252,254,.90)";
  ctx.fillRect(bx, y + dy - 9, w + 8, 18);
  ctx.fillStyle = color;
  ctx.fillText(str, x + dx, y + dy);
  ctx.restore();
}
function arrow(p1, p2, color, width=3) {
  const [x1,y1] = toScreen(p1), [x2,y2] = toScreen(p2);
  const dx = x2-x1, dy = y2-y1, len = Math.hypot(dx,dy);
  if (len < 2) return;
  const ang = Math.atan2(dy,dx), head = Math.min(11, len*0.32);
  ctx.save(); ctx.strokeStyle=color; ctx.fillStyle=color; ctx.lineWidth=width;
  ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x2,y2);
  ctx.lineTo(x2 - head*Math.cos(ang-0.38), y2 - head*Math.sin(ang-0.38));
  ctx.lineTo(x2 - head*Math.cos(ang+0.38), y2 - head*Math.sin(ang+0.38));
  ctx.closePath(); ctx.fill(); ctx.restore();
}
function drawEigenLines(eigen) {
  const T = THEMES[theme];
  eigen.values.forEach((lam, i) => {
    const v = eigen.vectors[i];
    if (!v) return;
    line([-4*v[0], -4*v[1]], [4*v[0], 4*v[1]], T.eigenLine, 1.6, [7,5]);
    boxedText([2.35*v[0], 2.35*v[1]], `λ${i+1}=${fmt(lam)}`, T.eigen, 0, -10);
  });
}
function draw() {
  if (!W) return;
  const T = THEMES[theme];
  ctx.clearRect(0, 0, W, H);
  const e = ease(t);
  const Mt = lerpMatrix(A, e);

  // 原始网格
  for (let i=-2; i<=2; i++) {
    line([i,-RANGE], [i,RANGE], T.grid, 1);
    line([-RANGE,i], [RANGE,i], T.grid, 1);
  }
  // 变换后的网格
  for (let i=-2; i<=2; i++) {
    line(mv(Mt,[i,-RANGE]), mv(Mt,[i,RANGE]), T.gridTrans, 1.2);
    line(mv(Mt,[-RANGE,i]), mv(Mt,[RANGE,i]), T.gridTrans, 1.2);
  }
  // 坐标轴
  line([-RANGE,0], [RANGE,0], T.axis, 1.4);
  line([0,-RANGE], [0,RANGE], T.axis, 1.4);
  line(mv(Mt,[-RANGE,0]), mv(Mt,[RANGE,0]), T.axis2, 2);
  line(mv(Mt,[0,-RANGE]), mv(Mt,[0,RANGE]), T.axis2, 2);

  if (showEigen && M.eigen.type === "real") drawEigenLines(M.eigen);

  // 单位正方形
  poly([[0,0],[1,0],[1,1],[0,1]], null, T.squareDash, 1.2, [5,4]);
  const square = [[0,0],[1,0],[1,1],[0,1]].map(p => mv(Mt,p));
  poly(square, `rgba(${T.squareRGB},${0.08+0.14*e})`, T.squareStroke, 2.2);
  const cx = square.reduce((s,p)=>s+p[0],0)/4;
  const cy = square.reduce((s,p)=>s+p[1],0)/4;
  boxedText([cx,cy], `面积 ×${fmt(Math.abs(det2(Mt)))}`, T.squareStroke, 0, -16);

  // 基向量
  const e1 = mv(Mt,[1,0]), e2 = mv(Mt,[0,1]);
  arrow([0,0], e1, T.e1, 3.2);
  arrow([0,0], e2, T.e2, 3.2);
  text(e1, "e₁", T.e1, 14, -10, "left");
  text(e2, "e₂", T.e2, -14, -10, "right");

  // 示例点
  (SCENE.sample_points || []).forEach(p => {
    const q = mv(Mt,p);
    line(p, q, T.sampleLine, 1.2, [4,4]);
    dot(p, T.point, 4);
    dot(q, T.sample, 5);
    boxedText(p, `P(${fmt(p[0])},${fmt(p[1])})`, T.sampleLabel, 0, 18);
    boxedText(q, `P′(${fmt(q[0])},${fmt(q[1])})`, T.sample, 0, -18);
  });

  dot([0,0], T.origin, 3);
  renderCaption();
}

function applyTheme() {
  document.body.classList.toggle("dark", theme === "dark");
  document.getElementById("themeToggle").textContent = theme === "dark" ? "亮色" : "暗色";
  localStorage.setItem("mm-linear-theme", theme);
  draw();
}

function renderMatrix() {
  document.getElementById("matrix").innerHTML = `
    <span class="bracket">[</span>
    <div class="entries">
      <span>${fmt(A[0][0])}</span><span>${fmt(A[0][1])}</span>
      <span>${fmt(A[1][0])}</span><span>${fmt(A[1][1])}</span>
    </div>
    <span class="bracket">]</span>`;
}
function renderMetrics() {
  const e = M.eigen;
  let eigenText;
  if (e.type === "real") eigenText = `λ₁=${fmt(e.values[0])}，λ₂=${fmt(e.values[1])}`;
  else if (e.type === "repeated") eigenText = `λ=${fmt(e.values[0])}（重根）`;
  else eigenText = `λ=${fmt(e.real)} ± ${fmt(e.imag)}i（无实方向）`;
  document.getElementById("metrics").innerHTML = `
    <div class="metric"><span>行列式 det A</span><strong>${fmt(M.det)}</strong></div>
    <div class="metric"><span>迹 tr A</span><strong>${fmt(M.tr)}</strong></div>
    <div class="metric"><span>面积缩放 |det A|</span><strong>×${fmt(M.area)}</strong></div>
    <div class="metric"><span>定向</span><strong>${M.orientation}</strong></div>
    <div class="metric"><span>基向量像</span><strong>e₁→(${fmt(A[0][0])},${fmt(A[1][0])})</strong></div>
    <div class="metric"><span></span><strong>e₂→(${fmt(A[0][1])},${fmt(A[1][1])})</strong></div>
    <div class="metric"><span>特征值</span><strong>${eigenText}</strong></div>`;
}
function renderInvariants() {
  const e = M.eigen;
  const eigenExpr = e.type === "complex"
    ? `2Reλ=${fmt(M.tr)}，|λ|²=${fmt(M.det)}`
    : `λ₁+λ₂=${fmt(M.tr)}，λ₁λ₂=${fmt(M.det)}`;
  const checks = [
    ["基向量像", `A·e₁=(${fmt(A[0][0])},${fmt(A[1][0])})`],
    ["基向量像", `A·e₂=(${fmt(A[0][1])},${fmt(A[1][1])})`],
    ["面积缩放", `|det A|=${fmt(M.area)}`],
    ["特征值关系", eigenExpr],
  ];
  document.getElementById("invariants").innerHTML = checks.map(([name, expr]) => `
    <div class="inv"><span class="mark">✓</span><div><strong>${name}</strong><br>
    <code>${expr}</code></div></div>`).join("");
}
function renderCaption() {
  let text;
  if (t < 0.02) {
    text = "t = 0：单位网格、标准基 e₁、e₂，单位正方形面积为 1。";
  } else if (t < 0.85) {
    const area = Math.abs(det2(lerpMatrix(A, ease(t))));
    text = `t = ${t.toFixed(2)}：网格线仍保持直线，但格子被拉伸/剪切；正方形面积 ×${fmt(area)}。`;
  } else {
    text = `t = 1：e₁ → (${fmt(A[0][0])}, ${fmt(A[1][0])})，e₂ → (${fmt(A[0][1])}, ${fmt(A[1][1])})；面积 ×${fmt(M.area)}，定向${M.orientation}。`;
  }
  document.getElementById("caption").textContent = text;
}
function currentScene() {
  return {
    ...SCENE,
    matrix: A.map(row => row.slice()),
    metrics: {
      determinant: M.det, trace: M.tr, area_scale: M.area,
      orientation: M.orientation, eigen: M.eigen,
    },
  };
}
function renderJson() {
  document.getElementById("jsonView").textContent = JSON.stringify(currentScene(), null, 2);
}
function renderPresets() {
  const names = {rotate:"旋转 30°", shear:"剪切", scale:"缩放", reflect:"反射", singular:"奇异（压扁）"};
  document.getElementById("presets").innerHTML = Object.keys(names)
    .filter(k => PRESETS[k])
    .map(k => `<button data-preset="${k}">${names[k]}</button>`).join("");
  document.querySelectorAll("[data-preset]").forEach(btn => {
    btn.addEventListener("click", () => {
      setMatrix(PRESETS[btn.dataset.preset]);
      t = 0; play();
    });
  });
}
function setMatrix(newA) {
  A = newA.map(row => row.map(Number));
  M = metrics(A);
  renderMatrix(); renderMetrics(); renderInvariants(); renderJson();
  document.getElementById("in-a").value = A[0][0];
  document.getElementById("in-b").value = A[0][1];
  document.getElementById("in-c").value = A[1][0];
  document.getElementById("in-d").value = A[1][1];
  t = 0; setT(0);
}
function setT(value) {
  t = Math.max(0, Math.min(1, value));
  document.getElementById("progress").value = Math.round(t*1000);
  document.getElementById("tLabel").textContent = `t = ${t.toFixed(2)}`;
  draw();
}
function play() {
  if (playing) return;
  if (t >= 0.999) t = 0;
  playing = true; lastTs = 0;
  document.getElementById("play").textContent = "暂停";
  raf = requestAnimationFrame(animate);
}
function pause() {
  playing = false;
  cancelAnimationFrame(raf);
  document.getElementById("play").textContent = "播放";
}
function animate(ts) {
  if (!playing) return;
  if (!lastTs) lastTs = ts;
  t += (ts - lastTs) / duration;
  lastTs = ts;
  if (t >= 1) { t = 1; pause(); }
  document.getElementById("progress").value = Math.round(t*1000);
  document.getElementById("tLabel").textContent = `t = ${t.toFixed(2)}`;
  draw();
  if (playing) raf = requestAnimationFrame(animate);
}

document.getElementById("play").addEventListener("click", () => playing ? pause() : play());
document.getElementById("themeToggle").addEventListener("click", () => {
  theme = theme === "dark" ? "light" : "dark";
  applyTheme();
});
document.getElementById("reset").addEventListener("click", () => { pause(); setT(0); });
document.getElementById("progress").addEventListener("input", e => {
  pause(); setT(Number(e.target.value)/1000);
});
document.getElementById("speed").addEventListener("input", e => { duration = Number(e.target.value); });
document.getElementById("showEigen").addEventListener("change", e => { showEigen = e.target.checked; draw(); });
document.getElementById("apply").addEventListener("click", () => {
  const vals = ["in-a","in-b","in-c","in-d"].map(id => Number(document.getElementById(id).value));
  if (vals.some(v => !Number.isFinite(v))) { alert("请输入四个有限数字"); return; }
  setMatrix([[vals[0], vals[1]], [vals[2], vals[3]]]);
  t = 0; play();
});
document.getElementById("download").addEventListener("click", () => {
  const blob = new Blob([JSON.stringify(currentScene(), null, 2)], {type:"application/json"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "geometry_scene.json";
  a.click();
  URL.revokeObjectURL(a.href);
});

renderMatrix();
renderMetrics();
renderInvariants();
renderJson();
renderPresets();
const qp = new URLSearchParams(location.search);
const qT = qp.get("t");
if (qp.get("theme")) theme = qp.get("theme");
let initialT = 0;
if (qT === "last") initialT = 1;
else if (qT != null && !Number.isNaN(Number(qT))) initialT = Math.max(0, Math.min(1, Number(qT)));
applyTheme();
resize();
setT(initialT);
if (SCENE.autoplay !== false && qT == null) setTimeout(play, 650);
</script>
</body>
</html>
"""


def render_geometry_html(spec: dict[str, Any]) -> str:
    payload = json.dumps(spec, ensure_ascii=False).replace("<", "\\u003c")
    title = html.escape(str(spec.get("title", "几何变换")))
    return _TEMPLATE.replace("__SCENE_JSON__", payload).replace("__TITLE__", title)
