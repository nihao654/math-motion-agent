"""通用二维绘制引擎：只认识视图模型里的图元，不认识任何具体数学对象。

使用者新增一张二维图时：
    写一份视图模型（或写一个 ≤80 行的适配函数） → 本引擎自动绘制
不再需要新建 渲染_XXX.py。
"""
from __future__ import annotations

import html as _html
from typing import Any

from 渲染_公共 import 页面骨架, 过程控件HTML
from 视图模型 import 校验视图模型


_引擎JS = r"""
(function(){
"use strict";
const SCENE = JSON.parse(document.getElementById("scene-data").textContent);
const vm = SCENE;
const cv = document.getElementById("view2d"), ctx = cv.getContext("2d");
let W = 900, H = 560, dpr = 1;
const 视图 = { 缩放: 1, 平移x: 0, 平移y: 0 };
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
    dim: "--dim", ok: "--ok", bad: "--bad", line: "--line", halo: "--halo",
    region: "--accent", level: "--muted", path: "--accent", point: "--accent"
  };
  return 取色(映射[名] || "--accent", 默认);
}
function 清缓存() { 颜色缓存 = {}; }
function 样式(元) { return 元.样式 || {}; }
function 线宽(元, 默认) { const w = 样式(元).宽; return typeof w === "number" ? w : 默认; }
function 透明度(元, 默认) { const a = 样式(元).透明度; return typeof a === "number" ? a : 默认; }
function 设虚线(元) {
  const d = 样式(元).虚线;
  ctx.setLineDash(d ? (Array.isArray(d) ? d : [5, 5]) : []);
}

/* ---------- 坐标映射 ---------- */
let 映射 = { sx: 1, sy: 1, cx: 0, cy: 0, xMid: 0, yMid: 0 };
function 建立映射() {
  const 坐标 = vm.坐标 || {};
  const xr = 坐标.x || [-1, 1], yr = 坐标.y || [-1, 1];
  const 左 = 62, 右 = 34, 上 = 34, 下 = 50;
  const 可用W = Math.max(50, W - 左 - 右);
  const 可用H = Math.max(50, H - 上 - 下);
  let sx = 可用W / (xr[1] - xr[0]);
  let sy = 可用H / (yr[1] - yr[0]);
  if (坐标.等比例 !== false) { const s = Math.min(sx, sy); sx = sy = s; }
  sx *= 视图.缩放; sy *= 视图.缩放;
  映射 = {
    sx, sy,
    cx: 左 + 可用W / 2 + 视图.平移x,
    cy: 上 + 可用H / 2 + 视图.平移y,
    xMid: (xr[0] + xr[1]) / 2,
    yMid: (yr[0] + yr[1]) / 2
  };
}
function x2px(x) { return 映射.cx + (x - 映射.xMid) * 映射.sx; }
function y2px(y) { return 映射.cy - (y - 映射.yMid) * 映射.sy; }

/* ---------- 网格与坐标轴 ---------- */
function 步长(a, b) {
  const span = Math.abs(b - a) || 1;
  const raw = span / 8;
  const p = Math.pow(10, Math.floor(Math.log10(raw)));
  const n = raw / p;
  return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * p;
}
function 画网格() {
  const 坐标 = vm.坐标 || {};
  const 网格 = 坐标.网格 || {};
  if (网格.主 === false) return;
  const xr = 坐标.x || [-1, 1], yr = 坐标.y || [-1, 1];
  const step = 步长(xr[0], xr[1]);
  ctx.save();
  ctx.strokeStyle = 色("line", "rgba(148,163,184,.16)");
  ctx.lineWidth = .8;
  for (let x = Math.ceil(xr[0] / step) * step; x <= xr[1] + 1e-9; x += step) {
    ctx.beginPath(); ctx.moveTo(x2px(x), y2px(yr[0])); ctx.lineTo(x2px(x), y2px(yr[1])); ctx.stroke();
  }
  for (let y = Math.ceil(yr[0] / step) * step; y <= yr[1] + 1e-9; y += step) {
    ctx.beginPath(); ctx.moveTo(x2px(xr[0]), y2px(y)); ctx.lineTo(x2px(xr[1]), y2px(y)); ctx.stroke();
  }
  if (网格.次) {
    ctx.globalAlpha = .45;
    const half = step / 2;
    for (let x = Math.ceil(xr[0] / half) * half; x <= xr[1] + 1e-9; x += half) {
      if (Math.abs(x / step - Math.round(x / step)) < 1e-9) continue;
      ctx.beginPath(); ctx.moveTo(x2px(x), y2px(yr[0])); ctx.lineTo(x2px(x), y2px(yr[1])); ctx.stroke();
    }
    for (let y = Math.ceil(yr[0] / half) * half; y <= yr[1] + 1e-9; y += half) {
      if (Math.abs(y / step - Math.round(y / step)) < 1e-9) continue;
      ctx.beginPath(); ctx.moveTo(x2px(xr[0]), y2px(y)); ctx.lineTo(x2px(xr[1]), y2px(y)); ctx.stroke();
    }
  }
  ctx.restore();
}
function 画坐标轴() {
  const 坐标 = vm.坐标 || {};
  const xr = 坐标.x || [-1, 1], yr = 坐标.y || [-1, 1];
  const step = 步长(xr[0], xr[1]);
  ctx.save();
  ctx.strokeStyle = 取色("--muted", "#93a4b8");
  ctx.lineWidth = 1.2;
  if (yr[0] <= 0 && 0 <= yr[1]) {
    ctx.beginPath(); ctx.moveTo(x2px(xr[0]), y2px(0)); ctx.lineTo(x2px(xr[1]), y2px(0)); ctx.stroke();
  }
  if (xr[0] <= 0 && 0 <= xr[1]) {
    ctx.beginPath(); ctx.moveTo(x2px(0), y2px(yr[0])); ctx.lineTo(x2px(0), y2px(yr[1])); ctx.stroke();
  }
  ctx.fillStyle = 色("dim", "#6b7c91");
  ctx.font = '11px "Noto Sans SC",sans-serif';
  ctx.textAlign = "center";
  if (yr[0] <= 0 && 0 <= yr[1]) {
    for (let x = Math.ceil(xr[0] / step) * step; x <= xr[1] + 1e-9; x += step) {
      if (Math.abs(x) < 1e-9) continue;
      ctx.fillText(String(+x.toFixed(6)), x2px(x), y2px(0) + 16);
    }
  }
  ctx.textAlign = "right";
  if (xr[0] <= 0 && 0 <= xr[1]) {
    for (let y = Math.ceil(yr[0] / step) * step; y <= yr[1] + 1e-9; y += step) {
      if (Math.abs(y) < 1e-9) continue;
      ctx.fillText(String(+y.toFixed(6)), x2px(0) - 6, y2px(y) + 4);
    }
  }
  ctx.restore();
}

/* ---------- 图元 ---------- */
function 绘制曲线(元) {
  let pts = 元.数据 || [];
  if (元.渐进) {
    const a = 元.出现 || { 起: 0, 止: 1 };
    const 起 = typeof a.起 === "number" ? a.起 : 0;
    const 止 = typeof a.止 === "number" ? a.止 : 1;
    const ratio = clamp((过程状态.进度 - 起) / Math.max(1e-9, 止 - 起), 0, 1);
    pts = 裁剪折线(pts, ratio);
  }
  if (pts.length < 2) return;
  ctx.save();
  ctx.beginPath();
  for (let i = 0; i < pts.length; i++) {
    const P = [x2px(pts[i][0]), y2px(pts[i][1])];
    i ? ctx.lineTo(P[0], P[1]) : ctx.moveTo(P[0], P[1]);
  }
  const st = 样式(元);
  if (st.填充) { ctx.fillStyle = 色(st.填充, "rgba(89,227,255,.10)"); ctx.fill(); }
  ctx.globalAlpha = 透明度(元, 1);
  ctx.strokeStyle = 色(st.色, 取色("--accent"));
  ctx.lineWidth = 线宽(元, 2);
  ctx.lineJoin = "round"; ctx.lineCap = "round";
  设虚线(元); ctx.stroke(); ctx.restore();
}
function 绘制等高线(元) {
  for (const 层 of 元.层级 || []) {
    if (!层.点 || 层.点.length < 2) continue;
    ctx.save();
    ctx.beginPath();
    for (let i = 0; i < 层.点.length; i++) {
      const P = [x2px(层.点[i][0]), y2px(层.点[i][1])];
      i ? ctx.lineTo(P[0], P[1]) : ctx.moveTo(P[0], P[1]);
    }
    ctx.globalAlpha = typeof 层.透明度 === "number" ? 层.透明度 : 透明度(元, 1);
    ctx.strokeStyle = 色(层.色 || 样式(元).色, 取色("--muted"));
    ctx.lineWidth = typeof 层.宽 === "number" ? 层.宽 : 线宽(元, 1.2);
    const 虚 = 层.虚线 !== undefined ? 层.虚线 : 样式(元).虚线;
    ctx.setLineDash(虚 ? (Array.isArray(虚) ? 虚 : [5, 5]) : []);
    ctx.stroke();
    if (层.标签) {
      const p = 层.标签位置 || 层.点[Math.floor(层.点.length * .25)];
      txt(ctx, 层.标签, x2px(p[0]) + 6, y2px(p[1]) - 8, 色(层.色 || 样式(元).色, 取色("--muted")), 11, "left", 600);
    }
    ctx.restore();
  }
}
function 绘制散点(元) {
  for (const p of 元.点 || []) {
    const x = x2px(p.x), y = y2px(p.y);
    const r = typeof p.半径 === "number" ? p.半径 : 5;
    const c = 色(p.色 || 样式(元).色, 取色("--accent"));
    dot(ctx, [x, y], r, c, 取色("--halo", "#080c12"));
    if (p.标签) txt(ctx, p.标签, x + 10, y - 10, 色("ink", "#e9f0f8"), 12.5, "left", 700);
  }
}
function 绘制箭头(元) {
  const a = 元.起点, b = 元.终点;
  if (!a || !b) return;
  const st = 样式(元);
  arrow(ctx, [x2px(a[0]), y2px(a[1])], [x2px(b[0]), y2px(b[1])],
    色(st.色, 取色("--grad")), 线宽(元, 1.8), st.头 || 9);
}
function 绘制直角标记(元) {
  const v = 元.顶点, u = 元.边1, w = 元.边2;
  if (!v || !u || !w) return;
  const P = [x2px(v[0]), y2px(v[1])];
  const eps = 1e-4;
  function 屏幕方向(d) {
    const Q = [x2px(v[0] + d[0] * eps), y2px(v[1] + d[1] * eps)];
    const dx = Q[0] - P[0], dy = Q[1] - P[1];
    const n = Math.hypot(dx, dy) || 1;
    return [dx / n, dy / n];
  }
  drawRight(ctx, P, 屏幕方向(u), 屏幕方向(w), 色(样式(元).色, 取色("--muted")));
}
function 绘制多边形(元) {
  const pts = 元.顶点 || [];
  if (pts.length < 3) return;
  const st = 样式(元);
  ctx.save();
  ctx.beginPath();
  for (let i = 0; i < pts.length; i++) {
    const P = [x2px(pts[i][0]), y2px(pts[i][1])];
    i ? ctx.lineTo(P[0], P[1]) : ctx.moveTo(P[0], P[1]);
  }
  if (st.闭合 !== false) ctx.closePath();
  if (st.填充) { ctx.fillStyle = 色(st.填充, "rgba(89,227,255,.12)"); ctx.fill(); }
  if (st.描边 !== false) {
    ctx.globalAlpha = 透明度(元, 1);
    ctx.strokeStyle = 色(st.描边, 取色("--accent"));
    ctx.lineWidth = 线宽(元, 1.5);
    设虚线(元); ctx.stroke();
  }
  ctx.restore();
}
function 绘制文字(元) {
  const p = 元.位置;
  if (!p) return;
  const st = 样式(元);
  ctx.save();
  ctx.globalAlpha = 透明度(元, 1);
  txt(ctx, String(元.内容 || ""), x2px(p[0]), y2px(p[1]),
    色(st.色, 取色("--ink")), st.大小 || 12, st.对齐 || "left", st.粗 || 600);
  ctx.restore();
}
function 绘制色带(元) {
  for (const 条 of 元.带 || []) {
    const pts = 条.点 || [];
    if (pts.length < 3) continue;
    ctx.save();
    ctx.beginPath();
    for (let i = 0; i < pts.length; i++) {
      const P = [x2px(pts[i][0]), y2px(pts[i][1])];
      i ? ctx.lineTo(P[0], P[1]) : ctx.moveTo(P[0], P[1]);
    }
    ctx.closePath();
    ctx.fillStyle = 色(条.色, "rgba(89,227,255,.08)");
    ctx.fill();
    ctx.restore();
  }
}
const 图元表 = {
  曲线: 绘制曲线, 等高线: 绘制等高线, 散点: 绘制散点, 箭头: 绘制箭头,
  直角标记: 绘制直角标记, 多边形: 绘制多边形, 文字标注: 绘制文字,
  色带: 绘制色带, 网格: 画网格, 坐标轴: 画坐标轴
};

/* ---------- 主绘制 ---------- */
function 绘制() {
  const r = 公共画布(cv, ctx, (vm.canvas && vm.canvas.高 || 560) / (vm.canvas && vm.canvas.宽 || 900));
  W = r[0]; H = r[1]; dpr = r[2];
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = 取色("--panel-2", "#0c141d");
  ctx.fillRect(0, 0, W, H);
  建立映射();
  const 坐标 = vm.坐标 || {};
  const 网格 = 坐标.网格 || {};
  if (网格.主 !== false) 画网格();
  if (网格.轴 !== false) 画坐标轴();
  for (const 元 of vm.图元 || []) {
    if (!图元可见(元)) continue;
    const f = 图元表[元.类型];
    if (!f) { console.warn("未知图元", 元.类型); continue; }
    ctx.save(); f(元); ctx.restore();
  }
}

/* ---------- 交互 ---------- */
function 绑定交互() {
  cv.addEventListener("wheel", e => {
    e.preventDefault();
    const f = Math.exp(-e.deltaY * 0.0012);
    视图.缩放 = clamp(视图.缩放 * f, 0.35, 8);
    绘制();
  }, { passive: false });

  let drag = null;
  cv.addEventListener("pointerdown", e => {
    drag = { x: e.clientX, y: e.clientY };
    cv.setPointerCapture && cv.setPointerCapture(e.pointerId);
    cv.style.cursor = "grabbing";
    e.preventDefault();
  });
  cv.addEventListener("pointermove", e => {
    if (!drag) return;
    视图.平移x += e.clientX - drag.x;
    视图.平移y += e.clientY - drag.y;
    drag = { x: e.clientX, y: e.clientY };
    绘制();
  });
  const end = () => { drag = null; cv.style.cursor = "grab"; };
  cv.addEventListener("pointerup", end);
  cv.addEventListener("pointercancel", end);
  cv.addEventListener("dblclick", () => { 视图.缩放 = 1; 视图.平移x = 0; 视图.平移y = 0; 绘制(); });
  const reset = $("resetViewBtn");
  if (reset) reset.addEventListener("click", () => { 视图.缩放 = 1; 视图.平移x = 0; 视图.平移y = 0; 绘制(); });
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


def _面板HTML(vm: dict[str, Any]) -> str:
    parts: list[str] = []
    for 块 in vm.get("面板", []) or []:
        行 = "".join(
            f'<dt>{_html.escape(str(r.get("标签", "")))}</dt>'
            f'<dd>{_html.escape(str(r.get("值", "")))}</dd>'
            for r in (块.get("行") or [])
        )
        parts.append(
            '<section class="card 读数面板">'
            f'<h2>{_html.escape(str(块.get("标题", "读数")))}</h2>'
            f'<dl class="kv">{行}</dl></section>'
        )
    for 说明 in vm.get("说明", []) or []:
        parts.append(
            '<section class="card 说明面板">'
            f'<h2>{_html.escape(str(说明.get("标题", "")))}</h2>'
            f'<p>{_html.escape(str(说明.get("内容", "")))}</p></section>'
        )
    return "\n".join(parts)


def 面板HTML(vm: dict[str, Any]) -> str:
    """通用读数/说明面板 HTML，供二维/三维引擎共用。"""
    return _面板HTML(vm)


def 渲染视图(vm: dict[str, Any], *, 档位: str = "精致") -> str:
    """把视图模型渲染成单文件 HTML。"""
    错误 = 校验视图模型(vm)
    if 错误:
        raise ValueError("视图模型不合法：" + "；".join(错误))
    宽 = int(vm.get("canvas", {}).get("宽", 900))
    高 = int(vm.get("canvas", {}).get("高", 560))
    标题 = str(vm.get("title", "二维图形"))
    副标题 = str(vm.get("副标题", "滚轮缩放 · 拖拽平移 · 双击重置"))
    场景模型 = vm if 档位 != "简略" else {k: v for k, v in vm.items() if k not in ("面板", "说明")}
    面板 = _面板HTML(vm) if 档位 != "简略" else ""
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
          <div class="stage-title">通用二维视图</div>
        </div>
        <div class="canvas-wrap"><canvas id="view2d" width="{宽}" height="{高}" aria-label="{_html.escape(标题)}"></canvas></div>
        {过程}
        <div class="caption">{_html.escape(副标题)}</div>
      </section>
    </div>
    {aside}
  </main>"""
    return 页面骨架(
        标题=标题,
        眉标="看见变换智能体 · 通用二维引擎",
        主标题HTML=_html.escape(标题),
        副标题=副标题,
        顶部动作=顶部,
        主体HTML=主体,
        附加CSS=f"#view2d{{aspect-ratio:{宽}/{高};cursor:grab}}",
        脚本=_引擎JS.replace("__主题绑定__", _主题JS if 档位 != "简略" else ""),
        场景=场景模型,
        档位=档位,
        页脚="由「看见变换智能体」通用二维引擎渲染：场景 → 视图模型 → 图元 → Canvas。",
    )
