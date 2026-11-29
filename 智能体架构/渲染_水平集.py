"""水平集场景的本地渲染器（公共层重构版）。

输出单文件、零依赖的交互页：
- 3D：曲面 z=f(x₁,x₂)、截平面 z=C、交线、竖直投影、底面等高线；
- 2D：俯视等高线图、参数化 r(t) 的动点、切向 r'(t) 与梯度 ∇f；
- 控件：C、t、分支、参考等高线、投影线、视角、亮/暗主题；
- 四步读图：曲面 → 截平面 → 投影 → 参数化。

页面外壳、CSS 令牌、画布、主题、拖拽、下载与通用面板来自 渲染_公共。
渲染器只读 Scene JSON，不参与数学判断。
"""
from __future__ import annotations

from typing import Any

from 渲染_公共 import 页面骨架, 通用侧栏HTML


def render_level_html(scene: dict[str, Any], 档位: str = "精致") -> str:
    return 页面骨架(
        标题=scene.get("title", "水平集与等高线"),
        眉标="最优化方法 · 第 6 章 · 水平集与等高线",
        主标题HTML="水平集与等高线：<em>把曲面切成曲线</em>",
        副标题=scene.get("subtitle", ""),
        顶部动作=(
            '<a class="nav-btn" href="index.html">FONC 边界点 →</a>'
            '<a class="nav-btn" href="最速下降.html">最速下降 →</a>'
            '<a class="nav-btn" href="牛顿法.html">牛顿法 →</a>'
            '<button class="theme-btn 主题按钮" id="themeBtn" type="button">☀ 亮色</button>'
        ),
        主体HTML=_主体.replace("__通用侧栏__", 通用侧栏HTML(说明="独立核验")),
        附加CSS=_附加CSS,
        脚本=_脚本,
        场景=scene,
        档位=档位,
        扩展变量="""html[data-theme="dark"]{
  --accent:#49e0c2; --accent-soft:rgba(73,224,194,.12);
  --glow-1:rgba(73,224,194,.10); --glow-2:rgba(89,227,255,.07);
  --canvas-glow:rgba(73,224,194,.05);
}
html[data-theme="light"]{
  --accent:#3c5488; --accent-soft:rgba(60,84,136,.10);
  --glow-1:rgba(60,84,136,.05); --glow-2:rgba(0,160,135,.04);
  --canvas-glow:rgba(60,84,136,.03);
}""",
        页脚=(
            "由「看见变换智能体」的 <b>水平集</b> 技能编译：Scene JSON → 本地渲染 → 独立核验。<br>"
            "3D 视角可拖动旋转；拖动 C 观察一个水平值如何截出两条曲线、又如何合并成一条。"
        ),
    )


_附加CSS = r"""
#view3d{aspect-ratio:1000/620;cursor:grab}
#map2d{aspect-ratio:1000/560}
"""

