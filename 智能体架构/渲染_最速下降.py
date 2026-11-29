"""最速下降场景的本地渲染器（公共层重构版）。

输出单文件、零依赖的交互页：
- 左侧大图：二次函数的等高线（同心椭圆）、最速下降折线、梯度、切线、直角；
- 右侧：条件数/起点/步数控制、当前段读数、迭代表、独立核验；
- 下方：精确线搜索、正交性证明、法向—切向几何、锯齿与条件数。

页面外壳、CSS 令牌、画布、主题、拖拽、下载与通用面板来自 渲染_公共。
渲染器只读已核验的 Scene JSON，不参与数学判断。
"""
from __future__ import annotations

from typing import Any

from 渲染_公共 import 页面骨架, 通用侧栏HTML


def render_descent_html(scene: dict[str, Any], 档位: str = "精致") -> str:
    return 页面骨架(
        标题=scene.get("title", "最速下降法"),
        眉标="最优化方法 · 第 6 章 · 最速下降法",
        主标题HTML="最速下降法：<em>等高线上的锯齿路径</em>",
        副标题=scene.get("subtitle", ""),
        顶部动作=(
            '<a class="theme-btn" href="水平集.html">水平集 →</a>'
            '<a class="theme-btn" href="index.html">FONC →</a>'
            '<a class="theme-btn" href="牛顿法.html">牛顿法 →</a>'
            '<button class="theme-btn 主题按钮" id="themeBtn" type="button">☀ 亮色</button>'
        ),
        主体HTML=_主体.replace("__通用侧栏__", 通用侧栏HTML(
            说明="独立核验",
            补充HTML='<p style="margin:9px 0 0;color:var(--dim);font-size:11.5px">以上为初始场景的核验；改 κ / 起点 / 步数后，页面用同一套规则实时重算。</p>',
        )),
        附加CSS=_附加CSS,
        脚本=_脚本,
        场景=scene,
        档位=档位,
        扩展变量="""html[data-theme="dark"]{--path-color:#59e3ff;--path-soft:rgba(89,227,255,.18)}
html[data-theme="light"]{--path-color:#00a087;--path-soft:rgba(0,160,135,.18)}""",
        页脚=(
            "由「看见变换智能体」的 <b>最速下降</b> 技能编译：Scene JSON → 本地渲染 → 独立核验。<br>"
            "路径、等高线、直角与读数都由同一套二次函数几何实时计算。"
        ),
    )


_附加CSS = r"""
#path2d{aspect-ratio:1000/580}
#surface3d{aspect-ratio:1000/560;cursor:grab}

/* 简略档不改变主图：仍是这张 3D 曲面，只把画布放大到一屏。
   第二个舞台（2D 投影）收起画布、只保留播放控制条；
   读图四步属于讲解面板，简略档一并隐藏。 */
[data-mode="简略"] .left-col{gap:0}
[data-mode="简略"] .left-col > .stage:first-of-type{
  flex:1 1 auto; height:auto; min-height:0; padding-bottom:0;
}
[data-mode="简略"] .left-col > .stage:nth-of-type(2){
  flex:0 0 auto; height:auto; padding:4px 10px 8px;
  background:none; border:0;
}
[data-mode="简略"] .left-col > .stage:nth-of-type(2) .stagebar{
  display:flex !important; margin:0; justify-content:center;
}
[data-mode="简略"] .left-col > .stage:nth-of-type(2) .stage-title{display:none !important}
[data-mode="简略"] .left-col > .stage:nth-of-type(2) .canvas-wrap,
[data-mode="简略"] .left-col > .stage:nth-of-type(2) .caption,
[data-mode="简略"] .left-col > .stage:nth-of-type(2) .legend{display:none !important}
[data-mode="简略"] .steps-card{display:none !important}
"""

