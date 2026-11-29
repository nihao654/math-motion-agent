"""通用三维绘制引擎：三角面片 + 极简相机 + 画家算法。

只认识图元：三角面片 / 三维曲线 / 三维箭头 / 三维散点 / 三维文字。
不引入 WebGL、Three.js 或任何第三方库。
"""
from __future__ import annotations

import html as _html
from typing import Any

from 渲染_公共 import 页面骨架, 过程控件HTML
from 渲染_通用二维 import 面板HTML
from 视图模型 import 校验三维视图模型


_引擎JS = r"""
(function(){
"use strict";
const SCENE = JSON.parse(document.getElementById("scene-data").textContent);
const vm = SCENE;
const cv = document.getElementById("view3d"), ctx = cv.getContext("2d");
let W = 900, H = 620, dpr = 1;
const 相机 = {
  yaw: ((vm.相机 && vm.相机.方位角) || 45) * D2R,
  pitch: ((vm.相机 && vm.相机.仰角) || 25) * D2R,
  缩放: 1,
  距离: (vm.相机 && vm.相机.距离) || 4.0
};
let 半径 = 1;
let 颜色缓存 = {};

function 取色(变量, 默认) {
  if (颜色缓存[变量] !== undefined) return 颜色缓存[变量];
  let v = getComputedStyle(document.documentElement).getPropertyValue(变量).trim();
  if (!v) v = 默认;
  颜色缓存[变量] = v;
  return v;
}
function 色(名, 默认) {
  if (!名) return 默认 || 取色("--accent", "#59e3ff");
  if (/^#|^rgb|^hsl/.test(名)) return 名;
  const 映射 = {
    accent: "--accent", teal: "--teal", amber: "--amber", grad: "--grad",
    tan: "--tan", cyan: "--cyan", red: "--red", ink: "--ink", muted: "--muted",
    dim: "--dim", ok: "--ok", bad: "--bad", halo: "--halo", region: "--accent"
  };
  return 取色(映射[名] || "--accent", 默认);
}
function 清缓存() { 颜色缓存 = {}; }

/* 颜色亮度调整：支持 #rrggbb 与 rgb(...) */
function 调亮度(c, f) {
  if (/^#[0-9a-fA-F]{6}$/.test(c)) {
    const r = parseInt(c.slice(1, 3), 16), g = parseInt(c.slice(3, 5), 16), b = parseInt(c.slice(5, 7), 16);
    return `rgb(${Math.min(255, Math.round(r * f))},${Math.min(255, Math.round(g * f))},${Math.min(255, Math.round(b * f))})`;
  }
  return c;
}

/* 亮色曲面：向白色混合，保持“浅面深线”的学术风 */
function 提亮(c, k) {
  if (/^#[0-9a-fA-F]{6}$/.test(c)) {
    const r = parseInt(c.slice(1, 3), 16), g = parseInt(c.slice(3, 5), 16), b = parseInt(c.slice(5, 7), 16);
    const m = v => Math.round(v + (255 - v) * k);
    return `rgb(${m(r)},${m(g)},${m(b)})`;
  }
  return c;
}

function 收集半径() {
  let m = 0;
  const 访问 = p => { if (Array.isArray(p) && p.length === 3 && p.every(Number.isFinite)) m = Math.max(m, Math.hypot(p[0], p[1], p[2])); };
  for (const 元 of vm.图元 || []) {
    if (元.类型 === "三角面片") (元.顶点 || []).forEach(访问);
    else if (元.类型 === "三维曲线") (元.数据 || []).forEach(访问);
    else if (元.类型 === "三维箭头") { 访问(元.起点); 访问(元.终点); }
    else if (元.类型 === "三维散点") (元.点 || []).forEach(p => 访问(p.位置));
    else if (元.类型 === "三维文字") 访问(元.位置);
  }
  半径 = m || 1;
}
收集半径();

/* ---------- 相机 ---------- */
function 投影(x, y, z) {
  const cy = Math.cos(相机.yaw), sy = Math.sin(相机.yaw);
  const cp = Math.cos(相机.pitch), sp = Math.sin(相机.pitch);
  const xr = x * cy - y * sy;
  const yr = x * sy + y * cy;
  const zf = 1.0;
  const 深度 = yr * cp + z * zf * sp;
  const 距离 = 相机.距离 * 半径;
  const k = 深度 > -距离 * .85 ? 距离 / (距离 + 深度) : 4;
  const scale = Math.min(W, H) * .38 / 半径 * 相机.缩放;
  return {
    x: W / 2 + xr * scale * k,
    y: H / 2 - (yr * sp - z * zf * cp) * scale * k,
    深度
  };
}
function 屏幕(p) { return 投影(p[0], p[1], p[2]); }

/* ---------- 图元 ---------- */
function 绘制三角面片(元) {
  const 顶点 = 元.顶点 || [], 索引 = 元.索引 || [];
  if (!顶点.length || !索引.length) return;
  const 原色 = 色(元.样式 && 元.样式.色, 取色("--accent"));
  const 基色 = document.documentElement.dataset.theme === "light" ? 提亮(原色, .62) : 原色;
  const 描边 = 元.样式 && 元.样式.描边;
  const 光 = (() => { const v = [-0.4, -0.65, 0.65], n = Math.hypot(v[0], v[1], v[2]); return v.map(a => a / n); })();
  const 面 = [];
  for (const tri of 索引) {
    const p0 = 顶点[tri[0]], p1 = 顶点[tri[1]], p2 = 顶点[tri[2]];
    const ux = p1[0] - p0[0], uy = p1[1] - p0[1], uz = p1[2] - p0[2];
    const vx = p2[0] - p0[0], vy = p2[1] - p0[1], vz = p2[2] - p0[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
    const 亮度 = .52 + .48 * Math.abs(nx * 光[0] + ny * 光[1] + nz * 光[2]);
    const A = 屏幕(p0), B = 屏幕(p1), C = 屏幕(p2);
    面.push({ A, B, C, 深度: (A.深度 + B.深度 + C.深度) / 3, 色: 调亮度(基色, 亮度) });
  }
  面.sort((a, b) => b.深度 - a.深度);   // 远的先画
  ctx.save();
  for (const f of 面) {
    ctx.beginPath();
    ctx.moveTo(f.A.x, f.A.y); ctx.lineTo(f.B.x, f.B.y); ctx.lineTo(f.C.x, f.C.y);
    ctx.closePath();
    ctx.fillStyle = f.色; ctx.fill();
    if (描边) { ctx.strokeStyle = "rgba(235,245,255,.06)"; ctx.lineWidth = .35; ctx.stroke(); }
  }
  ctx.restore();
}
function 绘制三维曲线(元) {
  const pts = 元.数据 || [];
  if (pts.length < 2) return;
  const st = 元.样式 || {};
  ctx.save();
  ctx.beginPath();
  for (let i = 0; i < pts.length; i++) {
    const P = 屏幕(pts[i]);
    i ? ctx.lineTo(P.x, P.y) : ctx.moveTo(P.x, P.y);
  }
  ctx.strokeStyle = 色(st.色, 取色("--accent"));
  ctx.lineWidth = st.宽 || 2;
  if (st.虚线) ctx.setLineDash(Array.isArray(st.虚线) ? st.虚线 : [5, 5]);
  ctx.lineJoin = "round"; ctx.lineCap = "round";
  ctx.stroke(); ctx.restore();
}
function 绘制三维箭头(元) {
  const a = 屏幕(元.起点), b = 屏幕(元.终点);
  const st = 元.样式 || {};
  arrow(ctx, [a.x, a.y], [b.x, b.y], 色(st.色, 取色("--grad")), st.宽 || 2, st.头 || 9);
}
function 绘制三维散点(元) {
  for (const p of 元.点 || []) {
    const P = 屏幕(p.位置);
    const c = 色(p.色 || (元.样式 && 元.样式.色), 取色("--accent"));
    dot(ctx, [P.x, P.y], p.半径 || 4.5, c, 取色("--halo", "#080c12"));
    if (p.标签) txt(ctx, p.标签, P.x + 9, P.y - 9, 色("ink", "#e9f0f8"), 12, "left", 700);
  }
}
function 绘制三维文字(元) {
  const P = 屏幕(元.位置);
  const st = 元.样式 || {};
  txt(ctx, String(元.内容 || ""), P.x, P.y, 色(st.色, 取色("--ink")), st.大小 || 12, st.对齐 || "left", st.粗 || 600);
}
const 图元表 = {
  三角面片: 绘制三角面片, 三维曲线: 绘制三维曲线, 三维箭头: 绘制三维箭头,
  三维散点: 绘制三维散点, 三维文字: 绘制三维文字
};

function 绘制() {
  const r = 公共画布(cv, ctx, (vm.canvas && vm.canvas.高 || 620) / (vm.canvas && vm.canvas.宽 || 900));
  W = r[0]; H = r[1]; dpr = r[2];
  ctx.clearRect(0, 0, W, H);
  const 背景 = ctx.createLinearGradient(0, 0, 0, H);
  背景.addColorStop(0, 取色("--panel-2", "#0c141d"));
  背景.addColorStop(1, 取色("--bg", "#080c12"));
  ctx.fillStyle = 背景; ctx.fillRect(0, 0, W, H);
  for (const 元 of vm.图元 || []) {
    if (!图元可见(元)) continue;
    const f = 图元表[元.类型];
    if (!f) { console.warn("未知三维图元", 元.类型); continue; }
    ctx.save(); f(元); ctx.restore();
  }
  txt(ctx, "拖拽旋转 · 滚轮缩放", 18, H - 18, 色("dim", "#6b7c91"), 11.5, "left", 500);
}

/* ---------- 交互 ---------- */
function 绑定交互() {
  绑定拖拽旋转(cv, 相机, 绘制, { 最小仰角: -1.3, 最大仰角: 1.3, 灵敏度X: .008, 灵敏度Y: .006 });
  cv.addEventListener("wheel", e => {
    e.preventDefault();
    相机.缩放 = clamp(相机.缩放 * Math.exp(-e.deltaY * .0012), .35, 6);
    绘制();
  }, { passive: false });
  const reset = $("resetViewBtn");
  if (reset) reset.addEventListener("click", () => {
    相机.yaw = ((vm.相机 && vm.相机.方位角) || 45) * D2R;
    相机.pitch = ((vm.相机 && vm.相机.仰角) || 25) * D2R;
    相机.缩放 = 1;
    绘制();
  });
  绑定窗口缩放(() => 绘制());
  __主题绑定__
}

function 启动() {
  初始化过程(vm.过程 || null, 绘制);
  绘制();
  绑定交互();
}
document.addEventListener("DOMContentLoaded", 启动);
if (document.readyState !== "loading") 启动();
})();
"""