_主体 = r"""<main class="app">
    <div class="left-col">
      <section class="card stage">
        <div class="stagebar">
          <div class="steps 步骤面板" id="stepChips"></div>
          <div class="stage-actions 动画控件">
            <button class="btn primary" id="playBtn" type="button">▶ 播放参数 t</button>
            <button class="btn" id="resetViewBtn" type="button">↺ 重置视角</button>
          </div>
        </div>
        <div class="canvas-wrap"><canvas id="view3d" width="1000" height="620" aria-label="曲面、截平面与投影的三维示意图"></canvas></div>
        <div class="caption" id="caption"></div>
        <div class="legend">
          <span><i class="swatch" style="background:var(--teal)"></i>曲面 / 交线</span>
          <span><i class="swatch" style="background:var(--amber)"></i>截平面 z=C</span>
          <span><i class="dot-sw" style="background:var(--teal)"></i>动点 r(t)</span>
          <span><i class="swatch" style="background:var(--muted)"></i>参考等高线</span>
        </div>
      </section>

      <section class="card mapcard">
        <div class="maphead">
          <h2>俯视图：x₁Ox₂ 平面上的水平集 S_C</h2>
          <span id="mapNote"></span>
        </div>
        <div class="canvas-wrap"><canvas id="map2d" width="1000" height="560" aria-label="等高线俯视图与参数化动点"></canvas></div>
        <div class="legend" style="margin-top:9px">
          <span><i class="swatch" style="background:var(--teal)"></i>水平集 / 动点 r(t)</span>
          <span><i class="swatch" style="background:var(--grad)"></i>∇f</span>
          <span><i class="swatch" style="background:var(--tan)"></i>切向 r′(t)</span>
          <span><i class="swatch" style="background:var(--muted)"></i>参考等高线</span>
        </div>
      </section>

      <section class="card steps-card 步骤面板">
        <h2>读这张图的四个步骤</h2>
        <ol class="steps-list" id="stepList"></ol>
      </section>
    </div>

    <aside class="panel">
      <section class="card 高级控件">
        <h2>控制</h2>
        <div class="control-row"><span>C</span><input id="cRange" type="range" min="0.08" max="0.90" step="0.001"><output id="cOut"></output></div>
        <div class="presets" id="presets"></div>
        <div class="control-row"><span>t</span><input id="tRange" type="range" min="0" max="1" step="0.001"><output id="tOut"></output></div>
        <div class="row" style="margin-bottom:10px">
          <button class="btn" id="playBtn2" type="button">▶ 播放</button>
          <button class="btn" id="stepBackBtn" type="button">◀ t−</button>
          <button class="btn" id="stepFwdBtn" type="button">t+ ▶</button>
        </div>
        <div class="seg" id="branchTabs"></div>
        <div class="toggles">
          <label><input type="checkbox" id="showProj" checked> 显示竖直投影线</label>
          <label><input type="checkbox" id="showRef" checked> 显示参考等高线</label>
          <label><input type="checkbox" id="showSaddle" checked> 显示鞍点与谷底</label>
          <label><input type="checkbox" id="solidSurface"> 曲面更不透明</label>
        </div>
        <button class="btn" id="resetAllBtn" type="button">↺ 重置全部</button>
      </section>

      <section class="card 读数面板">
        <h2>参数化动点读数</h2>
        <dl class="kv" id="readout"></dl>
      </section>

      __通用侧栏__

      <section class="card linkcard 说明面板">
        <h2>与 FONC 演示的关系</h2>
        <p>约束最优解常出现在边界上：若最优解处约束边界与某条等高线<b>相切</b>，
          则 ∇f 沿边界法向，这正是 FONC 的几何内容。可对照
          <a href="index.html">FONC 边界点演示 →</a> 中的 x₂。</p>
      </section>


    </aside>
  </main>

  <section class="notes 说明面板">
    <div class="notes-grid">
      <section class="card definition">
        <h2>定义：水平集 / 等高线</h2>
        <p>设 f : ℝⁿ → ℝ，C ∈ ℝ。称</p>
        <div class="formula">S_C = { x ∈ ℝⁿ : f(x) = C }</div>
        <p>为 f 的 <b>C-水平集</b>。当 n=2 时，S_C 在平面上表现为曲线，俗称<b>等高线</b>。</p>
      </section>

      <section class="card explain">
        <h2>两层几何解释</h2>
        <p>① 看曲面 z=f(x₁,x₂)；用水平平面 z=C 去截它，截出来的是一条（或几条）曲线。</p>
        <div class="formula">曲面 ∩ 平面 z=C  →  截线</div>
        <p>② 把截线沿竖直方向投影到 x₁Ox₂ 平面，得到的曲线就是水平集 S_C。</p>
        <div class="formula">截线 投影到 z=0  →  S_C（等高线）</div>
        <p>同一个 C 可能截出一条，也可能截出两条：当 C 低于鞍点高度（≈0.427）时，
          左右两个谷各有一条闭曲线；C 高于鞍点高度后，两支合并成一条。</p>
      </section>

      <section class="card param">
        <h2>参数化：f(r(t)) ≡ C</h2>
        <p>给水平集一个参数 t，写成</p>
        <div class="formula">r(t) = (x(t), y(t)),    f(r(t)) = C</div>
        <p>对 t 求导：</p>
        <div class="formula">d/dt f(r(t)) = ∇f(r(t)) · r′(t) = 0
⇒  r′(t) ⊥ ∇f(r(t))</div>
        <p>如果 f_y ≠ 0，还可以把局部一段写成函数图像 y=φ(x)，则</p>
        <div class="formula">φ′(x) = − f_x / f_y</div>
        <p>本页的双谷曲线按弧长数值参数化；切向取 ∇f 旋转 90°，所以 r′(t) 与 ∇f 严格垂直。</p>
        <div class="circle-box">
          <svg viewBox="0 0 200 170" aria-label="圆的水平集参数化示意">
            <circle cx="100" cy="92" r="58" fill="rgba(73,224,194,.06)" stroke="var(--teal)" stroke-width="1.6"/>
            <line x1="100" y1="92" x2="154.5" y2="72.2" stroke="var(--grad)" stroke-width="2"/>
            <line x1="154.5" y1="72.2" x2="125.6" y2="30.5" stroke="var(--tan)" stroke-width="2"/>
            <circle cx="154.5" cy="72.2" r="4.5" fill="var(--teal)"/>
            <circle cx="100" cy="92" r="2.5" fill="var(--muted)"/>
            <path d="M 154.5 72.2 L 146 78.2 L 151.8 85.6" fill="none" stroke="var(--muted)" stroke-width="1"/>
            <text x="126" y="88" fill="var(--grad)" font-size="11" font-family="serif">∇f</text>
            <text x="136" y="42" fill="var(--tan)" font-size="11" font-family="serif">r′(t)</text>
            <text x="158" y="88" fill="var(--teal)" font-size="11" font-family="serif">r(t)</text>
            <text x="16" y="24" fill="var(--muted)" font-size="10.5">x²+y²=C</text>
          </svg>
          <p><b>圆的例子：</b><br>f(x,y)=x²+y²，S_C: x²+y²=C。<br>
             r(t)=(√C cos t, √C sin t)；<br>
             r′(t)·∇f = 0，且 f(r(t))≡C。</p>
        </div>
      </section>

      <section class="card multi">
        <h2>一个 C，几条曲线？</h2>
        <p><span class="tag">C &lt; 0.427</span>两条互不相连的闭曲线，分别围着左右两个谷底。</p>
        <p><span class="tag">C ≈ 0.427</span>两支在鞍点 (0,0,0.427) 相接，呈 8 字形（临界情形）。</p>
        <p><span class="tag">C &gt; 0.427</span>两支合并成一条闭曲线，把两个谷都包在里面。</p>
        <p id="currentNote" style="margin-top:8px"></p>
      </section>
    </div>
  </section>

  """