_主体 = r"""<main class="app">
    <div class="left-col">
      <section class="card stage">
        <div class="stagebar">
          <div class="stage-title">3D：抛物曲面 z=f(x₁,x₂)</div>
          <div class="stage-actions">
            <button class="btn" id="reset3dBtn" type="button">↺ 重置视角</button>
          </div>
        </div>
        <div class="canvas-wrap"><canvas id="surface3d" width="1000" height="560" aria-label="抛物曲面、等高线与曲面上的最速下降路径"></canvas></div>
        <div class="caption" id="caption3d">曲面 z=f(x₁,x₂) 是椭圆抛物面；等高线是水平切片；高亮曲线是曲面上的最速下降路径；竖直虚线把它投影到 z=0 平面。</div>
      </section>

      <section class="card stage">
        <div class="stagebar">
          <div class="stage-title">2D 俯视（投影）：等高线与最速下降路径</div>
          <div class="stage-actions 动画控件">
            <button class="btn primary" id="playBtn" type="button">▶ 播放下降</button>
            <button class="btn" id="stepBackBtn" type="button">◀ 上一步</button>
            <button class="btn" id="stepFwdBtn" type="button">下一步 ▶</button>
            <button class="btn" id="resetBtn" type="button">↺ 重置</button>
          </div>
        </div>
        <div class="canvas-wrap"><canvas id="path2d" width="1000" height="580" aria-label="等高线与最速下降折线"></canvas></div>
        <div class="caption" id="caption"></div>
        <div class="legend">
          <span><i class="swatch" style="background:var(--path-color)"></i>最速下降路径</span>
          <span><i class="swatch" style="background:var(--cyan)"></i>等高线 C₀>C₁>…</span>
          <span><i class="swatch" style="background:var(--red)"></i>∇f（法向）</span>
          <span><i class="dot-sw" style="background:var(--ink)"></i>x* 目标</span>
          <span>虚线：切线；方角：90°</span>
        </div>
      </section>

      <section class="card tablecard 读数面板">
        <div class="tablehead">
          <h2>迭代表</h2>
          <span id="tableNote"></span>
        </div>
        <div class="table-wrap">
          <table class="iter">
            <thead><tr><th>k</th><th>x_k</th><th>f(x_k)</th><th>α_k</th><th>‖g_k‖</th><th>g_k·g_{k−1}</th></tr></thead>
            <tbody id="iterBody"></tbody>
          </table>
        </div>
      </section>

      <section class="card steps-card 步骤面板">
        <h2>读图四步</h2>
        <ol class="steps-list" id="stepList"></ol>
      </section>
    </div>

    <aside class="panel">
      <section class="card 高级控件">
        <h2>控制</h2>
        <div class="control-row"><span>κ</span><input id="kappa" type="range" min="1.2" max="10" step="0.1"><output id="kappaOut"></output></div>
        <div class="control-row"><span>x₀</span><input id="x0Range" type="range" min="-3" max="3" step="0.05"><output id="x0Out"></output></div>
        <div class="control-row"><span>y₀</span><input id="y0Range" type="range" min="-2" max="2" step="0.05"><output id="y0Out"></output></div>
        <div class="control-row"><span>步数</span><input id="stepsRange" type="range" min="1" max="8" step="1"><output id="stepsOut"></output></div>
        <div class="toggles">
          <label><input type="checkbox" id="showFull" checked> 显示完整路径</label>
          <label><input type="checkbox" id="showGrad" checked> 显示梯度箭头</label>
          <label><input type="checkbox" id="showRight" checked> 显示直角标记与切线</label>
          <label><input type="checkbox" id="showLevels" checked> 显示等高线 C_k 标签</label>
        </div>
        <div class="row">
          <button class="btn" id="playBtn2" type="button">▶ 播放</button>
          <button class="btn" id="defaultBtn" type="button">↺ 默认参数</button>
        </div>
      </section>

      <section class="card 读数面板">
        <h2>当前段读数</h2>
        <dl class="kv" id="readout"></dl>
      </section>

      __通用侧栏__
    </aside>
  </main>

  <section class="notes 说明面板">
    <div class="notes-grid">
      <section class="card">
        <h2>更新式与精确线搜索</h2>
        <p>二次目标 <b>f(x)=½xᵀAx</b>，梯度 <b>g=Ax</b>。最速下降：</p>
        <div class="formula">x_{k+1} = x_k − α_k g_k
α_k = argmin_{α≥0} f(x_k − α g_k)
     = (g_k·g_k) / (g_k·A g_k)</div>
        <p>对 A=diag(λ₁,λ₂)，分母就是 <b>λ₁g_x² + λ₂g_y²</b>。沿一条直线把二次函数压成
          关于 α 的抛物线，顶点就是 α_k。</p>
        <p>把 f 想成抛物曲面 z=f(x,y)：等高线是水平切片；最速下降路径是在曲面上往下走，
          投影到 x₁Ox₂ 平面就是左下这幅图。</p>
      </section>

      <section class="card">
        <h2>为什么相邻两段垂直</h2>
        <p>固定 x_k，沿方向 d_k=−g_k 走，定义一元函数</p>
        <div class="formula">φ(α) = f(x_k − α g_k)
φ′(α) = − g_k · ∇f(x_k − α g_k)</div>
        <p>精确线搜索让 φ′(α_k)=0，而 x_{k+1}=x_k−α_k g_k，所以</p>
        <div class="formula">g_k · g_{k+1} = 0</div>
        <p>下一段方向是 −g_{k+1}，上一段方向是 −g_k，于是
          <b>(x_{k+1}−x_k) ⊥ (x_{k+2}−x_{k+1})</b>。正交性不是画图技巧，是精确线搜索的驻点条件。</p>
      </section>

      <section class="card">
        <h2>几何：法向出发，切向到达</h2>
        <p>在 x_k，等高线 C_k 的法向是 g_k；第一段沿 <b>−g_k</b>，所以<b>从法向出发</b>。</p>
        <p>走到 x_{k+1}，由于 g_{k+1}·(x_{k+1}−x_k)=0，上一段与 C_{k+1} 的切线平行，
          所以<b>在切点到达</b>。下一段又沿 −g_{k+1}，是 C_{k+1} 的法向。</p>
        <p>切向与法向垂直 ⇒ 每个拐点都是 90°，路径只能在等高线之间来回穿，
          形成图中的锯齿。页面的虚线是切线，红色短箭头是 ∇f（法向），方角标出 90°。</p>
        <p><b>3D 与 2D 的区别：</b>正交性说的是<b>水平方向</b>。曲面上的路径还带着 z 分量，
          在 3D 里相邻两段看起来不一定成直角；把 z 压掉、看俯视图，才是经典等值线图和 90°。
          上方 3D 图是抛物曲面，下方 2D 图是它的投影，两幅图的动点是同一个 r(t)。</p>
      </section>

      <section class="card">
        <h2>锯齿与条件数</h2>
        <p>等高线椭圆的扁的程度由 <b>κ=λ₂/λ₁</b> 决定。κ 越大，椭圆越扁，
          负梯度方向越偏离指向中心的“谷底方向”，锯齿越尖、收敛越慢。</p>
        <div class="formula">κ = λ₂ / λ₁</div>
        <p>拖动 κ 滑杆可以看：κ=1 时等高线是圆，一步到中心；κ 增大后，路径开始
          在狭长谷底两侧来回摆。精确线搜索保证每步都最优，但不保证方向“聪明”。</p>
      </section>

      <section class="card linkcard">
        <h2>相关演示</h2>
        <p>等高线/水平集的来源与参数化：<a href="水平集.html">水平集演示 →</a></p>
        <p>约束边界与等高线相切、∇f 沿法向：<a href="index.html">FONC 边界点演示 →</a></p>
      </section>

      <section class="card">
        <h2>一句话总结</h2>
        <p><b>梯度是等高线的法向，精确线搜索的终点让上一步变成新等高线的切向；
          法向与切向垂直，所以最速下降的路径必然锯齿。</b></p>
      </section>
    </div>
  </section>

  """