_主题JS = r"""
  const S = { theme: new URLSearchParams(location.search).get("theme") === "light" ? "light" : "dark" };
  应用主题(S, $("themeBtn"));
  清缓存();
  绘制();
  绑定主题($("themeBtn"), S, () => { 清缓存(); 绘制(); });
"""


def 渲染双画布(左视图模型: dict[str, Any], 右视图模型: dict[str, Any],
              过程: dict[str, Any], *, 档位: str = "精致") -> str:
    """一个 HTML，两个 canvas + 右侧可点击讲解；专用于 Burnside 群作用对照。"""
    标题 = "近世代数 · Burnside 引理：平面 D4 vs 立体 A4"
    总步数 = int(过程.get("总步数", 20))
    左步数 = len(左视图模型.get("步骤", []))
    刻度 = 100.0 * 左步数 / max(1, 总步数)
    主体 = f"""
  <main class="伯恩赛德页">
    <section class="画布卡">
      <h2>平面：二面体群 D{max(1, 左步数 // 2)}</h2>
      <div class="画布框"><canvas id="leftCanvas" width="480" height="480" aria-label="平面 D4 着色"></canvas></div>
      <div class="等式">D4：|X/G| = (1/8) Σ |Fix(g)|</div>
    </section>
    <section class="画布卡">
      <h2>立体：正四面体旋转群 ≅ A4</h2>
      <div class="画布框"><canvas id="rightCanvas" width="480" height="480" aria-label="正四面体 A4 着色"></canvas></div>
      <div class="等式">A4：|X/G| = (1/12) Σ |Fix(g)|</div>
    </section>
    <div class="双播放条">
      <button class="btn" id="playBtn" type="button">▶ 播放</button>
      <div class="range-wrap">
        <input type="range" id="progress" min="0" max="1" step="0.001" value="0">
        <i class="tick" style="left:{刻度:.4f}%"></i>
        <span class="tick-label" style="left:{刻度:.4f}%">左 {左步数} 步 / 右 {总步数 - 左步数} 步</span>
      </div>
      <output id="progressOut">第 0 / {总步数} 步</output>
    </div>
    <aside class="讲解侧栏">
      <section class="讲解卡">
        <h2>Burnside 引理</h2>
        <div class="公式">|X/G| = (1/|G|) Σ<sub>g∈G</sub> |Fix(g)|</div>
        <p>顶点用 k 种颜色着色；固定 g 的着色数 = k<sup>g 的循环数</sup>。</p>
      </section>
      <section class="讲解卡">
        <h2>参数</h2>
        <div class="参数行">
          <label for="kRange">颜色数 k</label>
          <input id="kRange" type="range" min="2" max="4" step="1" value="2">
          <output id="kOut">2</output>
        </div>
        <p id="kHint">当前：2 种颜色，参考着色为 1,2,1,2。</p>
      </section>
      <section class="讲解卡">
        <h2>平面 D4 的 8 个元素</h2>
        <div id="leftSteps" class="步骤网格"></div>
      </section>
      <section class="讲解卡">
        <h2>立体 A4 的 12 个旋转</h2>
        <div id="rightSteps" class="步骤网格"></div>
      </section>
      <section class="讲解卡 当前讲解" id="stepInfo">
        <h2>当前步骤</h2>
        <p>点击右侧任一步，或拖动播放条。</p>
      </section>
      <section class="讲解卡">
        <h2>Burnside 求和</h2>
        <div id="burnsideInfo" class="求和"></div>
      </section>
    </aside>
  </main>"""
    return 页面骨架(
        标题=标题,
        眉标="近世代数 · 群作用",
        主标题HTML=标题,
        副标题="D4 与 A4 都作用在 4 个顶点上；右侧点击每个群元素，观察着色被怎样置换，并用 Burnside 求和。",
        顶部动作=(
            '<a class="nav-btn" href="../项目导览.html">项目导览 →</a>'
            '<button class="theme-btn 主题按钮" id="themeBtn" type="button">☀ 亮色</button>'
        ),
        主体HTML=主体,
        附加CSS=_双画布CSS,
        脚本=_双画布JS,
        场景={"左": 左视图模型, "右": 右视图模型, "过程": 过程},
        档位=档位,
        页脚="由「看见变换智能体」渲染：Burnside 引理 · 平面 D4 / 立体 A4。",
    )