_脚本 = r"""
(function(){
"use strict";
const scene = JSON.parse(document.getElementById("scene-data").textContent);
const fmt = (x,n=3) => (Math.abs(x) < 5e-16 ? 0 : x).toFixed(n);

const D = Math.max(Math.abs(scene.function.domain.xmax), Math.abs(scene.function.domain.ymax));
const A = scene.function.a;
const REFS = scene.reference_levels.slice();
const SADDLE = scene.function.saddle[2];
const LEVEL_MIN = 0.08, LEVEL_MAX = 0.90;

function f(x,y){
  const u1 = (x-1)*(x-1) + y*y;
  const u2 = (x+1)*(x+1) + y*y;
  return 1 - Math.exp(-u1/A) - Math.exp(-u2/A);
}
function grad(x,y){
  const u1 = (x-1)*(x-1) + y*y;
  const u2 = (x+1)*(x+1) + y*y;
  const e1 = Math.exp(-u1/A);
  const e2 = Math.exp(-u2/A);
  return [2*(x-1)/A*e1 + 2*(x+1)/A*e2, 2*y/A*(e1+e2)];
}

/* ---------- contours ---------- */
function solveR(C, theta, well){
  const ct = Math.cos(theta), st = Math.sin(theta);
  const val = (r) => {
    const x = well === null ? r*ct : well + r*ct;
    return f(x, r*st) - C;
  };
  let rp = 0, vp = val(0);
  const M = 520, rmax = 4.2;
  for (let i=1;i<=M;i++){
    const r = rmax*i/M;
    const v = val(r);
    if (vp <= 0 && v >= 0){
      let lo = rp, hi = r;
      for (let k=0;k<46;k++){
        const mid = 0.5*(lo+hi);
        if (val(mid) <= 0) lo = mid; else hi = mid;
      }
      return 0.5*(lo+hi);
    }
    rp = r; vp = v;
  }
  return NaN;
}

function makeComp(points, well){
  const cum = [0];
  for (let i=1;i<points.length;i++){
    cum.push(cum[i-1] + Math.hypot(points[i][0]-points[i-1][0], points[i][1]-points[i-1][1]));
  }
  const x0 = points[points.length-1], x1 = points[0];
  const total = cum[cum.length-1] + Math.hypot(x1[0]-x0[0], x1[1]-x0[1]);
  let area = 0;
  for (let i=0;i<points.length;i++){
    const a = points[i], b = points[(i+1)%points.length];
    area += a[0]*b[1] - b[0]*a[1];
  }
  let avgX = 0;
  for (const p of points) avgX += p[0];
  return {points, well, cum, total, area: Math.abs(area)/2, avgX: avgX/points.length};
}

function contourAt(C, N){
  const comps = [];
  if (C <= SADDLE + 1e-8){
    for (const s of [-1,1]){
      const pts = [];
      for (let k=0;k<N;k++){
        const th = 2*Math.PI*k/N;
        const r = solveR(C, th, s);
        if (!Number.isFinite(r)) continue;
        pts.push([s + r*Math.cos(th), r*Math.sin(th)]);
      }
      if (pts.length > 10) comps.push(makeComp(pts, s));
    }
    comps.sort((a,b)=>a.avgX-b.avgX);
  } else {
    const pts = [];
    for (let k=0;k<N;k++){
      const th = 2*Math.PI*k/N;
      const r = solveR(C, th, null);
      if (!Number.isFinite(r)) continue;
      pts.push([r*Math.cos(th), r*Math.sin(th)]);
    }
    if (pts.length > 10) comps.push(makeComp(pts, null));
  }
  return comps;
}

function arcPoint(comp, t){
  t = ((t % 1) + 1) % 1;
  const target = t * comp.total;
  let lo = 0, hi = comp.cum.length - 1;
  while (lo + 1 < hi){
    const mid = (lo + hi) >> 1;
    if (comp.cum[mid] <= target) lo = mid; else hi = mid;
  }
  const i = lo, j = (i+1) % comp.points.length;
  const seg = (j === 0 ? comp.total - comp.cum[i] : comp.cum[j] - comp.cum[i]);
  const frac = seg <= 1e-15 ? 0 : (target - comp.cum[i]) / seg;
  const a = comp.points[i], b = comp.points[j];
  return [a[0] + (b[0]-a[0])*frac, a[1] + (b[1]-a[1])*frac];
}
function refineOnLevel(p, C){
  let x=p[0], y=p[1];
  for (let k=0;k<4;k++){
    const g=grad(x,y);
    const fv=f(x,y)-C;
    const d=g[0]*g[0]+g[1]*g[1];
    if (d < 1e-18) break;
    x -= fv*g[0]/d;
    y -= fv*g[1]/d;
  }
  return [x,y];
}
function paramPoint(comp, t){
  return refineOnLevel(arcPoint(comp,t), S.C);
}

function chordTangent(comp, t, d){
  d = d || 1e-4;
  const a = arcPoint(comp, t-d), b = arcPoint(comp, t+d);
  return V.unit([b[0]-a[0], b[1]-a[1]]);
}
function tangentAt(comp, t, p){
  const g = grad(p[0], p[1]);
  let tv = V.unit([g[1], -g[0]]);
  const ch = chordTangent(comp, t);
  if (V.dot(tv, ch) < 0) tv = [-tv[0], -tv[1]];
  return tv;
}

/* ---------- state ---------- */
const S = {
  C: scene.level,
  t: 0,
  playing: false,
  selected: 0,
  step: 0,
  yaw: -0.25,
  pitch: 0.55,
  zF: 1.8,
  solid: false,
  showProj: true,
  showRef: true,
  showSaddle: true,
  theme: new URLSearchParams(location.search).get("theme") || scene.theme || "dark",
  comps: [],
  refComps: [],
  raf: 0,
  last: 0
};

const PAL = {
  dark: {
    low:[12,45,80], mid:[52,150,170], high:[206,225,236],
    baseFill:"rgba(89,227,255,.035)", baseLine:"rgba(148,163,184,.22)",
    grid:"rgba(148,163,184,.10)", wire:"rgba(235,245,255,.07)",
    ref:"rgba(180,200,220,.30)", active:"#59e3ff", activeSoft:"rgba(89,227,255,.18)",
    plane:"rgba(255,255,255,.05)", planeLine:"rgba(255,255,255,.52)", planeGrid:"rgba(255,255,255,.12)",
    grad:"#ff6b6b", tan:"#8fc7ff", ink:"#e9f0f8", muted:"#93a4b8", dim:"#6b7c91",
    halo:"#080c12", well:"#8fc7ff", saddle:"#c400ff"
  },
  light: {
    low:[236,242,247], mid:[96,186,211], high:[92,116,158],
    baseFill:"rgba(60,84,136,.03)", baseLine:"rgba(23,34,46,.20)",
    grid:"rgba(23,34,46,.10)", wire:"rgba(23,34,46,.06)",
    ref:"rgba(35,55,75,.28)", active:"#00a087", activeSoft:"rgba(0,160,135,.12)",
    plane:"rgba(255,255,255,.72)", planeLine:"rgba(40,70,100,.38)", planeGrid:"rgba(40,70,100,.12)",
    grad:"#b2182b", tan:"#3c5488", ink:"#17222e", muted:"#556675", dim:"#8493a3",
    halo:"#f7f8fa", well:"#3c5488", saddle:"#111c28"
  }
};
function pal(){ return PAL[S.theme] || PAL.dark; }

/* ---------- canvases ---------- */
const c3 = $("view3d");
const ctx3 = c3.getContext("2d");
const c2 = $("map2d");
const ctx2 = c2.getContext("2d");
let W3=900, H3=560, W2=900, H2=500, dpr=1;
let off3=null, offCtx=null;

function setupCanvas(canvas, ctx, aspect){
  const r = 公共画布(canvas, ctx, aspect);
  dpr = r[2];
  return [r[0], r[1]];
}
function setupAll(){
  [W3,H3] = setupCanvas(c3, ctx3, 620/1000);
  [W2,H2] = setupCanvas(c2, ctx2, 560/1000);
  off3 = document.createElement("canvas");
  off3.width = c3.width; off3.height = c3.height;
  offCtx = off3.getContext("2d");
  offCtx.setTransform(dpr,0,0,dpr,0,0);
  buildSurfaceGrid();
  request3D();
  drawMap();
}

/* ---------- surface grid ---------- */
const GRID = 54;
let XS=[], YS=[], ZS=[], ZMAX=1;
function buildSurfaceGrid(){
  XS = []; YS = [];
  for (let i=0;i<=GRID;i++) XS.push(-D + 2*D*i/GRID);
  for (let j=0;j<=GRID;j++) YS.push(-D + 2*D*j/GRID);
  const g = 曲面网格(XS, YS, f);
  ZS = g.ZS; ZMAX = g.最大值;
}

/* ---------- 3D camera ---------- */
let cam = null;
function makeCam(W,H){
  return 三维相机(W, H, S, [[-D,D],[-D,D],[0,ZMAX]], {边距:[100,90]});
}
function proj(x,y,z,c){ return 三维投影(x,y,z,c); }
function depthOf(x,y,z,c){ return 三维深度(x,y,z,c); }

/* ---------- drawing helpers ---------- */
function surfaceColor(z){
  const p=pal();
  const t=clamp(z/(ZMAX||1),0,1);
  const c = t<.5 ? mix(p.low,p.mid,t*2) : mix(p.mid,p.high,(t-.5)*2);
  return "rgba("+c[0]+","+c[1]+","+c[2]+","+(S.solid?.90:.60)+")";
}
function stepAlpha(){
  const s=S.step;
  if (s===0) return {plane:1,curve:1,proj:1,base:1,ref:1};
  if (s===1) return {plane:.06,curve:.14,proj:0,base:.10,ref:.45};
  if (s===2) return {plane:1,curve:1,proj:.10,base:.22,ref:.7};
  return {plane:.78,curve:1,proj:1,base:1,ref:1};
}

/* ---------- 3D static render ---------- */
function render3DStatic(){
  if (!offCtx) return;
  const W=W3,H=H3;
  const ctx=offCtx;
  ctx.setTransform(dpr,0,0,dpr,0,0);
  ctx.clearRect(0,0,W,H);
  cam = makeCam(W,H);
  const c = cam;
  const p = pal();
  const alpha = stepAlpha();
  const toS = (x,y,z)=>proj(x,y,z,c);

  /* base plane */
  ctx.save();
  ctx.beginPath();
  const baseCorners=[[-D,-D,0],[D,-D,0],[D,D,0],[-D,D,0]];
  baseCorners.forEach((q,i)=>{const P=toS(...q); i?ctx.lineTo(P[0],P[1]):ctx.moveTo(P[0],P[1]);});
  ctx.closePath();
  ctx.fillStyle=p.baseFill; ctx.fill();
  ctx.strokeStyle=p.baseLine; ctx.lineWidth=1; ctx.stroke();
  ctx.strokeStyle=p.grid; ctx.lineWidth=.8;
  for (let k=-D; k<=D+1e-9; k+=0.65){
    let A=toS(k,-D,0), B=toS(k,D,0);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    A=toS(-D,k,0); B=toS(D,k,0);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
  }
  /* reference contours on base */
  if (S.showRef && alpha.ref>0.05){
    ctx.strokeStyle=p.ref; ctx.lineWidth=1; ctx.setLineDash([4,6]); ctx.globalAlpha=.65*alpha.ref;
    for (const item of S.refComps){
      for (const comp of item.comps){
        path2D(ctx, comp.points, (x,y)=>toS(x,y,0), true);
        ctx.stroke();
      }
    }
    ctx.setLineDash([]); ctx.globalAlpha=1;
  }
  ctx.restore();

  /* cutting plane (under the translucent surface) */
  if (alpha.plane>0.01){
    ctx.save();
    ctx.globalAlpha=alpha.plane;
    ctx.beginPath();
    baseCorners.forEach((q,i)=>{const P=toS(q[0],q[1],S.C); i?ctx.lineTo(P[0],P[1]):ctx.moveTo(P[0],P[1]);});
    ctx.closePath();
    ctx.fillStyle=p.plane; ctx.fill();
    ctx.strokeStyle=p.planeLine; ctx.lineWidth=1.2; ctx.stroke();
    ctx.strokeStyle=p.planeGrid; ctx.lineWidth=.7;
    for (let k=-D; k<=D+1e-9; k+=0.65){
      let A=toS(k,-D,S.C), B=toS(k,D,S.C);
      ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
      A=toS(-D,k,S.C); B=toS(D,k,S.C);
      ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    }
    ctx.restore();
  }

  /* surface quads */
  const quads=曲面四边形(XS,YS,ZS,c,z=>surfaceColor(z));
  ctx.save();
  绘制四边形(ctx,quads);
  /* wire lines */
  ctx.strokeStyle=p.wire; ctx.lineWidth=.6;
  for (let j=0;j<=GRID;j+=4){
    ctx.beginPath();
    for (let i=0;i<=GRID;i++){
      const Q=toS(XS[i],YS[j],ZS[j][i]);
      i?ctx.lineTo(Q[0],Q[1]):ctx.moveTo(Q[0],Q[1]);
    }
    ctx.stroke();
  }
  for (let i=0;i<=GRID;i+=4){
    ctx.beginPath();
    for (let j=0;j<=GRID;j++){
      const Q=toS(XS[i],YS[j],ZS[j][i]);
      j?ctx.lineTo(Q[0],Q[1]):ctx.moveTo(Q[0],Q[1]);
    }
    ctx.stroke();
  }
  ctx.restore();

  /* reference contours on the surface */
  if (S.showRef && alpha.ref>0.05){
    ctx.save();
    ctx.strokeStyle=p.ref; ctx.lineWidth=1.35; ctx.setLineDash([5,6]); ctx.globalAlpha=.85*alpha.ref;
    for (const item of S.refComps){
      for (const comp of item.comps){
        path2D(ctx, comp.points, (x,y)=>toS(x,y,item.C), true);
        ctx.stroke();
      }
    }
    ctx.setLineDash([]); ctx.globalAlpha=1;
    ctx.restore();
  }

  /* active intersection curve on the plane */
  if (alpha.curve>0.02){
    ctx.save();
    ctx.globalAlpha=alpha.curve;
    for (const comp of S.comps){
      ctx.beginPath();
      for (let i=0;i<comp.points.length;i++){
        const q=comp.points[i], P=toS(q[0],q[1],S.C);
        i?ctx.lineTo(P[0],P[1]):ctx.moveTo(P[0],P[1]);
      }
      ctx.closePath();
      if (S.theme==="light"){ ctx.strokeStyle=p.halo; ctx.lineWidth=6.4; ctx.stroke(); }
      ctx.shadowColor=p.active; ctx.shadowBlur=16;
      ctx.strokeStyle=p.active; ctx.lineWidth=3.2; ctx.stroke();
      ctx.shadowBlur=0;
      ctx.strokeStyle="rgba(255,255,255,.85)"; ctx.lineWidth=1.0; ctx.stroke();
    }
    ctx.restore();
  }

  /* projection lines */
  if (S.showProj && alpha.proj>0.02){
    ctx.save();
    ctx.setLineDash([3,5]); ctx.lineWidth=1; ctx.strokeStyle=p.active; ctx.globalAlpha=.45*alpha.proj;
    for (const comp of S.comps){
      for (let k=0;k<10;k++){
        const q=paramPoint(comp,(k+.5)/10);
        const A=toS(q[0],q[1],S.C), B=toS(q[0],q[1],0);
        ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
        ctx.beginPath(); ctx.arc(B[0],B[1],2.2,0,Math.PI*2); ctx.fillStyle=p.active; ctx.fill();
      }
    }
    ctx.restore();
  }

  /* projected active contour on base */
  if (alpha.base>0.02){
    ctx.save();
    ctx.globalAlpha=.9*alpha.base;
    for (const comp of S.comps){
      path2D(ctx, comp.points, (x,y)=>toS(x,y,0), true);
      ctx.strokeStyle=p.active; ctx.lineWidth=2.2; ctx.stroke();
    }
    ctx.restore();
  }

  /* wells and saddle */
  if (S.showSaddle && S.step!==1){
    ctx.save();
    for (const w of scene.function.wells){
      const P=toS(w[0],w[1],w[2]);
      ctx.beginPath(); ctx.arc(P[0],P[1],4.5,0,Math.PI*2);
      ctx.fillStyle=p.well; ctx.fill();
      ctx.strokeStyle=p.halo; ctx.lineWidth=1.5; ctx.stroke();
    }
    const Q=toS(scene.function.saddle[0],scene.function.saddle[1],scene.function.saddle[2]);
    ctx.beginPath();
    ctx.moveTo(Q[0],Q[1]-6); ctx.lineTo(Q[0]+6,Q[1]); ctx.lineTo(Q[0],Q[1]+6); ctx.lineTo(Q[0]-6,Q[1]);
    ctx.closePath(); ctx.fillStyle=p.saddle; ctx.fill();
    ctx.strokeStyle=p.halo; ctx.lineWidth=1.4; ctx.stroke();
    ctx.restore();
  }

  /* labels */
  let planeCorner=null, py=-1e9;
  for (const q of [[-D,-D],[D,-D],[D,D],[-D,D]]){
    const P=toS(q[0],q[1],S.C);
    if (P[1]>py){py=P[1]; planeCorner=P;}
  }
  if (planeCorner) txt(ctx, "z = C", planeCorner[0]+12, planeCorner[1]+14, p.planeLine, 13, "left", 700);
  let best=null, bx=-1e9;
  for (const comp of(S.comps||[])) for (const q of comp.points){
    const P=toS(q[0],q[1],S.C); if (P[0]>bx){bx=P[0]; best=[q,P];}
  }
  if (best) txt(ctx, "截线 f=C", best[1][0]+10, best[1][1]-14, p.active, 12.5, "left", 700);
  let bb=null; bx=1e9;
  for (const comp of(S.comps||[])) for (const q of comp.points){
    const P=toS(q[0],q[1],0); if (P[0]<bx){bx=P[0]; bb=[q,P];}
  }
  if (bb) txt(ctx, "投影 = S_C", bb[1][0]-10, bb[1][1]+16, p.active, 12, "right", 600);
  if (S.showSaddle && S.step!==1){
    const Wr=toS(1,0,0), Sd=toS(0,0,scene.function.saddle[2]);
    txt(ctx, "谷底 f≈0", Wr[0]+12, Wr[1]+18, p.well, 11.5, "left", 600);
    txt(ctx, "鞍点 f≈0.43", Sd[0]+10, Sd[1]-12, p.saddle, 11.5, "left", 600);
  }
  if (S.step===0 || S.step===1){
    txt(ctx, "曲面 z = f(x₁,x₂)", 20, 26, p.muted, 12.5, "left", 600);
  }

  /* orientation triad */
  绘制坐标架(ctx,W-50,H-42,c,p);
}


/* ---------- present 3D (cache + moving markers) ---------- */
function present3D(){
  if (!off3) return;
  const ctx=ctx3;
  ctx.setTransform(1,0,0,1,0,0);
  ctx.clearRect(0,0,c3.width,c3.height);
  ctx.drawImage(off3,0,0);
  ctx.setTransform(dpr,0,0,dpr,0,0);
  if (!cam) return;
  const p=pal();
  for (let i=0;i<S.comps.length;i++){
    const comp=S.comps[i];
    const q=paramPoint(comp,S.t);
    const P=proj(q[0],q[1],S.C,cam);
    const B=proj(q[0],q[1],0,cam);
    ctx.save();
    ctx.setLineDash([2,4]); ctx.strokeStyle=p.active; ctx.globalAlpha=.45;
    ctx.beginPath(); ctx.moveTo(P[0],P[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    ctx.setLineDash([]);
    ctx.beginPath(); ctx.arc(P[0],P[1], i===S.selected?6.5:4.5, 0, Math.PI*2);
    ctx.fillStyle=p.active; ctx.fill();
    ctx.strokeStyle=p.halo; ctx.lineWidth=2; ctx.stroke();
    ctx.restore();
    if (i===S.selected) txt(ctx, "r(t)", P[0]+10, P[1]-10, p.active, 12, "left", 700);
  }
}

/* ---------- 2D map ---------- */
function drawMap(){
  if (!ctx2) return;
  const W=W2,H=H2;
  ctx2.setTransform(dpr,0,0,dpr,0,0);
  ctx2.clearRect(0,0,W,H);
  const p=pal();
  const m=58;
  const range=2.85;
  const scale=Math.min((W-2*m)/(2*range),(H-2*m)/(2*range));
  const cx=W/2, cyS=H/2;
  const toS=(x,y)=>[cx+x*scale, cyS-y*scale];

  绘制二维网格(ctx2, {
    W,H,xMin:-2.75,xMax:2.75,yMin:-2.75,yMax:2.75,
    toS, p,
    xLabel:"x₁", xLabelPos:[W-m+4,H/2+18],
    yLabel:"x₂", yLabelPos:[W/2-16,m-26],
  });

  /* reference contours */
  if (S.showRef){
    ctx2.save();
    ctx2.strokeStyle=p.ref; ctx2.lineWidth=1; ctx2.setLineDash([4,6]);
    for (const item of S.refComps){
      for (const comp of item.comps){
        path2D(ctx2, comp.points, toS, true);
        ctx2.stroke();
      }
    }
    ctx2.setLineDash([]);
    ctx2.restore();
  }

  /* active sublevel fill and contours */
  for (let i=0;i<S.comps.length;i++){
    const comp=S.comps[i];
    const selected=i===S.selected;
    ctx2.save();
    path2D(ctx2, comp.points, toS, true);
    ctx2.fillStyle=selected?"rgba(73,224,194,.07)":"rgba(73,224,194,.035)";
    ctx2.fill();
    ctx2.strokeStyle=selected?p.active:"rgba(73,224,194,.45)";
    ctx2.lineWidth=selected?2.8:1.5;
    if (selected){ ctx2.shadowColor=p.active; ctx2.shadowBlur=12; }
    ctx2.stroke();
    ctx2.shadowBlur=0;
    ctx2.restore();
  }

  /* wells and saddle */
  if (S.showSaddle){
    ctx2.save();
    for (const w of scene.function.wells){
      const P=toS(w[0],w[1]);
      ctx2.beginPath(); ctx2.arc(P[0],P[1],4,0,Math.PI*2);
      ctx2.fillStyle=p.well; ctx2.fill(); ctx2.strokeStyle=p.halo; ctx2.lineWidth=1.5; ctx2.stroke();
    }
    const Q=toS(0,0);
    ctx2.beginPath(); ctx2.moveTo(Q[0],Q[1]-6); ctx2.lineTo(Q[0]+6,Q[1]); ctx2.lineTo(Q[0],Q[1]+6); ctx2.lineTo(Q[0]-6,Q[1]);
    ctx2.closePath(); ctx2.fillStyle=p.saddle; ctx2.fill(); ctx2.strokeStyle=p.halo; ctx2.lineWidth=1.4; ctx2.stroke();
    ctx2.restore();
  }

  /* branch labels */
  for (let i=0;i<S.comps.length;i++){
    const comp=S.comps[i];
    let best=comp.points[0], by=-1e9;
    for (const q of comp.points){ if (q[1]>by){by=q[1];best=q;} }
    const P=toS(best[0],best[1]);
    txt(ctx2, S.comps.length>1 ? (i===0?"①":"②") : "S_C", P[0], P[1]-12, p.active, 13, "center", 700);
  }

  /* markers and arrows on selected branch (and small dots on others) */
  for (let i=0;i<S.comps.length;i++){
    const comp=S.comps[i];
    const q=paramPoint(comp,S.t);
    const P=toS(q[0],q[1]);
    const selected=i===S.selected;
    ctx2.save();
    ctx2.beginPath(); ctx2.arc(P[0],P[1],selected?6:4,0,Math.PI*2);
    ctx2.fillStyle=p.active; ctx2.fill(); ctx2.strokeStyle=p.halo; ctx2.lineWidth=2; ctx2.stroke();
    ctx2.restore();
    if (!selected) continue;

    const g=grad(q[0],q[1]);
    const tv=tangentAt(comp,S.t,q);
    const gs=V.unit(g), ts=V.unit(tv);
    const scaleA=52;
    const G=[P[0]+gs[0]*scaleA, P[1]-gs[1]*scaleA];
    const T=[P[0]+ts[0]*scaleA, P[1]-ts[1]*scaleA];
    ctx2.save();
    ctx2.lineWidth=2.2; ctx2.lineCap='round';
    ctx2.strokeStyle=p.grad;
    ctx2.beginPath(); ctx2.moveTo(P[0],P[1]); ctx2.lineTo(G[0],G[1]); ctx2.stroke();
    ctx2.fillStyle=p.grad;
    ctx2.beginPath(); ctx2.arc(G[0],G[1],3.2,0,Math.PI*2); ctx2.fill();
    ctx2.strokeStyle=p.tan;
    ctx2.beginPath(); ctx2.moveTo(P[0],P[1]); ctx2.lineTo(T[0],T[1]); ctx2.stroke();
    ctx2.fillStyle=p.tan;
    ctx2.beginPath(); ctx2.arc(T[0],T[1],3.2,0,Math.PI*2); ctx2.fill();
    ctx2.restore();
    txt(ctx2,"∇f",G[0]+6,G[1]-8,p.grad,11.5,"left",600);
    txt(ctx2,"r′(t)",T[0]+6,T[1]-8,p.tan,11.5,"left",600);
    txt(ctx2,"r(t)",P[0]+8,P[1]+15,p.active,11.5,"left",600);
    /* right angle mark */
    const a=V.unit([gs[0],-gs[1]]), b=V.unit([ts[0],-ts[1]]);
    const s=14;
    const A1=[P[0]+a[0]*s,P[1]+a[1]*s];
    const A2=[P[0]+(a[0]+b[0])*s,P[1]+(a[1]+b[1])*s];
    const A3=[P[0]+b[0]*s,P[1]+b[1]*s];
    ctx2.save();
    ctx2.strokeStyle=p.muted; ctx2.lineWidth=1; ctx2.globalAlpha=.8;
    ctx2.beginPath(); ctx2.moveTo(A1[0],A1[1]); ctx2.lineTo(A2[0],A2[1]); ctx2.lineTo(A3[0],A3[1]); ctx2.stroke();
    ctx2.restore();
  }

  /* map title */
  txt(ctx2,"俯视：沿 z 轴向下看",16,22,p.muted,11.5,"left",600);
}

/* ---------- readout ---------- */
function compLabel(i){
  if (S.comps.length<=1) return "单支";
  return i===0 ? "① 左支" : "② 右支";
}
function updateReadout(){
  if (!S.comps.length) return;
  const i=Math.min(S.selected,S.comps.length-1);
  const comp=S.comps[i];
  const q=paramPoint(comp,S.t);
  const g=grad(q[0],q[1]);
  const tv=tangentAt(comp,S.t,q);
  const dot=V.dot(g,tv);
  const angle=Math.acos(clamp(dot/((V.len(g)||1)*(V.len(tv)||1)),-1,1))*R2D;
  const err=f(q[0],q[1])-S.C;
  const gl=V.len(g);
  $("readout").innerHTML =
    "<dt>C</dt><dd>"+S.C.toFixed(3)+"</dd>"+
    "<dt>分支数</dt><dd class=\""+(S.comps.length>1?"pos":"")+"\">"+S.comps.length+"</dd>"+
    "<dt>当前分支</dt><dd>"+compLabel(i)+"</dd>"+
    "<dt>t</dt><dd>"+S.t.toFixed(3)+"</dd>"+
    "<dt>r(t)</dt><dd>("+fmt(q[0])+", "+fmt(q[1])+")</dd>"+
    "<dt>f(r(t))</dt><dd>"+fmt(f(q[0],q[1]),4)+"</dd>"+
    "<dt>f(r(t)) − C</dt><dd class=\"pos\">"+err.toExponential(1)+"</dd>"+
    "<dt>∇f</dt><dd>("+fmt(g[0])+", "+fmt(g[1])+")</dd>"+
    "<dt>|∇f|</dt><dd>"+fmt(gl)+"</dd>"+
    "<dt>r′(t)</dt><dd>("+fmt(tv[0])+", "+fmt(tv[1])+")</dd>"+
    "<dt>⟨∇f, r′⟩</dt><dd class=\"pos\">"+dot.toExponential(1)+"</dd>"+
    "<dt>夹角</dt><dd class=\"pos\">"+angle.toFixed(2)+"°</dd>"+
    "<dt>弧长</dt><dd>"+fmt(comp.total,3)+"</dd>"+
    "<dt>面积</dt><dd>"+fmt(comp.area,3)+"</dd>";
}

/* ---------- UI ---------- */
function updateCaption(){
  if (S.step===0){
    $("caption").innerHTML="<b>全图。</b>拖动 3D 视角旋转；拖动 C 观察截线；拖动 t 让参数化动点沿水平集移动。";
  } else {
    const st=scene.steps[S.step-1];
    $("caption").innerHTML="<b>"+st.title+"。</b>"+st.body;
  }
  document.querySelectorAll("#stepChips .step-chip").forEach(b=>b.classList.toggle("active",Number(b.dataset.step)===S.step));
  document.querySelectorAll("#stepList li").forEach((li,i)=>li.classList.toggle("active",(i+1)===S.step));
}
function updateMapNote(){
  const n=S.comps.length;
  let text;
  if (Math.abs(S.C-SADDLE)<=0.002) text=n>1 ? "C≈0.427：临界附近，两支几乎相接" : "C≈0.427：临界附近，两支刚合并";
  else if (S.C<SADDLE) text="C < 0.427：一个水平值，两条曲线";
  else text="C > 0.427：两支合并为一条";
  $("mapNote").textContent=text+" · 当前 "+n+" 支";
  const current = Math.abs(S.C-SADDLE)<=0.002
    ? (n>1
      ? "当前 C≈0.427：临界附近，两支在鞍点附近几乎相接；再升高一点就会合并。"
      : "当前 C≈0.427：临界附近，两支刚刚合并成一条；再降低一点就会分开。")
    : (S.C<SADDLE
      ? "当前 C="+S.C.toFixed(2)+" < 0.427：左右两条闭曲线。调整 C 可看它们如何张开、靠近。"
      : "当前 C="+S.C.toFixed(2)+" > 0.427：两条合成一条，把两个谷都包住。");
  $("currentNote").textContent=current;
}
function buildBranchTabs(){
  const box=$("branchTabs");
  box.innerHTML="";
  for (let i=0;i<S.comps.length;i++){
    const b=document.createElement("button");
    b.textContent=S.comps.length>1 ? (i===0?"① 左支":"② 右支") : "单支";
    b.disabled=S.comps.length<=1;
    if (i===S.selected) b.classList.add("active");
    b.addEventListener("click",()=>{S.selected=i;syncUI();drawMap();updateReadout();});
    box.appendChild(b);
  }
}
function syncUI(){
  $("cRange").value=S.C.toFixed(3);
  $("cOut").textContent=S.C.toFixed(3);
  $("tRange").value=S.t.toFixed(3);
  $("tOut").textContent=S.t.toFixed(2);
  $("playBtn").textContent=S.playing?"❚❚ 暂停 t":"▶ 播放参数 t";
  $("playBtn2").textContent=S.playing?"❚❚ 暂停":"▶ 播放";
  $("mapNote").textContent="";
  updateMapNote();
  document.querySelectorAll("#presets .preset").forEach(b=>{
    b.classList.toggle("active",Math.abs(Number(b.dataset.c)-S.C)<0.005);
  });
  document.querySelectorAll("#branchTabs button").forEach((b,i)=>{
    b.classList.toggle("active",i===S.selected);
  });
}

function ensureContours(){
  S.comps=contourAt(S.C,520);
  if (S.selected>=S.comps.length) S.selected=0;
  buildBranchTabs();
  updateMapNote();
}
function buildRefs(){
  S.refComps=REFS.map(c=>({C:c,comps:contourAt(c,240)}));
}

/* ---------- animation ---------- */
const 播放器 = 创建播放器(S, dt=>{ S.t=(S.t+dt*0.09)%1; },
  ()=>{ syncUI(); drawMap(); present3D(); updateReadout(); });
function tick(ts){ 播放器.tick(ts); }
function play(){ 播放器.play(); }
function pause(){ 播放器.pause(); }
function togglePlay(){ 播放器.toggle(); }

/* ---------- 3D scheduling ---------- */
let raf3=0, need3=false;
function request3D(){
  need3=true;
  if (raf3) return;
  raf3=requestAnimationFrame(()=>{
    raf3=0;
    if (!need3) return;
    need3=false;
    render3DStatic();
    present3D();
  });
}

/* ---------- interactions ---------- */
function setC(v){
  S.C=clamp(v,LEVEL_MIN,LEVEL_MAX);
  ensureContours();
  syncUI();
  request3D();
  drawMap();
  updateReadout();
}
function bind(){
  绑定拖拽旋转(c3, S, ()=>request3D(), {最小仰角:0.14, 最大仰角:1.22, 灵敏度X:0.008, 灵敏度Y:0.006});

  $("cRange").addEventListener("input",e=>setC(Number(e.target.value)));
  $("presets").addEventListener("click",e=>{
    const b=e.target.closest(".preset");
    if (b) setC(Number(b.dataset.c));
  });
  $("tRange").addEventListener("input",e=>{
    pause();
    S.t=Number(e.target.value);
    syncUI(); drawMap(); present3D(); updateReadout();
  });
  $("playBtn").addEventListener("click",togglePlay);
  $("playBtn2").addEventListener("click",togglePlay);
  $("stepBackBtn").addEventListener("click",()=>{pause();S.t=(S.t-0.02+1)%1;syncUI();drawMap();present3D();updateReadout();});
  $("stepFwdBtn").addEventListener("click",()=>{pause();S.t=(S.t+0.02)%1;syncUI();drawMap();present3D();updateReadout();});

  document.querySelectorAll("#stepChips .step-chip").forEach(b=>{
    b.addEventListener("click",()=>{
      S.step=Number(b.dataset.step);
      updateCaption();
      request3D();
      drawMap();
    });
  });

  $("showProj").addEventListener("change",e=>{S.showProj=e.target.checked;request3D();});
  $("showRef").addEventListener("change",e=>{S.showRef=e.target.checked;request3D();drawMap();});
  $("showSaddle").addEventListener("change",e=>{S.showSaddle=e.target.checked;request3D();drawMap();});
  $("solidSurface").addEventListener("change",e=>{S.solid=e.target.checked;request3D();});

  $("resetViewBtn").addEventListener("click",()=>{
    S.yaw=-0.25;S.pitch=0.55;request3D();
  });
  $("resetAllBtn").addEventListener("click",()=>{
    pause();
    S.C=scene.level; S.t=0; S.selected=0; S.step=0;
    S.yaw=-0.25; S.pitch=0.55;
    S.showProj=true;S.showRef=true;S.showSaddle=true;S.solid=false;
    $("showProj").checked=true;$("showRef").checked=true;$("showSaddle").checked=true;$("solidSurface").checked=false;
    ensureContours();updateCaption();syncUI();request3D();drawMap();updateReadout();
  });



  绑定窗口缩放(()=>setupAll());
  绑定主题($("themeBtn"), S, ()=>{request3D();drawMap();});
  绑定下载($("downloadBtn"), scene, "水平集场景.json");
}


function buildStaticUI(){
  const chips=['<button class="step-chip active" data-step="0"><b>全</b>全图</button>'];
  scene.steps.forEach((s,i)=>{
    chips.push('<button class="step-chip" data-step="'+(i+1)+'"><b>'+(i+1)+'</b>'+s.title+'</button>');
  });
  $("stepChips").innerHTML=chips.join("");
  $("stepList").innerHTML=scene.steps.map(s=>'<li><b>'+s.title+'</b>'+s.body+'</li>').join("");
  const presets=[
    {c:0.20,label:"C=0.20 · 两条"},
    {c:0.40,label:"C=0.40 · 两支靠近"},
    {c:0.43,label:"C=0.43 · 刚合并"},
    {c:0.65,label:"C=0.65 · 一条"}
  ];
  $("presets").innerHTML=presets.map(x=>'<button class="preset" data-c="'+x.c+'" type="button">'+x.label+'</button>').join("");
  填充通用面板(scene, "steps");
  $("cRange").min=LEVEL_MIN; $("cRange").max=LEVEL_MAX;
}

/* ---------- start ---------- */
应用主题(S,$("themeBtn"));
buildStaticUI();
buildRefs();
ensureContours();
setupAll();
bind();
updateCaption();
syncUI();
updateReadout();
request3D();
drawMap();
})();
"""
