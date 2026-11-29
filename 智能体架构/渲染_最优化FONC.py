"""最优化 FONC 场景的本地渲染器。

输出一个单文件、零依赖、可拖拽的 HTML：
- 左边：椭圆可行域、等高线、两个边界点、梯度、可行方向锥、夹角；
- 右边：逐点读数、可行方向扫描、四步读图、独立核验结果；
- 支持沿边界拖动 x₁ / x₂、扫描整个可行方向锥、切换读图步骤与亮/暗主题。

渲染器只读已核验的 Scene JSON，不参与数学判断。
"""
from __future__ import annotations

import html as _html
import json
from typing import Any


def render_fonc_html(scene: dict[str, Any]) -> str:
    scene_json = json.dumps(scene, ensure_ascii=False, indent=2).replace("</", "<\\/")
    page_title = _html.escape(scene.get("title", "FONC 边界点几何演示"))
    return _模板.replace("__PAGE_TITLE__", page_title).replace("__SCENE_JSON__", scene_json)


_模板 = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__PAGE_TITLE__</title>
<style>
:root, [data-theme="dark"]{
  --bg:#080c12; --bg-soft:#0e1520; --panel:#101923; --panel-2:#0c141d;
  --ink:#e9f0f8; --muted:#93a4b8; --dim:#6b7c91; --line:rgba(148,163,184,.16);
  --omega:#59e3ff; --omega-fill:rgba(89,227,255,.06);
  --grad:#ff6b6b; --cone:rgba(73,224,194,.12); --cone-line:#49e0c2;
  --dir:#8fc7ff; --tan:#8fc7ff; --ok:#49e0c2; --bad:#ff6b6b; --warn:#49e0c2;
  --contour:rgba(148,163,184,.38); --x1:#ff6b6b; --x2:#49e0c2;
  --halo:#080c12; --shadow:0 30px 70px rgba(0,0,0,.42);
}
[data-theme="light"]{
  --bg:#f7f8fa; --bg-soft:#eef2f6; --panel:#ffffff; --panel-2:#f1f4f7;
  --ink:#17222e; --muted:#556675; --dim:#8493a3; --line:rgba(23,34,46,.14);
  --omega:#3c5488; --omega-fill:rgba(60,84,136,.06);
  --grad:#b2182b; --cone:rgba(0,160,135,.10); --cone-line:#007a68;
  --dir:#4dbbd5; --tan:#111c28; --ok:#007a68; --bad:#b2182b; --warn:#007a68;
  --contour:rgba(23,34,46,.34); --x1:#b2182b; --x2:#007a68;
  --halo:#f7f8fa; --shadow:0 10px 30px rgba(23,34,46,.07);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  min-height:100vh; color:var(--ink);
  background:
    radial-gradient(1100px 600px at 12% -8%, rgba(89,227,255,.10), transparent 60%),
    radial-gradient(900px 560px at 92% 4%, rgba(196,0,255,.08), transparent 60%),
    var(--bg);
  font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,-apple-system,sans-serif;
  -webkit-font-smoothing:antialiased;
}
[data-theme="light"] body{
  background:
    radial-gradient(1000px 560px at 12% -8%, rgba(60,84,136,.05), transparent 60%),
    radial-gradient(820px 500px at 92% 4%, rgba(0,160,135,.04), transparent 60%),
    var(--bg);
}
body::before{
  content:""; position:fixed; inset:0; pointer-events:none; opacity:.35;
  background-image:radial-gradient(var(--line) .6px, transparent .6px);
  background-size:26px 26px; mask-image:linear-gradient(to bottom, #000, transparent 70%);
}
.wrap{max-width:1440px; margin:0 auto; padding:30px 26px 60px; position:relative}
.top{display:flex; justify-content:space-between; gap:24px; align-items:flex-start; margin-bottom:22px}
.kicker{font-size:12px; letter-spacing:.22em; color:var(--muted); text-transform:uppercase; margin-bottom:10px}
h1{
  margin:0 0 10px; font-size:clamp(26px,3vw,40px); line-height:1.2; letter-spacing:.01em;
  font-family:"Noto Serif SC","Songti SC","SimSun",serif; font-weight:700;
}
h1 em{font-style:normal; color:var(--omega)}
.sub{margin:0; max-width:840px; color:var(--muted); font-size:14.5px; line-height:1.8}
.top-actions{display:flex; gap:9px; flex-wrap:wrap; justify-content:flex-end; align-items:flex-start}
.theme-btn{
  flex:0 0 auto; border:1px solid var(--line); background:var(--panel); color:var(--ink);
  border-radius:999px; padding:10px 15px; font-size:13px; cursor:pointer; white-space:nowrap;
  box-shadow:0 6px 20px rgba(0,0,0,.12); transition:.2s; text-decoration:none; display:inline-block;
}
.theme-btn:hover{border-color:var(--omega); transform:translateY(-1px)}
.app{display:grid; grid-template-columns:minmax(0,1.42fr) minmax(350px,.78fr); gap:22px; align-items:start}
.left-col{display:grid; gap:22px; align-content:start; min-width:0}
.card{
  background:linear-gradient(180deg, var(--panel), var(--panel-2));
  border:1px solid var(--line); border-radius:20px; box-shadow:var(--shadow);
}
.stage{padding:16px 16px 14px}
.steps-card{padding:17px 20px 15px}
.steps-card h2{margin:0 0 13px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600}
.steps-card ol.steps-list{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:13px 26px}
.steps-card ol.steps-list li{padding-bottom:0}
.stagebar{display:flex; justify-content:space-between; gap:14px; align-items:center; flex-wrap:wrap; margin-bottom:10px}
.steps{display:flex; gap:6px; flex-wrap:wrap}
.step-chip{
  display:inline-flex; align-items:center; gap:7px; border:1px solid var(--line);
  background:transparent; color:var(--muted); border-radius:999px; padding:6px 11px 6px 7px;
  font-size:12.5px; cursor:pointer; transition:.18s;
}
.step-chip b{
  width:20px; height:20px; display:grid; place-items:center; border-radius:50%;
  background:rgba(148,163,184,.14); color:var(--ink); font-size:11px; font-weight:700;
}
.step-chip:hover{color:var(--ink); border-color:var(--omega)}
.step-chip.active{color:var(--ink); border-color:var(--omega); background:rgba(89,227,255,.10)}
.step-chip.active b{background:var(--omega); color:#071018}
.stage-actions{display:flex; gap:8px; flex-wrap:wrap}
.btn{
  border:1px solid var(--line); background:rgba(148,163,184,.06); color:var(--ink);
  border-radius:10px; padding:8px 12px; font-size:12.5px; cursor:pointer; transition:.18s;
  display:inline-flex; align-items:center; gap:6px;
}
.btn:hover{border-color:var(--omega); background:rgba(89,227,255,.08)}
.btn.primary{border-color:rgba(89,227,255,.45); background:rgba(89,227,255,.12)}
.btn.primary:hover{background:rgba(89,227,255,.2)}
.canvas-wrap{
  border-radius:16px; border:1px solid var(--line); overflow:hidden;
  background:
    radial-gradient(520px 380px at 50% 46%, rgba(89,227,255,.06), transparent 70%),
    var(--panel-2);
}
svg#scene{display:block; width:100%; height:auto; touch-action:none; user-select:none}
.caption{margin:12px 4px 4px; color:var(--muted); font-size:13.5px; line-height:1.75; min-height:48px}
.caption b{color:var(--ink); font-weight:600}
.band-title{display:flex; justify-content:space-between; gap:12px; align-items:baseline; margin:4px 4px 2px; font-size:12px; color:var(--dim)}
.band-title b{color:var(--muted); font-weight:600; letter-spacing:.02em}
svg#band{display:block; width:100%; height:auto; touch-action:none; cursor:ew-resize}
.legend{display:flex; flex-wrap:wrap; gap:8px 16px; margin:8px 4px 0; color:var(--muted); font-size:12px}
.legend span{display:inline-flex; align-items:center; gap:7px}
.swatch{width:16px; height:4px; border-radius:2px; display:inline-block}
.dot-sw{width:9px; height:9px; border-radius:50%; display:inline-block}
.panel{display:grid; gap:16px}
.panel .card{padding:17px 17px 16px}
.panel h2{margin:0 0 12px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600; text-transform:uppercase}
.verdicts{display:grid; gap:10px}
.verdict{
  border:1px solid var(--line); border-radius:14px; padding:12px 13px; background:rgba(148,163,184,.03);
  position:relative; overflow:hidden;
}
.verdict::before{content:""; position:absolute; left:0; top:0; bottom:0; width:3px; background:var(--dim)}
.verdict.bad::before{background:var(--bad)}
.verdict.ok::before{background:var(--ok)}
.verdict .vh{display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:5px}
.verdict .name{font-family:"Cambria Math","STIX Two Math",serif; font-size:18px; font-weight:600}
.badge{font-size:11.5px; padding:3px 9px; border-radius:999px; border:1px solid var(--line); color:var(--muted); white-space:nowrap}
.verdict.bad .badge{color:var(--bad); border-color:rgba(248,113,113,.4); background:rgba(248,113,113,.08)}
.verdict.ok .badge{color:var(--ok); border-color:rgba(73,224,194,.4); background:rgba(73,224,194,.08)}
.verdict p{margin:0; font-size:12.5px; color:var(--muted); line-height:1.7}
.verdict code{font-family:"Cambria Math","STIX Two Math",serif; color:var(--ink); font-size:12.5px}
.seg{display:inline-flex; border:1px solid var(--line); border-radius:10px; padding:3px; gap:3px; margin-bottom:12px}
.seg button{border:0; background:transparent; color:var(--muted); padding:6px 12px; border-radius:7px; font-size:12.5px; cursor:pointer}
.seg button.active{background:rgba(89,227,255,.13); color:var(--ink)}
.kv{display:grid; grid-template-columns:118px minmax(0,1fr); gap:5px 10px; font-size:12.5px; line-height:1.65}
.kv dt{color:var(--dim)}
.kv dd{margin:0; color:var(--ink); font-family:"Cambria Math","STIX Two Math",serif; font-variant-numeric:tabular-nums; overflow-wrap:anywhere}
.kv dd .neg{color:var(--bad)}
.kv dd .pos{color:var(--ok)}
.controls{display:grid; gap:10px; margin-top:13px; padding-top:13px; border-top:1px dashed var(--line)}
.slider{display:grid; grid-template-columns:36px minmax(0,1fr) 60px; gap:9px; align-items:center; font-size:12px; color:var(--muted)}
.slider output{text-align:right; color:var(--ink); font-variant-numeric:tabular-nums}
input[type=range]{width:100%; accent-color:var(--omega); cursor:pointer}
.controls .row{display:flex; gap:8px; flex-wrap:wrap}
ol.steps-list{margin:0; padding:0; list-style:none; counter-reset:s}
ol.steps-list li{
  counter-increment:s; position:relative; padding:0 0 13px 40px; font-size:12.8px; color:var(--muted); line-height:1.75;
}
ol.steps-list li:last-child{padding-bottom:0}
ol.steps-list li::before{
  content:counter(s); position:absolute; left:0; top:0; width:25px; height:25px; border-radius:50%;
  border:1px solid var(--line); display:grid; place-items:center; font-size:11.5px; color:var(--muted);
  background:rgba(148,163,184,.05);
}
ol.steps-list li.active::before{background:var(--omega); border-color:var(--omega); color:#071018}
ol.steps-list b{display:block; color:var(--ink); font-weight:600; margin-bottom:2px}
.insight{
  border:1px solid rgba(73,224,194,.3); background:linear-gradient(180deg, rgba(73,224,194,.08), rgba(73,224,194,.03));
}
.insight h2{color:var(--warn)}
.insight p{margin:0; font-size:12.8px; line-height:1.8; color:var(--muted)}
.insight p b{color:var(--ink)}
ul.checks{list-style:none; margin:0; padding:0; display:grid; gap:9px}
ul.checks li{display:grid; grid-template-columns:minmax(0,1fr) auto; gap:4px 10px; padding-bottom:9px; border-bottom:1px dashed var(--line)}
ul.checks li:last-child{border-bottom:0; padding-bottom:0}
ul.checks .cn{font-size:12.5px; color:var(--ink)}
ul.checks .ce{font-size:11px; color:var(--dim); font-family:"Cambria Math","STIX Two Math",serif}
ul.checks .cs{font-size:11px; align-self:start; padding:2px 8px; border-radius:999px; border:1px solid var(--line); color:var(--ok)}
ul.checks .cs.失败{color:var(--bad); border-color:rgba(248,113,113,.4)}
details.card{padding:13px 17px}
details summary{cursor:pointer; color:var(--muted); font-size:13px; letter-spacing:.03em}
details pre{
  margin:12px 0 8px; max-height:300px; overflow:auto; background:rgba(0,0,0,.18);
  border:1px solid var(--line); border-radius:10px; padding:12px; font-size:11px; line-height:1.6;
  color:var(--muted); font-family:ui-monospace,Consolas,monospace;
}
footer{margin-top:26px; color:var(--dim); font-size:11.5px; line-height:1.8; text-align:center}
.svg-label{paint-order:stroke; stroke:var(--halo); stroke-width:4px; stroke-linejoin:round}
.svg-small{font-size:11px}
@media (max-width:1080px){
  .app{grid-template-columns:1fr}
  .stage{position:static}
  .wrap{padding:22px 16px 46px}
  .top{flex-direction:column}
}
@media (max-width:640px){
  .kv{grid-template-columns:104px minmax(0,1fr)}
  .stagebar{align-items:flex-start}
  .step-chip{font-size:11.5px; padding:5px 8px 5px 6px}
  .step-chip b{width:18px;height:18px}
  .steps-card ol.steps-list{grid-template-columns:1fr}
}
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <div>
      <div class="kicker">最优化方法 · 第 6 章 · 集合约束与无约束优化基础</div>
      <h1>__PAGE_TITLE__</h1>
      <p class="sub" id="subtitle">约束最优解常出现在边界上，此时 ∇f ≠ 0。判断 FONC 只需看梯度与整个可行方向锥的夹角。</p>
    </div>
    <div class="top-actions">
      <a class="theme-btn" href="水平集.html">水平集演示 →</a>
      <a class="theme-btn" href="最速下降.html">最速下降 →</a>
      <a class="theme-btn" href="牛顿法.html">牛顿法 →</a>
      <button class="theme-btn" id="themeBtn" type="button">☀ 亮色</button>
    </div>
  </header>

  <main class="app">
    <div class="left-col">
    <section class="card stage">
      <div class="stagebar">
        <div class="steps" id="stepChips"></div>
        <div class="stage-actions">
          <button class="btn primary" id="playBtn" type="button">▶ 扫描可行方向</button>
          <button class="btn" id="resetBtn" type="button">↺ 重置</button>
        </div>
      </div>

      <div class="canvas-wrap">
        <svg id="scene" viewBox="0 0 760 620" role="img" aria-label="椭圆可行域上两个边界点的 FONC 几何演示"></svg>
      </div>

      <div class="caption" id="caption"></div>

      <div class="band-title">
        <b>整个可行方向锥：d(ψ) = n<sub>in</sub>cosψ + t sinψ</b>
        <span id="bandHint">红色 = 下降方向</span>
      </div>
      <svg id="band" viewBox="0 0 600 64" role="img" aria-label="可行方向扫描带"></svg>

      <div class="legend">
        <span><i class="swatch" style="background:var(--grad)"></i>∇f（指向 f 增大）</span>
        <span><i class="swatch" style="background:var(--cone-line)"></i>可行方向锥 / 切线</span>
        <span><i class="swatch" style="background:var(--dir)"></i>当前可行方向 d</span>
        <span><i class="swatch" style="background:var(--omega)"></i>过 x₁ 的等高线</span>
        <span><i class="swatch" style="background:var(--warn)"></i>过 x₂ 的等高线（相切）</span>
        <span><i class="dot-sw" style="background:var(--x1)"></i>x₁</span>
        <span><i class="dot-sw" style="background:var(--x2)"></i>x₂</span>
      </div>
    </section>

    <section class="card steps-card">
      <h2>读这张图的四个步骤</h2>
      <ol class="steps-list" id="stepList"></ol>
    </section>
    </div>

    <aside class="panel">
      <section class="card">
        <h2>逐点判定</h2>
        <div class="verdicts" id="verdicts"></div>
      </section>

      <section class="card">
        <h2>逐点读数</h2>
        <div class="seg" id="pointTabs"></div>
        <dl class="kv" id="readout"></dl>
        <div class="controls">
          <label class="slider"><span>θ₁</span><input id="th1" type="range" min="-180" max="180" step="1"><output id="th1v"></output></label>
          <label class="slider"><span>θ₂</span><input id="th2" type="range" min="-180" max="180" step="1"><output id="th2v"></output></label>
          <label class="slider"><span>ψ</span><input id="psi" type="range" min="-89" max="89" step="1"><output id="psiv"></output></label>
          <div class="row">
            <button class="btn" id="playBtn2" type="button">▶ 扫描</button>
            <button class="btn" id="tangentBtn" type="button">⟂ 吸附 x₂ 切点</button>
          </div>
        </div>
      </section>

      <section class="card insight">
        <h2>关键：为什么 x₂ 满足</h2>
        <p id="insight"></p>
      </section>

      <section class="card">
        <h2>独立核验</h2>
        <ul class="checks" id="checks"></ul>
      </section>

      <details class="card">
        <summary>Scene JSON（已核验，可下载）</summary>
        <pre id="sceneJson"></pre>
        <button class="btn" id="downloadBtn" type="button">下载 Scene JSON</button>
      </details>
    </aside>
  </main>

  <footer>
    由「看见变换智能体」的 <b>最优化FONC</b> 技能编译：Scene JSON → 本地渲染 → 独立核验。<br>
    页面不依赖网络与第三方库；拖拽只改变几何位置，数学判定始终由同一套规则复算。
  </footer>
</div>

<script type="application/json" id="scene-data">__SCENE_JSON__</script>
<script>
(function(){
"use strict";
const scene = JSON.parse(document.getElementById("scene-data").textContent);
const $ = (id) => document.getElementById(id);
const D2R = Math.PI / 180, R2D = 180 / Math.PI;
const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
const fmt = (x, n = 3) => (Math.abs(x) < 5e-16 ? 0 : x).toFixed(n);
const V = {
  add:(a,b)=>[a[0]+b[0], a[1]+b[1]],
  sub:(a,b)=>[a[0]-b[0], a[1]-b[1]],
  mul:(a,s)=>[a[0]*s, a[1]*s],
  dot:(a,b)=>a[0]*b[0] + a[1]*b[1],
  len:(a)=>Math.hypot(a[0], a[1]),
  unit:(a)=>{ const n = Math.hypot(a[0], a[1]) || 1; return [a[0]/n, a[1]/n]; }
};

const a = scene.region.a, b = scene.region.b;
const alpha = scene.objective.alpha, beta = scene.objective.beta;
const pointsMeta = scene.points;
const initTheta = [pointsMeta[0].theta_deg * D2R, pointsMeta[1].theta_deg * D2R];
const initPsi1 = pointsMeta[0].psi_deg;
const tol = 1e-7;

const S = {
  theta: [initTheta[0], initTheta[1]],
  psi1: initPsi1,
  sweep: initPsi1,
  selected: 0,
  sweeping: false,
  step: 0,
  drag: -1,
  lastT: 0,
  dir: 1,
  theme: new URLSearchParams(location.search).get("theme") || scene.theme || "dark",
  raf: 0
};

/* ---------- geometry ---------- */
function pointAt(th){ return [a*Math.cos(th), b*Math.sin(th)]; }
function gradAt(p){ return [-1, alpha + beta*p[1]]; }
function fAt(p){ return -p[0] + alpha*p[1] + 0.5*beta*p[1]*p[1]; }
function normalOutAt(p){ return V.unit([p[0]/(a*a), p[1]/(b*b)]); }
function tangentAt(th){ return V.unit([a*Math.sin(th), -b*Math.cos(th)]); }
function dirAt(th, psi){
  const p = pointAt(th);
  const nIn = V.mul(normalOutAt(p), -1);
  const t = tangentAt(th);
  return V.add(V.mul(nIn, Math.cos(psi)), V.mul(t, Math.sin(psi)));
}
function angleBetween(u, v){
  const d = V.dot(u, v) / ((V.len(u)||1) * (V.len(v)||1));
  return Math.acos(clamp(d, -1, 1)) * R2D;
}
function analyze(i){
  const th = S.theta[i];
  const p = pointAt(th);
  const g = gradAt(p);
  const nOut = normalOutAt(p);
  const nIn = V.mul(nOut, -1);
  const t = tangentAt(th);
  const gnOut = V.dot(g, nOut);
  const gt = V.dot(g, t);
  const fonc = Math.abs(gt) < tol && gnOut < 0;

  let minDot = Infinity, minPsi = 0;
  const N = 720;
  for (let k=0; k<=N; k++){
    const psi = -Math.PI/2 + Math.PI*k/N;
    const d = dirAt(th, psi);
    const dot = V.dot(g, d);
    if (dot < minDot){ minDot = dot; minPsi = psi; }
  }

  let curPsiDeg;
  if (i === 0) curPsiDeg = (S.selected === 0 ? S.sweep : S.psi1);
  else curPsiDeg = (S.selected === 1 ? S.sweep : 0);
  const d = dirAt(th, curPsiDeg*D2R);
  const dot = V.dot(g, d);
  const feasible = V.dot(nOut, d) < 0;

  const wIt = Math.abs(gt) > tol ? (gt < 0 ? 1 : -1) : 0;
  const witnessPsi = wIt !== 0 ? wIt*89*D2R : 0;
  const witness = dirAt(th, witnessPsi);

  return {
    i, th, p, g, nOut, nIn, t,
    gnOut, gnIn: -gnOut, gt, fonc,
    minDot, minPsi: minPsi*R2D,
    curPsiDeg, d, dot, feasible,
    angle: angleBetween(g, d),
    witness, witnessDot: V.dot(g, witness),
    fval: fAt(p)
  };
}

/* ---------- svg helpers ---------- */
const W = 760, H = 620, CX = 385, CY = 305, SCALE = 105;
const sx = (p) => [CX + p[0]*SCALE, CY - p[1]*SCALE];
const fmtPt = (p) => "(" + fmt(p[0]) + ", " + fmt(p[1]) + ")";
function el(tag, attrs, inner){
  let s = "<" + tag;
  for (const k in attrs) s += " " + k + '="' + attrs[k] + '"';
  return s + ">" + (inner || "") + "</" + tag + ">";
}
function line(p, q, color, width, dash, opacity){
  const A = sx(p), B = sx(q);
  return el("line", {
    x1:A[0].toFixed(2), y1:A[1].toFixed(2), x2:B[0].toFixed(2), y2:B[1].toFixed(2),
    stroke:color, "stroke-width":width, "stroke-linecap":"round",
    "stroke-dasharray":dash || "none", opacity:(opacity === undefined ? 1 : opacity)
  });
}
function arrow(p, q, color, width, dash, opacity){
  const A = sx(p), B = sx(q);
  const dx = B[0]-A[0], dy = B[1]-A[1];
  const L = Math.hypot(dx, dy);
  if (L < 1.5) return "";
  const ux = dx/L, uy = dy/L;
  const head = Math.min(11, L*0.42);
  const bx = B[0]-ux*head, by = B[1]-uy*head;
  const nx = -uy, ny = ux;
  const poly = B[0].toFixed(2)+","+B[1].toFixed(2)+" "+
    (bx+nx*head*0.5).toFixed(2)+","+(by+ny*head*0.5).toFixed(2)+" "+
    (bx-nx*head*0.5).toFixed(2)+","+(by-ny*head*0.5).toFixed(2);
  return el("line", {
    x1:A[0].toFixed(2), y1:A[1].toFixed(2), x2:bx.toFixed(2), y2:by.toFixed(2),
    stroke:color, "stroke-width":width, "stroke-linecap":"round",
    "stroke-dasharray":dash || "none", opacity:(opacity === undefined ? 1 : opacity)
  }) + el("polygon", {points:poly, fill:color, opacity:(opacity === undefined ? 1 : opacity)});
}
function label(p, text, color, dx, dy, anchor, size, weight){
  const A = sx(p);
  return el("text", {
    x:(A[0]+(dx||0)).toFixed(2), y:(A[1]+(dy||0)).toFixed(2),
    fill:color, "text-anchor":anchor || "middle",
    "font-size":size || 13, "font-weight":weight || 500,
    "font-family":'"Cambria Math","STIX Two Math","Noto Serif SC",serif',
    class:"svg-label"
  }, text);
}
function opacityFor(layer){
  if (S.step === 0) return 1;
  const table = {
    1:{contours:1, cone:.10, grad:.10, dir:.04, angle:0, verdict:.10},
    2:{contours:.85, cone:.16, grad:1, dir:.12, angle:0, verdict:.12},
    3:{contours:.66, cone:1, grad:.82, dir:1, angle:.12, verdict:.25},
    4:{contours:.78, cone:.92, grad:1, dir:1, angle:1, verdict:1}
  };
  return (table[S.step] || table[1])[layer];
}

/* ---------- main scene drawing ---------- */
function drawScene(data){
  const x1 = data[0], x2 = data[1];
  const parts = [];

  parts.push('<defs>');
  parts.push('<radialGradient id="omegaFill" cx="42%" cy="38%" r="70%">'
    + '<stop offset="0%" stop-color="var(--omega)" stop-opacity=".13"/>'
    + '<stop offset="100%" stop-color="var(--omega)" stop-opacity=".025"/></radialGradient>');
  parts.push('<clipPath id="plotClip"><rect x="0" y="0" width="760" height="620"/></clipPath>');
  parts.push('</defs>');

  /* ellipse + subtle rings */
  parts.push('<g clip-path="url(#plotClip)">');
  for (let k=1; k<=2; k++){
    parts.push(el("ellipse", {
      cx:CX, cy:CY, rx:(a*SCALE*k/3).toFixed(1), ry:(b*SCALE*k/3).toFixed(1),
      fill:"none", stroke:"var(--line)", "stroke-width":.7, "stroke-dasharray":"2 7"
    }));
  }
  parts.push(el("ellipse", {
    cx:CX, cy:CY, rx:(a*SCALE).toFixed(1), ry:(b*SCALE).toFixed(1),
    fill:"url(#omegaFill)", stroke:"var(--omega)", "stroke-width":2.4
  }));

  /* contours */
  parts.push('<g opacity="'+opacityFor("contours")+'">');
  const yMin = -2.35, yMax = 2.35, steps = 120;
  scene.contours.forEach((c, idx) => {
    let d = "";
    for (let k=0; k<=steps; k++){
      const y = yMin + (yMax-yMin)*k/steps;
      const x = alpha*y + 0.5*beta*y*y - c;
      const P = sx([x, y]);
      d += (k ? "L" : "M") + P[0].toFixed(1) + " " + P[1].toFixed(1) + " ";
    }
    parts.push(el("path", {
      d:d, fill:"none", stroke:"var(--contour)", "stroke-width":1.15,
      "stroke-dasharray":"5 6", opacity:.9
    }));
    const ly = .2, lx = alpha*ly + 0.5*beta*ly*ly - c;
    parts.push(label([lx, ly], "f="+c, "var(--dim)", 0, -6, "middle", 11.5, 500));
  });

  /* highlighted contours through x1 and x2 */
  [x1, x2].forEach((pt, idx) => {
    const c = pt.fval;
    let d = "";
    for (let k=0; k<=steps; k++){
      const y = yMin + (yMax-yMin)*k/steps;
      const x = alpha*y + 0.5*beta*y*y - c;
      const P = sx([x, y]);
      d += (k ? "L" : "M") + P[0].toFixed(1) + " " + P[1].toFixed(1) + " ";
    }
    parts.push(el("path", {
      d:d, fill:"none", stroke:(idx ? "var(--warn)" : "var(--omega)"),
      "stroke-width":2.1, opacity:.8,
      "stroke-dasharray":(idx ? "none" : "10 5")
    }));
    const ly = idx ? -1.8 : 0.0;
    const lx = alpha*ly + 0.5*beta*ly*ly - c;
    parts.push(label([lx, ly], idx ? "f=f(x₂)" : "f=f(x₁)",
      idx ? "var(--warn)" : "var(--omega)", 0, idx ? 18 : -10, "middle", 10.5, 600));
  });
  parts.push('</g>');

  /* omega label */
  parts.push(label([-.62, -.72], "Ω", "var(--omega)", 0, 0, "middle", 25, 700, ));
  parts.push(label([0, .95], "可行域", "var(--dim)", -20, 0, "middle", 11, 400));

  /* feasible cones */
  parts.push('<g opacity="'+opacityFor("cone")+'">');
  data.forEach((pt, idx) => {
    const r = .94, N = 44;
    const pathPts = [];
    for (let k=0; k<=N; k++){
      const psi = -Math.PI/2 + Math.PI*k/N;
      pathPts.push(sx(V.add(pt.p, V.mul(dirAt(pt.th, psi), r))));
    }
    let d = "M " + pathPts[0][0].toFixed(1) + " " + pathPts[0][1].toFixed(1) + " ";
    for (let k=1; k<pathPts.length; k++) d += "L " + pathPts[k][0].toFixed(1) + " " + pathPts[k][1].toFixed(1) + " ";
    d += "Z";
    parts.push(el("path", {d:d, fill:"var(--cone)", stroke:"none"}));
    /* tangent diameter */
    const t = pt.t, p0 = V.add(pt.p, V.mul(t, -r)), p1 = V.add(pt.p, V.mul(t, r));
    parts.push(line(p0, p1, "var(--cone-line)", 1.2, "5 5", .85));
    /* right-angle mark at x2 (gradient ∥ normal) */
    if (idx === 1){
      const A = sx(V.add(pt.p, V.mul(pt.nIn, .17)));
      const B = sx(V.add(pt.p, V.mul(pt.t, .17)));
      const C = sx(V.add(V.add(pt.p, V.mul(pt.nIn, .17)), V.mul(pt.t, .17)));
      parts.push(el("polyline", {
        points:A[0].toFixed(1)+","+A[1].toFixed(1)+" "+C[0].toFixed(1)+","+C[1].toFixed(1)+" "+B[0].toFixed(1)+","+B[1].toFixed(1),
        fill:"none", stroke:"var(--ok)", "stroke-width":1.2, opacity:.9
      }));
    }
    const lp = V.add(V.add(pt.p, V.mul(pt.nIn, r*.55)), V.mul(pt.t, r*.55));
    parts.push(label(lp, "可行锥", "var(--cone-line)", 0, 0, "middle", 11, 500));
  });
  parts.push('</g>');

  /* inward normal at x1 + gradients */
  parts.push('<g opacity="'+opacityFor("grad")+'">');
  parts.push(line(x1.p, V.add(x1.p, V.mul(x1.nIn, .72)), "var(--tan)", 1.4, "2 5", .9));
  parts.push(label(V.add(x1.p, V.mul(x1.nIn, .72)), "n_in", "var(--tan)", 10, 14, "start", 11.5, 500));
  data.forEach((pt, idx) => {
    const L = .96;
    const tip = V.add(pt.p, V.mul(V.unit(pt.g), L));
    parts.push(arrow(pt.p, tip, "var(--grad)", 2.6, null, 1));
    if (idx === 0){
      parts.push(label(tip, "∇f(x₁)", "var(--grad)", -14, -16, "middle", 14, 600));
    } else {
      parts.push(label(tip, "∇f(x₂) ∥ n_in", "var(--grad)", -10, -12, "middle", 13, 600));
    }
  });
  parts.push('</g>');

  /* current direction arrows */
  parts.push('<g opacity="'+opacityFor("dir")+'">');
  /* fixed d1 at x1 */
  {
    const d = dirAt(x1.th, S.psi1*D2R);
    const tip = V.add(x1.p, V.mul(d, .97));
    parts.push(arrow(x1.p, tip, "var(--dir)", 2.4, null, .95));
    parts.push(label(tip, "d₁", "var(--dir)", 8, -8, "start", 14, 700));
  }
  /* sweep arrow at selected point */
  {
    const pt = data[S.selected];
    const tip = V.add(pt.p, V.mul(pt.d, .97));
    const showSweep = ((S.selected === 1) || Math.abs(S.sweep - S.psi1) > .8)
      && pt.angle > 2.5;
    if (showSweep){
      parts.push(arrow(pt.p, tip, "var(--dir)", 2.2, "7 4", .95));
      parts.push(label(tip, "d", "var(--dir)", 9, -8, "start", 13.5, 700));
    }
  }
  parts.push('</g>');

  /* angle arcs */
  parts.push('<g opacity="'+opacityFor("angle")+'">');
  data.forEach((pt, idx) => {
    if (pt.angle < 2) return;
    const dot = pt.dot;
    const color = dot < -1e-9 ? "var(--bad)" : "var(--ok)";
    const r = .62;
    const a1 = Math.atan2(pt.g[1], pt.g[0]);
    let a2 = Math.atan2(pt.d[1], pt.d[0]);
    let delta = a2 - a1;
    while (delta > Math.PI) delta -= Math.PI*2;
    while (delta < -Math.PI) delta += Math.PI*2;
    let d = "";
    const N = 26;
    for (let k=0; k<=N; k++){
      const ang = a1 + delta*k/N;
      const P = sx([pt.p[0] + r*Math.cos(ang), pt.p[1] + r*Math.sin(ang)]);
      d += (k ? "L" : "M") + P[0].toFixed(1) + " " + P[1].toFixed(1) + " ";
    }
    parts.push(el("path", {d:d, fill:"none", stroke:color, "stroke-width":2, opacity:.95}));
    const mid = a1 + delta/2;
    const lp = [pt.p[0] + (r+.13)*Math.cos(mid), pt.p[1] + (r+.13)*Math.sin(mid)];
    parts.push(label(lp, "θ=" + pt.angle.toFixed(1) + "°", color, 0, 0, "middle", 11.5, 600));
  });
  parts.push('</g>');

  /* points + live verdict chips */
  parts.push('<g class="layer-points">');
  data.forEach((pt, idx) => {
    const P = sx(pt.p);
    const col = idx ? "var(--x2)" : "var(--x1)";
    parts.push(el("circle", {cx:P[0].toFixed(1), cy:P[1].toFixed(1), r:7.5,
      fill:col, stroke:"var(--halo)", "stroke-width":2.5}));
    parts.push(el("circle", {cx:P[0].toFixed(1), cy:P[1].toFixed(1), r:14,
      fill:"none", stroke:col, "stroke-width":1, opacity:.35}));
    parts.push(label(pt.p, idx ? "x₂" : "x₁", "var(--ink)", idx ? 15 : -16, 24, "middle", 16, 600));
  });
  parts.push('</g>');

  parts.push('<g opacity="'+opacityFor("verdict")+'">');
  data.forEach((pt, idx) => {
    const P = sx(pt.p);
    const ok = pt.fonc;
    const text = ok ? "满足 FONC" : "不满足 FONC";
    const col = ok ? "var(--ok)" : "var(--bad)";
    const bx = idx ? P[0]-58 : P[0]-132;
    const by = idx ? P[1]+42 : P[1]+66;
    parts.push(el("rect", {x:bx, y:by, width:112, height:24, rx:12,
      fill:"var(--panel)", stroke:col, "stroke-width":1, opacity:.94}));
    parts.push(el("text", {x:(bx+56), y:(by+16), fill:col, "text-anchor":"middle",
      "font-size":11.5, "font-weight":700, "font-family":"inherit"}, text));
  });
  parts.push('</g>');

  parts.push('</g>'); /* clip */
  return parts.join("");
}

/* ---------- scan band ---------- */
function drawBand(){
  const data = analyze(S.selected);
  const Wb = 600, x0 = 24, x1 = 576, top = 16, hgt = 22, N = 180;
  let out = "";
  for (let k=0; k<N; k++){
    const psi = (-90 + 180*(k+0.5)/N) * D2R;
    const d = dirAt(data.th, psi);
    const dot = V.dot(data.g, d);
    const col = dot < -1e-6 ? "var(--bad)" : (dot > 1e-6 ? "var(--ok)" : "var(--dim)");
    const xa = x0 + (x1-x0)*k/N, xb = x0 + (x1-x0)*(k+1)/N;
    out += el("rect", {x:xa.toFixed(2), y:top, width:(xb-xa+0.7).toFixed(2), height:hgt,
      fill:col, opacity:.9});
  }
  const cur = x0 + (x1-x0)*((S.sweep+90)/180);
  out += el("line", {x1:cur.toFixed(1), y1:top-6, x2:cur.toFixed(1), y2:top+hgt+7,
    stroke:"var(--ink)", "stroke-width":2});
  out += el("polygon", {points:(cur-6).toFixed(1)+","+(top-7)+" "+(cur+6).toFixed(1)+","+(top-7)+" "+cur.toFixed(1)+","+(top-1),
    fill:"var(--ink)"});
  out += el("text", {x:x0, y:top+hgt+22, fill:"var(--dim)", "font-size":11, "text-anchor":"start",
    "font-family":"inherit"}, "−90° 切向");
  out += el("text", {x:(x0+x1)/2, y:top+hgt+22, fill:"var(--dim)", "font-size":11, "text-anchor":"middle",
    "font-family":"inherit"}, "0°（内法向）");
  out += el("text", {x:x1, y:top+hgt+22, fill:"var(--dim)", "font-size":11, "text-anchor":"end",
    "font-family":"inherit"}, "+90° 切向");
  const minTxt = "min ⟨∇f,d⟩ = " + fmt(data.minDot, 3);
  out += el("text", {x:x0, y:12, fill:data.minDot < -1e-6 ? "var(--bad)" : "var(--ok)",
    "font-size":11.5, "text-anchor":"start", "font-weight":600, "font-family":"inherit"}, minTxt);
  out += el("text", {x:x1, y:12, fill:"var(--dim)", "font-size":11, "text-anchor":"end",
    "font-family":"inherit"}, "ψ = " + S.sweep.toFixed(0) + "°");
  $("band").innerHTML = out;
}

/* ---------- panel ---------- */
function renderVerdicts(data){
  const cards = data.map((pt, idx) => {
    const ok = pt.fonc;
    const name = idx ? "x₂" : "x₁";
    let text;
    if (idx === 0){
      text = ok
        ? "当前 ∇f 恰好沿内法向，可行锥内所有方向的内积都 ≥ 0。FONC 通过，但这只是“候选”。"
        : "<code>min⟨∇f,d⟩ = " + fmt(pt.minDot, 3) + " &lt; 0</code>。存在可行方向（如 d₁，内积 " +
          fmt(pt.dot, 3) + "）使夹角为钝角；沿它走一小步，f 下降且仍在 Ω 内 ⇒ x₁ 必不是局部极小点。";
    } else {
      text = ok
        ? "∇f 沿内法向，切向分量 |g·t| = " + Math.abs(pt.gt).toExponential(1) +
          " ≈ 0；整个可行锥内积 ≥ 0。满足 FONC，只说明 x₂ <b>可能</b>是局部极小点。"
        : "∇f 偏离内法向，|g·t| = " + Math.abs(pt.gt).toFixed(3) +
          "；可行锥内已出现下降方向（最小值 " + fmt(pt.minDot, 3) + " &lt; 0），FONC 失效。把 x₂ 拖回切点可恢复。";
    }
    return '<div class="verdict ' + (ok ? "ok" : "bad") + '">'
      + '<div class="vh"><span class="name">' + name + '</span>'
      + '<span class="badge">' + (ok ? "满足 FONC" : "不满足 FONC") + '</span></div>'
      + '<p>' + text + '</p></div>';
  }).join("");
  $("verdicts").innerHTML = cards;
}

function renderReadout(data){
  const p = data;
  const name = S.selected ? "x₂" : "x₁";
  const signDot = p.dot < -1e-9 ? "neg" : "pos";
  const signMin = p.minDot < -1e-6 ? "neg" : "pos";
  const outward = p.gnOut > 0;
  $("readout").innerHTML =
    "<dt>选中点</dt><dd>" + name + "（θ = " + (p.th*R2D).toFixed(1) + "°）</dd>" +
    "<dt>位置</dt><dd>" + fmtPt(p.p) + "</dd>" +
    "<dt>f 值</dt><dd>" + fmt(p.fval, 4) + "</dd>" +
    "<dt>∇f</dt><dd>" + fmtPt(p.g) + "</dd>" +
    "<dt>内法向 n_in</dt><dd>" + fmtPt(p.nIn) + "</dd>" +
    "<dt>g·n_in</dt><dd class=\"" + (outward ? "neg" : "pos") + "\">" + fmt(p.gnIn, 4) +
      (outward ? "（梯度朝外）" : "（梯度朝内）") + "</dd>" +
    "<dt>切向分量 g·t</dt><dd>" + fmt(p.gt, 4) + "</dd>" +
    "<dt>当前方向 d</dt><dd>" + fmtPt(p.d) + "（ψ = " + p.curPsiDeg.toFixed(0) + "°）</dd>" +
    "<dt>⟨∇f, d⟩</dt><dd class=\"" + signDot + "\">" + fmt(p.dot, 4) + "</dd>" +
    "<dt>夹角</dt><dd class=\"" + signDot + "\">" + p.angle.toFixed(1) + "°</dd>" +
    "<dt>可行锥最小值</dt><dd class=\"" + signMin + "\">" + fmt(p.minDot, 4) + "</dd>" +
    "<dt>FONC</dt><dd class=\"" + (p.fonc ? "pos" : "neg") + "\">" + (p.fonc ? "满足（仅必要）" : "不满足") + "</dd>";
}

function renderStepList(){
  document.querySelectorAll("#stepChips .step-chip").forEach(b => {
    b.classList.toggle("active", Number(b.dataset.step) === S.step);
  });
  document.querySelectorAll("#stepList li").forEach((li, i) => {
    li.classList.toggle("active", (i+1) === S.step);
  });
  let text;
  if (S.step === 0){
    text = "<b>全图。</b>拖动 x₁ / x₂ 沿椭圆边界移动；拖动下方扫描带或点“扫描可行方向”，观察整个锥内内积符号的变化。";
  } else {
    const st = scene.steps[S.step-1];
    text = "<b>" + st.title + "。</b>" + st.body;
  }
  $("caption").innerHTML = text;
}

function renderChecks(){
  $("checks").innerHTML = scene.checks.map(c => (
    '<li><div><div class="cn">' + c.name + '</div><div class="ce">' + c.expression + '</div></div>'
    + '<span class="cs ' + c.status + '">' + c.status + '</span></li>'
  )).join("");
}

function syncControls(data){
  $("th1").value = Math.round(S.theta[0]*R2D);
  $("th2").value = Math.round(S.theta[1]*R2D);
  $("psi").value = Math.round(S.sweep);
  $("th1v").textContent = (S.theta[0]*R2D).toFixed(0) + "°";
  $("th2v").textContent = (S.theta[1]*R2D).toFixed(0) + "°";
  $("psiv").textContent = S.sweep.toFixed(0) + "°";
  document.querySelectorAll("#pointTabs button").forEach((b, i) => {
    b.classList.toggle("active", i === S.selected);
  });
  const on = S.sweeping;
  $("playBtn").textContent = on ? "❚❚ 暂停扫描" : "▶ 扫描可行方向";
  $("playBtn2").textContent = on ? "❚❚ 暂停" : "▶ 扫描";
}

function renderAll(){
  const data = [analyze(0), analyze(1)];
  $("scene").innerHTML = drawScene(data);
  $("band").innerHTML = "";
  drawBand();
  renderVerdicts(data);
  renderReadout(data[S.selected]);
  renderStepList();
  syncControls(data);
}

/* ---------- interaction ---------- */
function svgHit(evt){
  const svg = $("scene");
  const r = svg.getBoundingClientRect();
  const x = (evt.clientX - r.left) * W / r.width;
  const y = (evt.clientY - r.top) * H / r.height;
  for (let i=0; i<2; i++){
    const P = sx(pointAt(S.theta[i]));
    if (Math.hypot(x-P[0], y-P[1]) < 24) return i;
  }
  return -1;
}
function pointerToMath(evt){
  const svg = $("scene");
  const r = svg.getBoundingClientRect();
  const x = (evt.clientX - r.left) * W / r.width;
  const y = (evt.clientY - r.top) * H / r.height;
  return [(x-CX)/SCALE, (CY-y)/SCALE];
}
function stopSweep(){
  S.sweeping = false;
  if (S.raf){ cancelAnimationFrame(S.raf); S.raf = 0; }
}
function toggleSweep(){
  if (S.sweeping){ stopSweep(); renderAll(); return; }
  S.sweeping = true;
  S.lastT = 0;
  const tick = (t) => {
    if (!S.sweeping) return;
    if (!S.lastT) S.lastT = t;
    if (t - S.lastT > 42){
      S.sweep += S.dir * 2.1;
      if (S.sweep > 89){ S.sweep = 89; S.dir = -1; }
      if (S.sweep < -89){ S.sweep = -89; S.dir = 1; }
      renderAll();
      S.lastT = t;
    }
    S.raf = requestAnimationFrame(tick);
  };
  S.raf = requestAnimationFrame(tick);
}

function bind(){
  const svg = $("scene");
  svg.addEventListener("pointerdown", (e) => {
    const i = svgHit(e);
    if (i >= 0){
      stopSweep();
      S.drag = i;
      S.selected = i;
      S.sweep = i === 0 ? S.psi1 : 0;
      svg.setPointerCapture && svg.setPointerCapture(e.pointerId);
      renderAll();
      e.preventDefault();
    }
  });
  svg.addEventListener("pointermove", (e) => {
    if (S.drag < 0) return;
    const [mx, my] = pointerToMath(e);
    S.theta[S.drag] = Math.atan2(my / b, mx / a);
    if (S.drag === 0 && S.theta[0] > Math.PI) S.theta[0] -= Math.PI*2;
    renderAll();
    e.preventDefault();
  });
  const end = (e) => { S.drag = -1; };
  svg.addEventListener("pointerup", end);
  svg.addEventListener("pointercancel", end);

  $("th1").addEventListener("input", (e) => {
    stopSweep();
    S.theta[0] = Number(e.target.value) * D2R;
    renderAll();
  });
  $("th2").addEventListener("input", (e) => {
    stopSweep();
    S.theta[1] = Number(e.target.value) * D2R;
    renderAll();
  });
  $("psi").addEventListener("input", (e) => {
    stopSweep();
    S.sweep = Number(e.target.value);
    renderAll();
  });

  $("playBtn").addEventListener("click", toggleSweep);
  $("playBtn2").addEventListener("click", toggleSweep);
  $("resetBtn").addEventListener("click", () => {
    stopSweep();
    S.theta = [initTheta[0], initTheta[1]];
    S.sweep = initPsi1;
    S.psi1 = initPsi1;
    S.selected = 0;
    S.step = 0;
    S.dir = 1;
    renderAll();
  });
  $("tangentBtn").addEventListener("click", () => {
    stopSweep();
    S.theta[1] = pointsMeta[1].theta_deg * D2R;
    S.selected = 1;
    S.sweep = 0;
    renderAll();
  });

  document.querySelectorAll("#stepChips .step-chip").forEach(btn => {
    btn.addEventListener("click", () => {
      S.step = Number(btn.dataset.step);
      renderAll();
    });
  });

  const band = $("band");
  const setFromBand = (e) => {
    const r = band.getBoundingClientRect();
    const x = (e.clientX - r.left) * 600 / r.width;
    const frac = clamp((x-24)/(576-24), 0, 1);
    stopSweep();
    S.sweep = -90 + 180*frac;
    renderAll();
  };
  band.addEventListener("pointerdown", (e) => {
    band.setPointerCapture && band.setPointerCapture(e.pointerId);
    setFromBand(e);
    e.preventDefault();
  });
  band.addEventListener("pointermove", (e) => {
    if (e.buttons) setFromBand(e);
  });

  $("themeBtn").addEventListener("click", () => {
    S.theme = S.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = S.theme;
    updateThemeBtn();
    renderAll();
  });

  $("downloadBtn").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(scene, null, 2)], {type:"application/json"});
    const url = URL.createObjectURL(blob);
    const aEl = document.createElement("a");
    aEl.href = url;
    aEl.download = "FONC场景.json";
    aEl.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
  });
}

function updateThemeBtn(){
  $("themeBtn").textContent = S.theme === "dark" ? "☀ 亮色" : "☾ 暗色";
}

function buildStaticUI(){
  const chips = ['<button class="step-chip active" data-step="0"><b>全</b>全图</button>'];
  scene.steps.forEach((s, i) => {
    chips.push('<button class="step-chip" data-step="' + (i+1) + '"><b>' + (i+1) + '</b>' + s.title + '</button>');
  });
  $("stepChips").innerHTML = chips.join("");
  $("stepList").innerHTML = scene.steps.map(s =>
    '<li><b>' + s.title + '</b>' + s.body + '</li>').join("");
  $("pointTabs").innerHTML =
    '<button class="active" data-point="0">x₁</button><button data-point="1">x₂</button>';
  document.querySelectorAll("#pointTabs button").forEach((btn) => {
    btn.addEventListener("click", () => {
      stopSweep();
      S.selected = Number(btn.dataset.point);
      S.sweep = S.selected === 0 ? S.psi1 : 0;
      renderAll();
    });
  });
  $("insight").innerHTML = scene.insight;
  $("subtitle").textContent = scene.subtitle;
  $("sceneJson").textContent = JSON.stringify(scene, null, 2);
  renderChecks();
}

/* ---------- start ---------- */
document.documentElement.dataset.theme = S.theme;
updateThemeBtn();
buildStaticUI();
bind();
renderAll();
})();
</script>
</body>
</html>
"""