_双画布CSS = r"""
.伯恩赛德页{display:grid;grid-template-columns:480px 480px 380px;gap:18px;justify-content:center;align-items:start;margin:16px auto 0}
.画布卡{min-width:0;border:1px solid var(--line);border-radius:16px;padding:12px;background:linear-gradient(180deg,var(--panel),var(--panel-2));box-shadow:var(--shadow)}
.画布卡 h2{margin:2px 4px 10px;font-size:15px;color:var(--ink);font-weight:600}
.画布框{width:480px;max-width:100%;border-radius:12px;overflow:hidden;background:var(--panel-2)}
#leftCanvas,#rightCanvas{display:block;width:480px;height:480px;max-width:100%;touch-action:none;cursor:grab}
.等式{margin:10px 4px 2px;color:var(--muted);font-size:13px;text-align:center;font-family:"Cambria Math","STIX Two Math",serif}
.双播放条{grid-column:1/3;display:flex;align-items:center;gap:14px;padding:12px 14px;border:1px solid var(--line);border-radius:14px;background:rgba(148,163,184,.05)}
.range-wrap{position:relative;flex:1;min-width:180px;display:flex;align-items:center;padding:8px 0 18px}
.range-wrap input[type=range]{width:100%}
.tick{position:absolute;top:0;width:2px;height:24px;background:var(--accent);border-radius:2px;transform:translateX(-1px)}
.tick-label{position:absolute;bottom:0;transform:translateX(-50%);font-size:10.5px;color:var(--dim);white-space:nowrap}
#progressOut{min-width:104px;text-align:right;color:var(--ink);font-variant-numeric:tabular-nums;font-size:12.5px}
.讲解侧栏{grid-column:3;grid-row:1/span 2;display:grid;gap:12px;min-width:0}
.讲解卡{border:1px solid var(--line);border-radius:14px;padding:13px 14px;background:linear-gradient(180deg,var(--panel),var(--panel-2))}
.讲解卡 h2{margin:0 0 9px;font-size:13.5px;color:var(--accent);font-weight:600;letter-spacing:.03em}
.讲解卡 p{margin:6px 0 0;color:var(--muted);font-size:12.3px;line-height:1.65}
.公式{color:var(--ink);font-family:"Cambria Math","STIX Two Math",serif;font-size:13.5px;line-height:1.8;background:rgba(0,0,0,.14);border:1px solid var(--line);border-radius:9px;padding:8px 10px}
.参数行{display:grid;grid-template-columns:62px 1fr 24px;gap:9px;align-items:center;color:var(--muted);font-size:12.5px}
.参数行 input[type=range]{width:100%}
.参数行 output{color:var(--ink);text-align:right;font-variant-numeric:tabular-nums}
.步骤网格{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px}
.步骤按钮{border:1px solid var(--line);background:rgba(148,163,184,.05);color:var(--muted);border-radius:7px;padding:5px 3px;font-size:11px;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.步骤按钮:hover{color:var(--ink);border-color:var(--accent)}
.步骤按钮.active{color:#111;background:var(--accent);border-color:var(--accent);font-weight:700}
.当前讲解 p{margin:6px 0 0;line-height:1.8}
.当前讲解 b{color:var(--ink)}
.当前讲解 .fix{color:var(--accent);font-family:"Cambria Math","STIX Two Math",serif}
.求和 p{margin:5px 0 0;color:var(--muted);font-size:12.2px;line-height:1.7}
.求和 b{color:var(--ink)}
@media(max-width:1400px){.伯恩赛德页{grid-template-columns:480px 480px;justify-content:center}.讲解侧栏{grid-column:1/3;grid-row:auto;grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:1060px){.伯恩赛德页{grid-template-columns:1fr}.画布卡{justify-self:center}.双播放条{grid-column:1}.讲解侧栏{grid-column:1;grid-template-columns:1fr}}
"""