_脚本 = r"""
(function(){
"use strict";
const scene = JSON.parse(document.getElementById("scene-data").textContent);

const A1 = scene.problem.lambda1;
const DEF = {kappa: scene.problem.lambda2, x0: scene.start[0], y0: scene.start[1], steps: scene.steps};

const S = {
  kappa: scene.problem.lambda2,
  x0: scene.start[0],
  y0: scene.start[1],
  steps: scene.steps,
  k: 0,
  frac: 0,
  playing: false,
  full: true,
  grads: true,
  rights: true,
  levelLabels: true,
  theme: new URLSearchParams(location.search).get("theme") || scene.theme || "dark",
  raf: 0,
  last: 0
};

function f(x,y){ return 0.5*(A1*x*x + S.kappa*y*y); }
function grad(x,y){ return [A1*x, S.kappa*y]; }
function alphaAt(x,y){
  const g=grad(x,y);
  const gg=g[0]*g[0]+g[1]*g[1];
  const gag=A1*g[0]*g[0]+S.kappa*g[1]*g[1];
  return gag<=1e-16?0:gg/gag;
}
function computePath(){
  let x=S.x0, y=S.y0;
  const out=[];
  for (let k=0;k<=S.steps;k++){
    const g=grad(x,y);
    const item={k,x,y,f:f(x,y),gx:g[0],gy:g[1],gn:Math.hypot(g[0],g[1])};
    if (k>0){
      const p=out[k-1];
      const denom=(item.gn*p.gn)||1;
      item.orth=Math.abs(g[0]*p.gx+g[1]*p.gy)/denom;
      item.angle=Math.acos(clamp(item.orth,-1,1))*R2D;
    }
    if (k<S.steps){
      const a=alphaAt(x,y);
      const nx=x-a*g[0], ny=y-a*g[1];
      item.alpha=a;
      item.stepLen=a*item.gn;
      item.nx=nx; item.ny=ny;
      out.push(item);
      x=nx; y=ny;
    } else {
      out.push(item);
    }
  }
  return out;
}
let path = computePath();

const PAL = {
  dark:{
    plotBg:"rgba(8,14,22,.35)", low:[12,45,80], mid:[52,150,170], high:[118,24,168],
    grid:"rgba(148,163,184,.13)", axis:"rgba(148,163,184,.35)",
    level:"rgba(225,240,250,.55)", levelStrong:"rgba(235,248,255,.8)",
    path:"#59e3ff", pathFaint:"rgba(89,227,255,.24)", grad:"#ff6b6b",
    tangent:"rgba(220,238,250,.45)", right:"rgba(235,248,255,.85)",
    ink:"#e9f0f8", muted:"#93a4b8", dim:"#6b7c91", halo:"#080c12",
    target:"#e9f0f8", point:"#59e3ff",
    planeFill:"rgba(255,255,255,.05)", planeLine:"rgba(255,255,255,.52)",
    planeGrid:"rgba(255,255,255,.12)", mesh:"rgba(255,255,255,.07)",
    pointGlow:"rgba(89,227,255,.20)"
  },
  light:{
    plotBg:"rgba(255,255,255,.55)", low:[236,242,247], mid:[96,186,211], high:[92,116,158],
    grid:"rgba(23,34,46,.10)", axis:"rgba(23,34,46,.32)",
    level:"rgba(35,55,75,.42)", levelStrong:"rgba(20,40,60,.78)",
    path:"#00a087", pathFaint:"rgba(0,160,135,.24)", grad:"#b2182b",
    tangent:"rgba(35,55,75,.36)", right:"rgba(20,40,60,.80)",
    ink:"#17222e", muted:"#556675", dim:"#8493a3", halo:"#f7f8fa",
    target:"#17222e", point:"#00a087",
    planeFill:"rgba(255,255,255,.72)", planeLine:"rgba(40,70,100,.38)",
    planeGrid:"rgba(40,70,100,.12)", mesh:"rgba(255,255,255,.36)",
    pointGlow:"rgba(0,160,135,.18)"
  }
};
function pal(){ return PAL[S.theme]||PAL.dark; }

/* ---------- canvas ---------- */
const cv=$("path2d"), ctx=cv.getContext("2d");
let W=900,H=520,dpr=1;
function setupCanvas(){
  const r=公共画布(cv,ctx,580/1000);
  W=r[0]; H=r[1]; dpr=r[2];
}
function toScreen(p,v){ return [v.cx+p[0]*v.scale, v.cy-p[1]*v.scale]; }

function makeView(){
  const C0=Math.max(path[0].f,1e-6);
  const rx0=Math.sqrt(2*C0/A1), ry0=Math.sqrt(2*C0/S.kappa);
  const xr=rx0*1.15+0.22, yr=ry0*1.15+0.22;
  const m=76;
  const scale=Math.min((W-2*m)/(2*xr),(H-2*m)/(2*yr));
  return {cx:W/2, cy:H/2, scale, xr, yr, C0};
}

function heat(t){
  const p=pal();
  t=clamp(t,0,1);
  const c=t<.5?mix(p.low,p.mid,t*2):mix(p.mid,p.high,(t-.5)*2);
  return "rgb("+c[0]+","+c[1]+","+c[2]+")";
}

/* ---------- drawing ---------- */
function currentPoint(){
  if (S.k>=S.steps) {
    const p=path[S.steps];
    return {p:[p.x,p.y], f:p.f};
  }
  const a=path[S.k], b=path[S.k+1];
  const t=S.frac;
  const x=a.x+t*(b.x-a.x), y=a.y+t*(b.y-a.y);
  return {p:[x,y], f:f(x,y)};
}

/* ---------- 3D paraboloid ---------- */
const cv3=$("surface3d"), ctx3=cv3.getContext("2d");
let W3=900,H3=500,dpr3=1,off3=null,offCtx3=null,cam3=null;
const V3={yaw:-0.55,pitch:0.47,zF:0.26};

function setup3D(){
  const r=公共画布(cv3,ctx3,560/1000);
  W3=r[0]; H3=r[1]; dpr3=r[2];
  off3=document.createElement("canvas");
  off3.width=cv3.width; off3.height=cv3.height;
  offCtx3=off3.getContext("2d");
  offCtx3.setTransform(dpr3,0,0,dpr3,0,0);
}
function surfaceDomain(){
  const C0=Math.max(path[0].f,1e-6);
  const rx=Math.sqrt(2*C0/A1), ry=Math.sqrt(2*C0/S.kappa);
  return {Dx:Math.max(0.8,rx*1.08+0.08), Dy:Math.max(0.6,ry*1.08+0.08)};
}
function makeCam3(){
  const {Dx,Dy}=surfaceDomain();
  const c=三维相机(W3,H3,V3,[[-Dx,Dx],[-Dy,Dy],[0,f(Dx,Dy)]],{边距:[110,90]});
  c.zMax=f(Dx,Dy); c.Dx=Dx; c.Dy=Dy;
  return c;
}
function proj3(x,y,z,c){ return 三维投影(x,y,z,c); }
function depth3(x,y,z,c){ return 三维深度(x,y,z,c); }
function render3DStatic(){
  if(!offCtx3) return;
  const ctx=offCtx3;
  ctx.setTransform(dpr3,0,0,dpr3,0,0);
  ctx.clearRect(0,0,W3,H3);
  cam3=makeCam3();
  const c=cam3, p=pal();
  const {Dx,Dy}=c;

  /* base z=0 */
  ctx.save();
  const bc=[[-Dx,-Dy,0],[Dx,-Dy,0],[Dx,Dy,0],[-Dx,Dy,0]];
  ctx.beginPath();
  bc.forEach((q,i)=>{const P=proj3(q[0],q[1],q[2],c); i?ctx.lineTo(P[0],P[1]):ctx.moveTo(P[0],P[1]);});
  ctx.closePath();
  ctx.fillStyle=p.planeFill; ctx.fill();
  ctx.strokeStyle=p.axis; ctx.lineWidth=1; ctx.stroke();
  ctx.strokeStyle=p.grid; ctx.lineWidth=.7;
  for (let i=1;i<6;i++){
    const x=-Dx+2*Dx*i/6;
    let A=proj3(x,-Dy,0,c), B=proj3(x,Dy,0,c);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    const y=-Dy+2*Dy*i/6;
    A=proj3(-Dx,y,0,c); B=proj3(Dx,y,0,c);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
  }
  for (let k=0;k<=S.steps;k++){
    const C=path[k].f;
    const rx=Math.sqrt(Math.max(0,2*C/A1)), ry=Math.sqrt(Math.max(0,2*C/S.kappa));
    if(rx<1e-6||ry<1e-6) continue;
    ctx.beginPath();
    for (let j=0;j<=80;j++){
      const th=2*Math.PI*j/80;
      const P=proj3(rx*Math.cos(th),ry*Math.sin(th),0,c);
      j?ctx.lineTo(P[0],P[1]):ctx.moveTo(P[0],P[1]);
    }
    ctx.strokeStyle=p.level; ctx.lineWidth=.9; ctx.setLineDash([4,5]); ctx.stroke();
    ctx.setLineDash([]);
  }
  ctx.restore();

  /* surface mesh */
  const G=44;
  const XS=[],YS=[];
  for (let i=0;i<=G;i++) XS.push(-Dx+2*Dx*i/G);
  for (let j=0;j<=G;j++) YS.push(-Dy+2*Dy*j/G);
  const {ZS}=曲面网格(XS,YS,f);
  const quads=曲面四边形(XS,YS,ZS,c,z=>heat(z/(c.zMax||1)));
  ctx.save(); ctx.globalAlpha=.82;
  绘制四边形(ctx,quads);
  ctx.globalAlpha=1; ctx.strokeStyle=p.mesh; ctx.lineWidth=.5;
  for (let j=0;j<=G;j+=4){
    ctx.beginPath();
    for (let i=0;i<=G;i++){
      const Q=proj3(XS[i],YS[j],ZS[j][i],c);
      i?ctx.lineTo(Q[0],Q[1]):ctx.moveTo(Q[0],Q[1]);
    }
    ctx.stroke();
  }
  for (let i=0;i<=G;i+=4){
    ctx.beginPath();
    for (let j=0;j<=G;j++){
      const Q=proj3(XS[i],YS[j],ZS[j][i],c);
      j?ctx.lineTo(Q[0],Q[1]):ctx.moveTo(Q[0],Q[1]);
    }
    ctx.stroke();
  }
  ctx.restore();

  /* level curves on the surface */
  ctx.save();
  for (let k=0;k<=S.steps;k++){
    const C=path[k].f;
    const rx=Math.sqrt(Math.max(0,2*C/A1)), ry=Math.sqrt(Math.max(0,2*C/S.kappa));
    if(rx<1e-6||ry<1e-6) continue;
    ctx.beginPath();
    for (let j=0;j<=120;j++){
      const th=2*Math.PI*j/120;
      const Q=proj3(rx*Math.cos(th),ry*Math.sin(th),C,c);
      j?ctx.lineTo(Q[0],Q[1]):ctx.moveTo(Q[0],Q[1]);
    }
    ctx.strokeStyle=p.levelStrong; ctx.lineWidth=k===0?1.8:1.1;
    ctx.setLineDash(k===0?[]:[4,5]); ctx.stroke(); ctx.setLineDash([]);
    const th=(50+k*27)*D2R;
    const Q=proj3(rx*Math.cos(th),ry*Math.sin(th),C,c);
    txt(ctx,"C"+k,Q[0]+5,Q[1]-7,p.levelStrong,10.5,"left",600);
  }
  ctx.restore();

  /* path on the surface：亮色下先描一圈纸白，让青绿在蓝色曲面上不糊 */
  ctx.save();
  ctx.lineJoin="round"; ctx.lineCap="round";
  ctx.beginPath();
  for (let i=0;i<S.steps;i++){
    for (let j=0;j<=28;j++){
      const t=j/28;
      const x=path[i].x+t*(path[i+1].x-path[i].x);
      const y=path[i].y+t*(path[i+1].y-path[i].y);
      const Q=proj3(x,y,f(x,y),c);
      (i===0&&j===0)?ctx.moveTo(Q[0],Q[1]):ctx.lineTo(Q[0],Q[1]);
    }
  }
  if (S.theme==="light"){ ctx.strokeStyle=p.halo; ctx.lineWidth=6.8; ctx.stroke(); }
  ctx.strokeStyle=p.path; ctx.lineWidth=3.4; ctx.shadowColor=p.path; ctx.shadowBlur=8;
  ctx.stroke(); ctx.shadowBlur=0;
  ctx.restore();

  /* points + labels */
  for (let i=0;i<=S.steps;i++){
    const q=path[i];
    const P=proj3(q.x,q.y,q.f,c);
    dot(ctx,P,i===0?6.2:5.0,p.point,p.halo);
    const label=i===0?"x⁰":(i===1?"x¹":(i===2?"x²":(i===S.steps?"x"+sup(i):"")));
    if(label) txt(ctx,label,P[0]+10,P[1]-10,p.ink,12.5,"left",700);
  }

  /* projection lines + base path */
  ctx.save();
  ctx.setLineDash([3,5]); ctx.lineWidth=1; ctx.strokeStyle=p.path; ctx.globalAlpha=.42;
  for (let i=0;i<=S.steps;i++){
    const q=path[i];
    const A=proj3(q.x,q.y,q.f,c), B=proj3(q.x,q.y,0,c);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    dot(ctx,B,2.6,p.path,false);
  }
  ctx.beginPath();
  for (let i=0;i<=S.steps;i++){
    const B=proj3(path[i].x,path[i].y,0,c);
    i?ctx.lineTo(B[0],B[1]):ctx.moveTo(B[0],B[1]);
  }
  ctx.strokeStyle=p.path; ctx.globalAlpha=.55; ctx.lineWidth=1.6; ctx.setLineDash([]); ctx.stroke();
  ctx.restore();

  /* target */
  const O=proj3(0,0,0,c);
  dot(ctx,O,3.2,p.ink,p.halo);
  txt(ctx,"x*",O[0]+7,O[1]+15,p.ink,11.5,"left",700);

  /* labels */
  txt(ctx,"z=f(x₁,x₂)：椭圆抛物面",16,22,p.muted,12.5,"left",600);
  txt(ctx,"虚线：投影到 z=0",16,H3-18,p.dim,11,"left",500);
}

function present3D(){
  if(!off3) return;
  ctx3.setTransform(1,0,0,1,0,0);
  ctx3.clearRect(0,0,cv3.width,cv3.height);
  ctx3.drawImage(off3,0,0);
  ctx3.setTransform(dpr3,0,0,dpr3,0,0);
  if(!cam3) return;
  const p=pal();
  const cur=currentPoint();
  const A=proj3(cur.p[0],cur.p[1],cur.f,cam3);
  const B=proj3(cur.p[0],cur.p[1],0,cam3);
  ctx3.save();
  ctx3.setLineDash([3,5]); ctx3.strokeStyle=p.path; ctx3.globalAlpha=.65;
  ctx3.beginPath(); ctx3.moveTo(A[0],A[1]); ctx3.lineTo(B[0],B[1]); ctx3.stroke();
  ctx3.setLineDash([]); dot(ctx3,B,3,p.path,false);
  ctx3.beginPath(); ctx3.arc(A[0],A[1],9,0,Math.PI*2);
  ctx3.fillStyle=p.pointGlow; ctx3.fill();
  dot(ctx3,A,5.4,p.path,p.halo);
  ctx3.restore();
}

let need3=false, raf3=0;
function request3D(){
  need3=true;
  if(raf3) return;
  raf3=requestAnimationFrame(()=>{
    raf3=0;
    if(!need3) return;
    need3=false;
    render3DStatic();
    present3D();
  });
}

function draw(){
  const p=pal();
  const v=makeView();
  ctx.setTransform(dpr,0,0,dpr,0,0);
  ctx.clearRect(0,0,W,H);
  ctx.fillStyle=p.plotBg; ctx.fillRect(0,0,W,H);

  /* heat bands */
  const N=28;
  for (let j=N;j>=1;j--){
    const C=v.C0*j/N;
    const rx=Math.sqrt(2*C/A1), ry=Math.sqrt(2*C/S.kappa);
    const P=toScreen([0,0],v);
    ctx.beginPath();
    ctx.ellipse(P[0],P[1],rx*v.scale,ry*v.scale,0,0,Math.PI*2);
    ctx.fillStyle=heat(C/v.C0);
    ctx.fill();
  }
  绘制二维网格(ctx, {
    W,H,xMin:-v.xr,xMax:v.xr,yMin:-v.yr,yMax:v.yr,
    toS:(x,y)=>toScreen([x,y],v), p,
    xLabel:"x₁", xLabelPos:[W-18,H/2+20],
    yLabel:"x₂", yLabelPos:[W/2-16,20],
  });

  /* level curves C_k */
  ctx.save();
  for (let k=0;k<=S.steps;k++){
    const C=path[k].f;
    const rx=Math.sqrt(Math.max(0,2*C/A1)), ry=Math.sqrt(Math.max(0,2*C/S.kappa));
    if (rx<1e-6||ry<1e-6) continue;
    const P=toScreen([0,0],v);
    ctx.beginPath(); ctx.ellipse(P[0],P[1],rx*v.scale,ry*v.scale,0,0,Math.PI*2);
    ctx.strokeStyle=k===0?p.levelStrong:p.level;
    ctx.lineWidth=k===0?1.7:1.1;
    ctx.setLineDash(k===0?[]:[4,5]);
    ctx.stroke();
    if (S.levelLabels){
      const ang=(60 + k*23)*D2R;
      const q=toScreen([rx*Math.cos(ang),ry*Math.sin(ang)],v);
      txt(ctx,"C"+k,q[0]+6,q[1]-8,p.levelStrong,10.5,"left",600);
    }
  }
  ctx.setLineDash([]);
  ctx.restore();

  const pts=path.map(it=>[it.x,it.y]);

  /* tangents + right-angle marks */
  if (S.rights){
    ctx.save();
    for (let i=0;i<=S.steps;i++){
      const Pi=toScreen(pts[i],v);
      if (i===0){
        if (S.steps>=1){
          const v1=V.unit(V.sub(pts[1],pts[0]));
          const vs=[v1[0],-v1[1]];
          const ts=[-vs[1],vs[0]];
          const a=[Pi[0]-ts[0]*42,Pi[1]-ts[1]*42], b=[Pi[0]+ts[0]*42,Pi[1]+ts[1]*42];
          ctx.strokeStyle=p.tangent; ctx.lineWidth=1; ctx.setLineDash([4,5]);
          ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke();
          ctx.setLineDash([]);
          drawRight(ctx,Pi,vs,ts,p.right);
        }
      } else {
        const u=V.unit(V.sub(pts[i-1],pts[i]));
        const us=[u[0],-u[1]];
        const a=[Pi[0]-us[0]*42,Pi[1]-us[1]*42], b=[Pi[0]+us[0]*42,Pi[1]+us[1]*42];
        ctx.strokeStyle=p.tangent; ctx.lineWidth=1; ctx.setLineDash([4,5]);
        ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke();
        ctx.setLineDash([]);
        if (i<S.steps){
          const w=V.unit(V.sub(pts[i+1],pts[i]));
          const ws=[w[0],-w[1]];
          drawRight(ctx,Pi,us,ws,p.right);
          if (i===1) txt(ctx,"90°",Pi[0]+18,Pi[1]-20,p.right,11,"left",700);
        }
      }
    }
    ctx.restore();
  }

  /* full or revealed path：亮色下先描纸白，和蓝色等高线拉开 */
  const cur=currentPoint();
  ctx.save();
  const upTo = S.full ? S.steps : S.k;
  ctx.beginPath();
  for (let i=0;i<upTo;i++){
    const A=toScreen(pts[i],v), B=toScreen(pts[i+1],v);
    i?ctx.lineTo(A[0],A[1]):ctx.moveTo(A[0],A[1]);
    ctx.lineTo(B[0],B[1]);
  }
  if (S.k<S.steps && (!S.full || S.frac>0)){
    const A=toScreen(pts[S.k],v), B=toScreen(cur.p,v);
    upTo?ctx.lineTo(A[0],A[1]):ctx.moveTo(A[0],A[1]);
    ctx.lineTo(B[0],B[1]);
  }
  ctx.lineJoin="round"; ctx.lineCap="round";
  if (S.theme==="light"){ ctx.strokeStyle=p.halo; ctx.lineWidth=6.0; ctx.stroke(); }
  ctx.strokeStyle=p.path; ctx.lineWidth=2.6;
  ctx.shadowColor=p.path; ctx.shadowBlur=5;
  ctx.stroke(); ctx.shadowBlur=0;
  ctx.restore();
  // arrows at segment ends
  for (let i=0;i<S.steps;i++){
    const A=toScreen(pts[i],v), B=toScreen(pts[i+1],v);
    if (S.full || i<S.k) arrow(ctx,A,B,p.path,2.2,9);
  }

  /* gradient arrows */
  if (S.grads){
    for (let i=0;i<=S.steps;i++){
      const g=[path[i].gx,path[i].gy], gn=Math.hypot(g[0],g[1]);
      if (gn<1e-4) continue;
      const u=[g[0]/gn,g[1]/gn];
      const P=toScreen(pts[i],v);
      const Q=[P[0]+u[0]*34,P[1]-u[1]*34];
      arrow(ctx,P,Q,p.grad,1.6,7);
    }
    txt(ctx,"∇f",toScreen(pts[0],v)[0]-30,toScreen(pts[0],v)[1]-26,p.grad,11,"center",700);
  }

  /* points + labels */
  for (let i=0;i<=S.steps;i++){
    const P=toScreen(pts[i],v);
    const shown=S.full || i<=S.k;
    if (!shown) continue;
    dot(ctx,P,i===0?5.5:4.2, p.point, p.halo);
    const label = i===0? "x⁰" : (i===1? "x¹" : (i===2? "x²" : (i===S.steps? "x"+sup(i) : "")));
    if (label){
      const off = i===0?[12,-12] : (i===1?[10,16] : (i===2?[-8,-14] : [10,-10]));
      txt(ctx,label,P[0]+off[0],P[1]+off[1],p.ink,13,"left",700);
    }
  }
  /* first segment label */
  if (S.steps>=1){
    const A=toScreen(pts[0],v), B=toScreen(pts[1],v);
    const mx=(A[0]+B[0])/2, my=(A[1]+B[1])/2;
    txt(ctx,"−∇f(x⁰)",mx+10,my+16,p.path,11.5,"left",700);
  }

  /* target */
  const O=toScreen([0,0],v);
  dot(ctx,O,3.2,p.target,p.halo);
  txt(ctx,"x*",O[0]+8,O[1]+16,p.target,12,"left",700);

  /* current moving dot */
  const P=toScreen(cur.p,v);
  ctx.save();
  ctx.beginPath(); ctx.arc(P[0],P[1],9,0,Math.PI*2);
  ctx.fillStyle=p.pointGlow; ctx.fill();
  dot(ctx,P,5.5,p.path,p.halo);
  ctx.restore();

  /* level legend */
  txt(ctx,"C₀ > C₁ > … > C"+S.steps,16,20,p.levelStrong,11.5,"left",600);

  present3D();
}


/* ---------- table ---------- */
function buildTable(){
  const body=$("iterBody");
  body.innerHTML="";
  path.forEach((it)=>{
    const tr=document.createElement("tr");
    tr.dataset.k=String(it.k);
    const orth = it.k===0 ? "—" : (it.orth?it.orth.toExponential(0):"0");
    tr.innerHTML=
      "<td>"+it.k+"</td>"+
      "<td>("+fmt(it.x,3)+", "+fmt(it.y,3)+")</td>"+
      "<td>"+fmt(it.f,4)+"</td>"+
      "<td>"+(it.k<S.steps?fmt(it.alpha,4):"—")+"</td>"+
      "<td>"+fmt(it.gn,3)+"</td>"+
      "<td>"+orth+"</td>";
    tr.addEventListener("click",()=>{
      pause();
      S.k=Math.min(it.k,S.steps);
      S.frac=0;
      updateUI(); draw();
    });
    body.appendChild(tr);
  });
  $("tableNote").textContent="κ = "+S.kappa.toFixed(2)+" · "+S.steps+" 步 · 点击行可跳转";
}
function syncTable(){
  document.querySelectorAll("#iterBody tr").forEach(tr=>{
    tr.classList.toggle("active", Number(tr.dataset.k)===Math.min(S.k,S.steps));
  });
}

/* ---------- UI ---------- */
function updateCaption(){
  if (S.k>=S.steps){
    $("caption").innerHTML="<b>到达 x"+sup(S.steps)+"。</b>最后一段仍满足：上一段在终点与等高线相切，下一步沿新等高线的法向。";
    return;
  }
  const a=path[S.k], b=path[S.k+1];
  $("caption").innerHTML="<b>第 "+S.k+" 段：</b>从 x"+sup(S.k)+" 沿 −∇f(x"+sup(S.k)+") 走到 x"+sup(S.k+1)+
    "。精确线搜索让 g"+sup(S.k+1)+"·g"+sup(S.k)+"=0，所以下一段与这一段垂直；上一段在终点与 C"+sup(S.k+1)+" 相切。";
}
function updateReadout(){
  const p=pal();
  const cur=currentPoint();
  const k=Math.min(S.k,S.steps);
  const it=path[k];
  const g=grad(cur.p[0],cur.p[1]);
  const kk=S.k;
  const isLast = kk>=S.steps;
  const alpha = kk<S.steps ? path[kk].alpha : null;
  const orth = (!isLast && path[kk+1]) ? path[kk+1].orth : null;
  const nextAngle = (!isLast && path[kk+1]) ? path[kk+1].angle : null;
  $("readout").innerHTML=
    "<dt>当前段</dt><dd>"+Math.min(S.k,S.steps)+" / "+S.steps+"</dd>"+
    "<dt>τ</dt><dd>"+S.frac.toFixed(2)+"</dd>"+
    "<dt>x(τ)</dt><dd>("+fmt(cur.p[0],3)+", "+fmt(cur.p[1],3)+")</dd>"+
    "<dt>f(x(τ))</dt><dd>"+fmt(cur.f,4)+"</dd>"+
    "<dt>∇f(x(τ))</dt><dd>("+fmt(g[0],3)+", "+fmt(g[1],3)+")</dd>"+
    "<dt>α_k</dt><dd>"+(alpha===null?"—":fmt(alpha,4))+"</dd>"+
    "<dt>‖g_k‖</dt><dd>"+fmt(it.gn,3)+"</dd>"+
    "<dt>本段长度</dt><dd>"+(it.stepLen?fmt(it.stepLen,3):"—")+"</dd>"+
    "<dt>g_{k+1}·g_k</dt><dd class=\"pos\">"+(orth===null?"—":orth.toExponential(1))+"</dd>"+
    "<dt>下两段夹角</dt><dd class=\"pos\">"+(nextAngle===null?"—":nextAngle.toFixed(2)+"°")+"</dd>";
}
function syncControls(){
  $("kappa").value=S.kappa.toFixed(1);
  $("kappaOut").textContent=S.kappa.toFixed(1);
  $("x0Range").value=S.x0.toFixed(2);
  $("x0Out").textContent=S.x0.toFixed(2);
  $("y0Range").value=S.y0.toFixed(2);
  $("y0Out").textContent=S.y0.toFixed(2);
  $("stepsRange").value=String(S.steps);
  $("stepsOut").textContent=String(S.steps);
  $("playBtn").textContent=S.playing?"❚❚ 暂停":"▶ 播放下降";
  $("playBtn2").textContent=S.playing?"❚❚ 暂停":"▶ 播放";
  $("showFull").checked=S.full;
  $("showGrad").checked=S.grads;
  $("showRight").checked=S.rights;
  $("showLevels").checked=S.levelLabels;
}
function updateUI(){
  updateCaption();
  updateReadout();
  syncTable();
  syncControls();
}

/* ---------- animation ---------- */
const 播放器 = 创建播放器(S, dt=>{
  if (S.k<S.steps){
    S.frac += dt*0.75;
    if (S.frac>=1){
      S.k++;
      S.frac=0;
      if (S.k>=S.steps){ S.k=S.steps; S.frac=0; S.playing=false; }
    }
  } else {
    S.playing=false;
  }
}, ()=>{ updateUI(); draw(); });
function tick(ts){ 播放器.tick(ts); }
function play(){ if (S.k>=S.steps){ S.k=0; S.frac=0; } 播放器.play(); }
function pause(){ 播放器.pause(); }
function togglePlay(){ 播放器.toggle(); }
function stepFwd(){
  pause();
  if (S.k<S.steps){ S.k++; S.frac=0; }
  updateUI(); draw();
}
function stepBack(){
  pause();
  if (S.k>0) S.k--;
  S.frac=0; updateUI(); draw();
}

/* ---------- recompute ---------- */
function recompute(){
  path=computePath();
  S.k=0; S.frac=0; S.playing=false;
  if (S.raf){cancelAnimationFrame(S.raf);S.raf=0;}
  buildTable(); updateUI(); draw(); request3D();
}
function readControls(){
  S.kappa=clamp(Number($("kappa").value),1.2,10);
  S.x0=clamp(Number($("x0Range").value),-3,3);
  S.y0=clamp(Number($("y0Range").value),-2,2);
  S.steps=clamp(Math.round(Number($("stepsRange").value)),1,8);
}

/* ---------- theme ---------- */

/* ---------- bind ---------- */
function bind(){
  ["kappa","x0Range","y0Range","stepsRange"].forEach(id=>{
    $(id).addEventListener("input",()=>{
      readControls();
      recompute();
    });
  });
  $("playBtn").addEventListener("click",togglePlay);
  $("playBtn2").addEventListener("click",togglePlay);
  $("stepFwdBtn").addEventListener("click",stepFwd);
  $("stepBackBtn").addEventListener("click",stepBack);
  $("resetBtn").addEventListener("click",()=>{
    pause();
    S.k=0; S.frac=0; updateUI(); draw();
  });
  $("defaultBtn").addEventListener("click",()=>{
    S.kappa=DEF.kappa; S.x0=DEF.x0; S.y0=DEF.y0; S.steps=DEF.steps;
    recompute();
  });
  $("showFull").addEventListener("change",e=>{S.full=e.target.checked;draw();});
  $("showGrad").addEventListener("change",e=>{S.grads=e.target.checked;draw();});
  $("showRight").addEventListener("change",e=>{S.rights=e.target.checked;draw();});
  $("showLevels").addEventListener("change",e=>{S.levelLabels=e.target.checked;draw();});
  绑定拖拽旋转(cv3, V3, request3D, {最小仰角:0.15, 最大仰角:1.2, 灵敏度X:0.008, 灵敏度Y:0.006});
  $("reset3dBtn").addEventListener("click",()=>{
    V3.yaw=-0.55; V3.pitch=0.55; request3D();
  });

  绑定窗口缩放(()=>{setupCanvas();setup3D();draw();request3D();});
  绑定主题($("themeBtn"), S, ()=>{draw();request3D();});
  绑定下载($("downloadBtn"), scene, "最速下降场景.json");
}

function buildStaticUI(){
  填充通用面板(scene, "steps_text");
}

/* ---------- start ---------- */
应用主题(S,$("themeBtn"));
buildStaticUI();
setupCanvas();
setup3D();
$("kappa").value=S.kappa.toFixed(1);
$("x0Range").value=S.x0.toFixed(2);
$("y0Range").value=S.y0.toFixed(2);
$("stepsRange").value=String(S.steps);
buildTable();
bind();
updateUI();
draw();
request3D();
})();
"""