_双画布JS = r"""
(function(){
"use strict";
const SCENE = JSON.parse(document.getElementById("scene-data").textContent);
const L = SCENE.左, R = SCENE.右;
const Lsteps = L.步骤 || [], Rsteps = R.步骤 || [];
const total = Math.max(1, Number(SCENE.过程.总步数) || (Lsteps.length + Rsteps.length));
const LT = Lsteps.length;
const lc = document.getElementById("leftCanvas"), lctx = lc.getContext("2d");
const rc = document.getElementById("rightCanvas"), rctx = rc.getContext("2d");
const btn = document.getElementById("playBtn"), bar = document.getElementById("progress"), out = document.getElementById("progressOut");
const kRange = document.getElementById("kRange"), kOut = document.getElementById("kOut");
const stepInfo = document.getElementById("stepInfo"), burnsideInfo = document.getElementById("burnsideInfo");
const PALETTE = ["#59e3ff", "#49e0c2", "#c400ff", "#8fc7ff"];
let step = 0, progress = 0, playing = false, raf = 0, last = 0, k = 2;
const cam = { yaw: 0.65, pitch: 0.38, zoom: 1.18 };
const R3 = Math.max(...R.顶点.map(v => Math.hypot(v[0], v[1], v[2]))) || 1.6;
let 颜色缓存 = {};
function 色(名, 默认) {
  const map = {bg:"--bg", halo:"--halo", ink:"--ink", muted:"--muted", dim:"--dim", accent:"--accent", grad:"--grad", x1:"--x1", x2:"--x2", ok:"--ok", bad:"--bad"};
  const key = map[名] || "--ink";
  if (!颜色缓存[key]) 颜色缓存[key] = getComputedStyle(document.documentElement).getPropertyValue(key).trim() || 默认 || "#e9f0f8";
  return 颜色缓存[key];
}
function 颜色(i) { return PALETTE[i % Math.max(1, k)]; }
function 参考色() { return Array.from({length: 4}, (_, i) => i % k); }
function 像色(perm) {
  const ref = 参考色();
  if (!perm) return ref;
  const out = [...ref];
  perm.forEach((j, i) => { out[j] = ref[i]; });
  return out;
}
function 循环文本(cycles) { return (cycles || []).map(c => "(" + c.join(" ") + ")").join(" "); }
function 清理(ctx) { ctx.clearRect(0, 0, 480, 480); ctx.fillStyle = 色("bg", "#080c12"); ctx.fillRect(0, 0, 480, 480); }
function 点(ctx, P, r, c) { dot(ctx, P, r, c, 色("halo", "#080c12")); }

function 画左() {
  清理(lctx);
  const active = step <= LT;
  lctx.save();
  if (!active) lctx.globalAlpha = .35;
  const vs = L.顶点 || [], n = vs.length, cx = 240, cy = 240, scale = 128;
  const toS = p => [cx + p[0] * scale, cy - p[1] * scale];
  lctx.strokeStyle = 色("muted"); lctx.lineWidth = 1.5;
  lctx.beginPath();
  for (let i = 0; i <= n; i++) {
    const P = toS(vs[i % n]);
    i ? lctx.lineTo(P[0], P[1]) : lctx.moveTo(P[0], P[1]);
  }
  lctx.stroke();
  const lstep = Math.min(step, LT);
  const perm = lstep > 0 ? Lsteps[lstep - 1]["置换"] : null;
  const colors = 像色(perm);
  for (let i = 0; i < n; i++) {
    const P = toS(vs[i]);
    点(lctx, P, 10, 颜色(colors[i]));
    txt(lctx, String(i + 1), P[0] + 13, P[1] - 13, 色("ink"), 12, "left", 700);
  }
  txt(lctx, lstep > 0 ? `第 ${lstep}/${LT} 步：${Lsteps[lstep - 1]["元素"]}` : `参考着色（k=${k}）`,
      14, 20, 色("ink"), 11.5, "left", 600);
  txt(lctx, "顶点着色 · 颜色按循环置换", 14, 464, 色("dim"), 11, "left", 500);
  lctx.restore();
}

function 画右() {
  清理(rctx);
  const active = step > LT;
  rctx.save();
  if (!active) rctx.globalAlpha = .35;
  const 视角 = { yaw: cam.yaw, pitch: cam.pitch, zF: .72 };
  const c = 三维相机(480, 480, 视角, [[-R3, R3], [-R3, R3], [-R3, R3]], { 边距: [92, 92] });
  const proj = p => {
    const q = 三维投影(p[0], p[1], p[2], c);
    return [240 + (q[0] - 240) * cam.zoom, 240 + (q[1] - 240) * cam.zoom];
  };
  const faces = (R.面 || []).map(f => {
    const pts = f.map(j => R.顶点[j]);
    const ctr = [0,1,2].map(kk => (pts[0][kk] + pts[1][kk] + pts[2][kk]) / 3);
    return { pts, depth: 三维深度(ctr[0], ctr[1], ctr[2], c) };
  }).sort((a, b) => b.depth - a.depth);
  for (const f of faces) {
    const P = f.pts.map(proj);
    rctx.beginPath(); rctx.moveTo(P[0][0], P[0][1]);
    rctx.lineTo(P[1][0], P[1][1]); rctx.lineTo(P[2][0], P[2][1]); rctx.closePath();
    rctx.globalAlpha = (active ? 1 : .35) * .18; rctx.fillStyle = 色("muted"); rctx.fill();
    rctx.globalAlpha = active ? 1 : .35; rctx.strokeStyle = 色("muted"); rctx.lineWidth = 1; rctx.stroke();
  }
  rctx.globalAlpha = active ? 1 : .35;
  for (const [a, b] of (R.棱 || [])) {
    const A = proj(R.顶点[a]), B = proj(R.顶点[b]);
    rctx.beginPath(); rctx.moveTo(A[0], A[1]); rctx.lineTo(B[0], B[1]);
    rctx.strokeStyle = 色("muted"); rctx.lineWidth = .9; rctx.stroke();
  }
  const rstep = Math.max(0, step - LT);
  const perm = rstep > 0 ? Rsteps[rstep - 1]["置换"] : null;
  const colors = 像色(perm);
  for (let i = 0; i < R.顶点.length; i++) {
    const P = proj(R.顶点[i]);
    点(rctx, P, 10, 颜色(colors[i]));
    txt(rctx, "ABCD"[i], P[0] + 13, P[1] - 13, 色("ink"), 12, "left", 700);
  }
  txt(rctx, rstep > 0 ? `第 ${rstep}/${Rsteps.length} 步：${Rsteps[rstep - 1]["标签"]}` : `参考着色（k=${k}）`,
      14, 20, 色("ink"), 11.5, "left", 600);
  txt(rctx, "拖拽旋转 · 滚轮缩放", 14, 464, 色("dim"), 11, "left", 500);
  rctx.restore();
}

function 画() { 画左(); 画右(); }

function 更新步骤按钮() {
  document.querySelectorAll("#leftSteps .步骤按钮").forEach((b, i) => b.classList.toggle("active", step === i + 1));
  document.querySelectorAll("#rightSteps .步骤按钮").forEach((b, i) => b.classList.toggle("active", step === LT + i + 1));
}
function 更新信息() {
  const isLeft = step > 0 && step <= LT;
  const isRight = step > LT;
  if (!step) {
    stepInfo.innerHTML = '<h2>当前步骤</h2><p>点击右侧任一步，或拖动播放条。每一步展示一个群元素作用在参考着色上的像。</p>';
  } else {
    const g = isLeft ? Lsteps[step - 1] : Rsteps[step - LT - 1];
    const label = isLeft ? g["元素"] : g["标签"];
    const fix = Math.pow(k, g["循环数"]);
    stepInfo.innerHTML = `<h2>当前步骤</h2><p><b>${isLeft ? "D4" : "A4"} · ${label}</b></p>` +
      `<p>置换：${循环文本(g["循环"])}</p>` +
      `<p class="fix">|Fix(g)| = k<sup>${g["循环数"]}</sup> = ${k}<sup>${g["循环数"]}</sup> = ${fix}</p>` +
      `<p>画布显示参考着色在 g 下的像；固定着色数按循环数计算。</p>`;
  }
  function 求和(steps, order) {
    return steps.reduce((s, g) => s + Math.pow(k, g["循环数"]), 0);
  }
  const d4 = 求和(Lsteps, 8), a4 = 求和(Rsteps, 12);
  burnsideInfo.innerHTML =
    `<p><b>D4：</b>Σ|Fix| = ${d4}，|X/G| = ${d4} / 8 = <b>${(d4 / 8).toFixed(3)}</b></p>` +
    `<p><b>A4：</b>Σ|Fix| = ${a4}，|X/G| = ${a4} / 12 = <b>${(a4 / 12).toFixed(3)}</b></p>` +
    `<p>当前 k=${k}：D4 有 ${(d4 / 8).toFixed(3)} 类着色，A4 有 ${(a4 / 12).toFixed(3)} 类着色。</p>`;
  kOut.textContent = String(k);
  document.getElementById("kHint").textContent = `当前：${k} 种颜色，参考着色为 ${参考色().join(",")}。`;
  bar.value = String(progress);
  out.textContent = `第 ${step} / ${total} 步`;
  btn.textContent = playing ? "❚❚ 暂停" : "▶ 播放";
  更新步骤按钮();
}
function 设置步骤(s) {
  step = Math.max(0, Math.min(total, s));
  progress = total ? step / total : 0;
  画(); 更新信息();
}
function 设置进度(p) {
  progress = Math.max(0, Math.min(1, p));
  step = Math.min(total, Math.floor(progress * total + 1e-9));
  画(); 更新信息();
}
function 帧(ts) {
  if (!playing) return;
  if (!last) last = ts;
  const dt = Math.min(.08, (ts - last) / 1000);
  last = ts;
  progress = Math.min(1, progress + dt / (total * .6));
  step = Math.min(total, Math.floor(progress * total + 1e-9));
  画(); 更新信息();
  if (progress >= 1) { playing = false; 更新信息(); return; }
  raf = requestAnimationFrame(帧);
}
function 播放() {
  if (playing) return;
  if (progress >= 1) { progress = 0; step = 0; }
  playing = true; last = 0; 更新信息();
  raf = requestAnimationFrame(帧);
}
function 暂停() {
  playing = false;
  if (raf) { cancelAnimationFrame(raf); raf = 0; }
  更新信息();
}
function 建步骤按钮() {
  const boxL = document.getElementById("leftSteps"), boxR = document.getElementById("rightSteps");
  Lsteps.forEach((g, i) => {
    const b = document.createElement("button");
    b.className = "步骤按钮"; b.type = "button"; b.textContent = g["元素"] || String(i + 1);
    b.title = `D4 · ${g["元素"]}`;
    b.addEventListener("click", () => 设置步骤(i + 1));
    boxL.appendChild(b);
  });
  Rsteps.forEach((g, i) => {
    const b = document.createElement("button");
    b.className = "步骤按钮"; b.type = "button"; b.textContent = String(i + 1);
    b.title = `A4 · ${g["标签"]}`;
    b.addEventListener("click", () => 设置步骤(LT + i + 1));
    boxR.appendChild(b);
  });
}
btn.addEventListener("click", () => playing ? 暂停() : 播放());
bar.addEventListener("input", () => 设置进度(Number(bar.value)));
kRange.addEventListener("input", () => { k = Number(kRange.value); 画(); 更新信息(); });
document.addEventListener("keydown", e => {
  if (e.code === "Space" && !(e.target instanceof HTMLInputElement)) {
    e.preventDefault(); playing ? 暂停() : 播放();
  }
});
rc.addEventListener("pointerdown", e => { rc._drag = {x:e.clientX, y:e.clientY}; rc.setPointerCapture && rc.setPointerCapture(e.pointerId); e.preventDefault(); });
rc.addEventListener("pointermove", e => {
  if (!rc._drag) return;
  cam.yaw += (e.clientX - rc._drag.x) * .008;
  cam.pitch = clamp(cam.pitch + (e.clientY - rc._drag.y) * .006, -1.2, 1.2);
  rc._drag = {x:e.clientX, y:e.clientY}; 画();
});
const end = () => { rc._drag = null; };
rc.addEventListener("pointerup", end); rc.addEventListener("pointercancel", end);
rc.addEventListener("wheel", e => { e.preventDefault(); cam.zoom = clamp(cam.zoom * Math.exp(-e.deltaY * .0012), .55, 2.2); 画(); }, {passive:false});
const S = { theme: new URLSearchParams(location.search).get("theme") === "light" ? "light" : "dark" };
应用主题(S, document.getElementById("themeBtn"));
颜色缓存 = {};
绑定主题(document.getElementById("themeBtn"), S, () => { 颜色缓存 = {}; 画(); });
建步骤按钮();
画(); 更新信息();
})();
"""




def 渲染三维(vm: dict[str, Any], *, 档位: str = "精致") -> str:
    """把三维视图模型渲染成单文件 HTML。"""
    错误 = 校验三维视图模型(vm)
    if 错误:
        raise ValueError("三维视图模型不合法：" + "；".join(错误))
    宽 = int(vm.get("canvas", {}).get("宽", 900))
    高 = int(vm.get("canvas", {}).get("高", 620))
    标题 = str(vm.get("title", "三维图形"))
    副标题 = str(vm.get("副标题", "拖拽旋转 · 滚轮缩放"))
    场景模型 = vm if 档位 != "简略" else {k: v for k, v in vm.items() if k not in ("面板", "说明")}
    面板 = 面板HTML(vm) if 档位 != "简略" else ""
    aside = f'<aside class="panel">{面板}</aside>' if 面板 else ""
    过程 = 过程控件HTML(vm.get("过程"))
    顶部 = '<a class="nav-btn" href="../项目导览.html">项目导览 →</a>'
    if 档位 != "简略":
        顶部 += '<button class="theme-btn 主题按钮" id="themeBtn" type="button">☀ 亮色</button>'
    主体 = f"""
  <main class="app">
    <div class="left-col">
      <section class="card stage">
        <div class="stagebar">
          <div class="stage-title">通用三维视图</div>
        </div>
        <div class="canvas-wrap"><canvas id="view3d" width="{宽}" height="{高}" aria-label="{_html.escape(标题)}"></canvas></div>
        {过程}
        <div class="caption">{_html.escape(副标题)}</div>
      </section>
    </div>
    {aside}
  </main>"""
    return 页面骨架(
        标题=标题,
        眉标="看见变换智能体 · 通用三维引擎",
        主标题HTML=_html.escape(标题),
        副标题=副标题,
        顶部动作=顶部,
        主体HTML=主体,
        附加CSS=f"#view3d{{aspect-ratio:{宽}/{高};cursor:grab}}",
        脚本=_引擎JS.replace("__主题绑定__", _主题JS if 档位 != "简略" else ""),
        场景=场景模型,
        档位=档位,
        页脚="由「看见变换智能体」通用三维引擎渲染：场景 → 三角面片 / 曲线 / 箭头 → 画家算法。",
    )
