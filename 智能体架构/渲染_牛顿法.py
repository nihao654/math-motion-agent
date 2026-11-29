"""牛顿法场景的本地渲染器。

页面把教材 9.2 / 图 9-2 做成可交互对比：
- 椭圆等高线、x⁰、x*；
- 实线牛顿方向 d_N=−Q^{-1}g，一步到 x*；
- 虚线最速下降方向 d_SD=−g，垂直于等高线，不指向 x*；
- 最速下降的锯齿路径；起点在 Q 主轴时的一步特例。

渲染器只读已核验的 Scene JSON，不参与数学判断。
"""
from __future__ import annotations

import html as _html
import json
from typing import Any


def render_newton_html(scene: dict[str, Any]) -> str:
    scene_json = json.dumps(scene, ensure_ascii=False, indent=2).replace("</", "<\\/")
    page_title = _html.escape(scene.get("title", "牛顿法 vs 最速下降"))
    return _模板.replace("__PAGE_TITLE__", page_title).replace("__SCENE_JSON__", scene_json)


_模板 = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__PAGE_TITLE__</title>
<style>
:root, [data-theme="dark"]{
  --bg:#080c12; --panel:#101923; --panel-2:#0c141d;
  --ink:#e9f0f8; --muted:#93a4b8; --dim:#6b7c91; --line:rgba(148,163,184,.16);
  --accent:#59e3ff; --accent-soft:rgba(89,227,255,.12);
  --newton:#59e3ff; --sd:#8fc7ff; --red:#ff6b6b;
  --ok:#49e0c2; --bad:#ff6b6b;
  --halo:#080c12; --shadow:0 30px 70px rgba(0,0,0,.42);
}
[data-theme="light"]{
  --bg:#f7f8fa; --panel:#ffffff; --panel-2:#f1f4f7;
  --ink:#17222e; --muted:#556675; --dim:#8493a3; --line:rgba(23,34,46,.14);
  --accent:#3c5488; --accent-soft:rgba(60,84,136,.10);
  --newton:#007a68; --sd:#3c5488; --red:#b2182b;
  --ok:#007a68; --bad:#b2182b;
  --halo:#f7f8fa; --shadow:0 10px 30px rgba(23,34,46,.07);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  min-height:100vh; color:var(--ink);
  background:
    radial-gradient(1100px 600px at 8% -8%, rgba(89,227,255,.09), transparent 60%),
    radial-gradient(900px 560px at 94% 2%, rgba(196,0,255,.06), transparent 62%),
    var(--bg);
  font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,-apple-system,sans-serif;
  -webkit-font-smoothing:antialiased;
}
[data-theme="light"] body{
  background:
    radial-gradient(1000px 560px at 8% -8%, rgba(60,84,136,.05), transparent 60%),
    radial-gradient(820px 500px at 94% 2%, rgba(0,160,135,.04), transparent 62%),
    var(--bg);
}
body::before{
  content:""; position:fixed; inset:0; pointer-events:none; opacity:.32;
  background-image:radial-gradient(var(--line) .6px, transparent .6px);
  background-size:26px 26px; mask-image:linear-gradient(to bottom, #000, transparent 72%);
}
.wrap{max-width:1460px; margin:0 auto; padding:30px 26px 60px; position:relative}
.top{display:flex; justify-content:space-between; gap:24px; align-items:flex-start; margin-bottom:22px}
.kicker{font-size:12px; letter-spacing:.22em; color:var(--muted); text-transform:uppercase; margin-bottom:10px}
h1{margin:0 0 10px; font-size:clamp(26px,3vw,40px); line-height:1.2;
  font-family:"Noto Serif SC","Songti SC","SimSun",serif; font-weight:700}
h1 em{font-style:normal; color:var(--accent)}
.sub{margin:0; max-width:920px; color:var(--muted); font-size:14.5px; line-height:1.8}
.top-actions{display:flex; gap:9px; flex-wrap:wrap; justify-content:flex-end; align-items:flex-start}
.theme-btn{
  flex:0 0 auto; border:1px solid var(--line); background:var(--panel); color:var(--ink);
  border-radius:999px; padding:10px 15px; font-size:13px; cursor:pointer; white-space:nowrap;
  box-shadow:0 6px 20px rgba(0,0,0,.12); transition:.2s; text-decoration:none; display:inline-block;
}
.theme-btn:hover{border-color:var(--accent); transform:translateY(-1px)}
.app{display:grid; grid-template-columns:minmax(0,1.42fr) minmax(350px,.78fr); gap:22px; align-items:start}
.left-col{display:grid; gap:22px; align-content:start; min-width:0}
.left-col > .card,.notes-grid > .card{min-width:0}
.card{background:linear-gradient(180deg,var(--panel),var(--panel-2));
  border:1px solid var(--line); border-radius:20px; box-shadow:var(--shadow)}
.stage{padding:15px 16px 13px}
.stagebar{display:flex; justify-content:space-between; gap:14px; align-items:center; flex-wrap:wrap; margin-bottom:9px}
.stage-title{font-size:12px; letter-spacing:.12em; color:var(--muted); text-transform:uppercase}
.stage-actions{display:flex; gap:8px; flex-wrap:wrap}
.btn{border:1px solid var(--line); background:rgba(148,163,184,.06); color:var(--ink);
  border-radius:10px; padding:8px 12px; font-size:12.5px; cursor:pointer; transition:.18s;
  display:inline-flex; align-items:center; gap:6px}
.btn:hover{border-color:var(--accent); background:rgba(89,227,255,.08)}
.btn.primary{border-color:rgba(89,227,255,.45); background:rgba(89,227,255,.12)}
.btn.primary:hover{background:rgba(89,227,255,.2)}
.canvas-wrap{border-radius:16px; border:1px solid var(--line); overflow:hidden;
  background:radial-gradient(520px 360px at 50% 45%, rgba(89,227,255,.05), transparent 72%), var(--panel-2)}
#path2d{display:block; width:100%; height:auto; aspect-ratio:1000/580; touch-action:none}
.caption{margin:11px 4px 4px; color:var(--muted); font-size:13.5px; line-height:1.75; min-height:44px}
.caption b{color:var(--ink); font-weight:600}
.legend{display:flex; flex-wrap:wrap; gap:8px 16px; margin:7px 4px 0; color:var(--muted); font-size:12px}
.legend span{display:inline-flex; align-items:center; gap:7px}
.swatch{width:16px; height:4px; border-radius:2px; display:inline-block}
.dot-sw{width:9px; height:9px; border-radius:50%; display:inline-block}
.compare{padding:15px 17px 13px}
.compare h2{margin:0 0 10px; font-size:14px; letter-spacing:.06em; color:var(--muted); font-weight:600}
.compare-grid{display:grid; grid-template-columns:1fr 1fr; gap:10px}
.cmp{border:1px solid var(--line); border-radius:12px; padding:11px 12px; background:rgba(148,163,184,.03)}
.cmp .ch{display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:5px}
.cmp .name{font-size:13px; font-weight:600; color:var(--ink)}
.cmp .pill{font-size:11px; border:1px solid var(--line); border-radius:999px; padding:2px 8px; color:var(--muted)}
.cmp.newton .pill{color:var(--newton); border-color:color-mix(in srgb, var(--newton) 42%, transparent)}
.cmp.sd .pill{color:var(--sd); border-color:color-mix(in srgb, var(--sd) 42%, transparent)}
.cmp p{margin:0; font-size:12px; color:var(--muted); line-height:1.7}
.cmp code{font-family:"Cambria Math","STIX Two Math",serif; color:var(--ink); font-size:12px}
.tablecard{padding:14px 16px 12px}
.tablehead{display:flex; justify-content:space-between; gap:12px; align-items:baseline; margin:0 2px 8px}
.tablehead h2{margin:0; font-size:14px; letter-spacing:.06em; color:var(--muted); font-weight:600}
.tablehead span{font-size:11.5px; color:var(--dim)}
.table-wrap{overflow:auto; max-width:100%; min-width:0}
table.iter{width:100%; border-collapse:collapse; font-size:11.8px; font-variant-numeric:tabular-nums}
table.iter th{color:var(--dim); font-weight:500; text-align:right; padding:6px 8px; border-bottom:1px solid var(--line); white-space:nowrap}
table.iter th:first-child,table.iter td:first-child{text-align:left}
table.iter td{color:var(--muted); text-align:right; padding:6px 8px; border-bottom:1px dashed var(--line); white-space:nowrap}
table.iter tr:last-child td{border-bottom:0}
table.iter tbody tr{cursor:pointer; transition:.15s}
table.iter tbody tr:hover td{color:var(--ink); background:rgba(148,163,184,.04)}
table.iter tbody tr.active td{color:var(--ink); background:rgba(89,227,255,.08)}
table.iter tbody tr.active td:first-child{color:var(--accent); font-weight:700}
.steps-card{padding:17px 20px 15px}
.steps-card h2{margin:0 0 13px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600}
.steps-card ol.steps-list{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:13px 26px; margin:0; padding:0; list-style:none; counter-reset:s}
.steps-card ol.steps-list li{counter-increment:s; position:relative; padding:0 0 0 40px; font-size:12.8px; color:var(--muted); line-height:1.72}
.steps-card ol.steps-list li::before{content:counter(s); position:absolute; left:0; top:0; width:25px; height:25px;
  border-radius:50%; border:1px solid var(--line); display:grid; place-items:center; font-size:11.5px; color:var(--muted);
  background:rgba(148,163,184,.05)}
.steps-card b{display:block; color:var(--ink); font-weight:600; margin-bottom:2px}
.panel{display:grid; gap:16px}
.panel .card{padding:17px 17px 16px}
.panel h2{margin:0 0 12px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600}
.control-row{display:grid; grid-template-columns:64px minmax(0,1fr) 64px; gap:9px; align-items:center; font-size:12.5px; color:var(--muted); margin-bottom:9px}
.control-row output{text-align:right; color:var(--ink); font-variant-numeric:tabular-nums}
input[type=range]{width:100%; accent-color:var(--accent); cursor:pointer}
.row{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
.presets{display:flex; flex-wrap:wrap; gap:6px; margin:2px 0 11px}
.preset{border:1px solid var(--line); background:transparent; color:var(--muted); border-radius:999px;
  padding:5px 10px; font-size:11.5px; cursor:pointer; transition:.18s}
.preset:hover{color:var(--ink); border-color:var(--accent)}
.preset.active{color:var(--ink); border-color:var(--accent); background:rgba(89,227,255,.10)}
.toggles{display:grid; gap:6px; margin:10px 0 12px; font-size:12.5px; color:var(--muted)}
.toggles label{display:flex; align-items:center; gap:8px; cursor:pointer}
.toggles input{accent-color:var(--accent)}
.kv{display:grid; grid-template-columns:118px minmax(0,1fr); gap:5px 10px; font-size:12.5px; line-height:1.65}
.kv dt{color:var(--dim)}
.kv dd{margin:0; color:var(--ink); font-family:"Cambria Math","STIX Two Math",serif; font-variant-numeric:tabular-nums; overflow-wrap:anywhere}
.kv dd .pos{color:var(--ok)}
.kv dd .acc{color:var(--accent)}
ul.checks{list-style:none; margin:0; padding:0; display:grid; gap:9px}
ul.checks li{display:grid; grid-template-columns:minmax(0,1fr) auto; gap:4px 10px; padding-bottom:9px; border-bottom:1px dashed var(--line)}
ul.checks li:last-child{border-bottom:0; padding-bottom:0}
ul.checks .cn{font-size:12.5px; color:var(--ink)}
ul.checks .ce{font-size:11px; color:var(--dim); font-family:"Cambria Math","STIX Two Math",serif}
ul.checks .cs{font-size:11px; align-self:start; padding:2px 8px; border-radius:999px; border:1px solid var(--line); color:var(--ok)}
ul.checks .cs.失败{color:var(--bad); border-color:rgba(248,113,113,.4)}
.notes{margin-top:22px}
.notes-grid{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:22px; align-items:start}
.notes .card{padding:18px 20px 17px}
.notes h2{margin:0 0 11px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600}
.notes p{margin:0; color:var(--muted); font-size:12.8px; line-height:1.8}
.notes p b{color:var(--ink)}
.formula{margin:9px 0; padding:10px 12px; border:1px solid var(--line); border-radius:10px;
  background:rgba(0,0,0,.14); font-family:"Cambria Math","STIX Two Math",monospace;
  color:var(--ink); font-size:12.5px; line-height:1.9; white-space:pre-wrap}
.notes .tag{display:inline-block; font-size:11px; padding:2px 8px; border-radius:999px; border:1px solid var(--line);
  color:var(--accent); margin-right:6px; font-family:"Cambria Math","STIX Two Math",serif}
.linkcard a{color:var(--accent); font-weight:600; text-decoration:none}
.linkcard a:hover{text-decoration:underline}
details.card{padding:13px 17px}
details summary{cursor:pointer; color:var(--muted); font-size:13px; letter-spacing:.03em}
details pre{margin:12px 0 8px; max-height:300px; overflow:auto; background:rgba(0,0,0,.18);
  border:1px solid var(--line); border-radius:10px; padding:12px; font-size:11px; line-height:1.6;
  color:var(--muted); font-family:ui-monospace,Consolas,monospace}
footer{margin-top:26px; color:var(--dim); font-size:11.5px; line-height:1.8; text-align:center}
footer a{color:var(--muted)}
@media (max-width:1080px){
  .app{grid-template-columns:1fr}
  .wrap{padding:22px 16px 46px}
  .top{flex-direction:column}
  .notes-grid{grid-template-columns:1fr}
}
@media (max-width:640px){
  .kv{grid-template-columns:104px minmax(0,1fr)}
  .steps-card ol.steps-list{grid-template-columns:1fr}
  .compare-grid{grid-template-columns:1fr}
}
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <div>
      <div class="kicker">最优化方法 · 第 9 章 · 牛顿法</div>
      <h1>牛顿法 vs 最速下降：<em>曲率决定方向</em></h1>
      <p class="sub" id="subtitle">同一组椭圆等高线：牛顿方向 −Q⁻¹g 一步直达 x*；
        负梯度 −g 垂直于等高线，只会“横着”走，形成锯齿。</p>
    </div>
    <div class="top-actions">
      <a class="theme-btn" href="水平集.html">水平集 →</a>
      <a class="theme-btn" href="最速下降.html">最速下降 →</a>
      <a class="theme-btn" href="index.html">FONC →</a>
      <button class="theme-btn" id="themeBtn" type="button">☀ 亮色</button>
    </div>
  </header>

  <main class="app">
    <div class="left-col">
      <section class="card stage">
        <div class="stagebar">
          <div class="stage-title">2D 等高线：牛顿方向 vs 最速下降方向</div>
          <div class="stage-actions">
            <button class="btn primary" id="playBtn" type="button">▶ 播放最速下降</button>
            <button class="btn" id="stepBackBtn" type="button">◀ 上一步</button>
            <button class="btn" id="stepFwdBtn" type="button">下一步 ▶</button>
            <button class="btn" id="resetBtn" type="button">↺ 重置</button>
          </div>
        </div>
        <div class="canvas-wrap"><canvas id="path2d" width="1000" height="580" aria-label="牛顿方向与最速下降方向的对比"></canvas></div>
        <div class="caption" id="caption"></div>
        <div class="legend">
          <span><i class="swatch" style="background:var(--newton)"></i>牛顿方向 d_N</span>
          <span><i class="swatch" style="background:var(--sd)"></i>最速下降 d_SD / 路径</span>
          <span><i class="swatch" style="background:var(--cyan,var(--accent))"></i>等高线</span>
          <span><i class="swatch" style="background:var(--red)"></i>∇f</span>
          <span><i class="dot-sw" style="background:var(--ink)"></i>x*</span>
        </div>
      </section>

      <section class="card compare">
        <h2>一步 vs 锯齿</h2>
        <div class="compare-grid" id="compareGrid"></div>
      </section>

      <section class="card tablecard">
        <div class="tablehead">
          <h2>最速下降对照路径</h2>
          <span id="tableNote"></span>
        </div>
        <div class="table-wrap">
          <table class="iter">
            <thead><tr><th>k</th><th>x_k</th><th>f(x_k)</th><th>‖x_k−x*‖</th><th>α_k</th><th>g_k·g_{k−1}</th></tr></thead>
            <tbody id="iterBody"></tbody>
          </table>
        </div>
      </section>

      <section class="card steps-card">
        <h2>读图四步</h2>
        <ol class="steps-list" id="stepList"></ol>
      </section>
    </div>

    <aside class="panel">
      <section class="card">
        <h2>控制</h2>
        <div class="control-row"><span>κ = λ₂/λ₁</span><input id="kappa" type="range" min="1.2" max="8" step="0.1"><output id="kappaOut"></output></div>
        <div class="control-row"><span>x⁰</span><input id="x0Range" type="range" min="-3.5" max="3.5" step="0.05"><output id="x0Out"></output></div>
        <div class="control-row"><span>y⁰</span><input id="y0Range" type="range" min="-2.2" max="2.2" step="0.05"><output id="y0Out"></output></div>
        <div class="control-row"><span>SD 步数</span><input id="stepsRange" type="range" min="1" max="10" step="1"><output id="stepsOut"></output></div>
        <div class="presets" id="presets"></div>
        <div class="toggles">
          <label><input type="checkbox" id="showSD" checked> 显示最速下降路径</label>
          <label><input type="checkbox" id="showTangent" checked> 显示切线与 90°</label>
          <label><input type="checkbox" id="showAxes" checked> 显示 Q 主轴</label>
          <label><input type="checkbox" id="showAngle" checked> 显示两方向夹角</label>
        </div>
        <div class="row">
          <button class="btn" id="playBtn2" type="button">▶ 播放</button>
          <button class="btn" id="defaultBtn" type="button">↺ 默认参数</button>
        </div>
      </section>

      <section class="card">
        <h2>读数</h2>
        <dl class="kv" id="readout"></dl>
      </section>

      <section class="card">
        <h2>独立核验</h2>
        <ul class="checks" id="checks"></ul>
        <p style="margin:9px 0 0;color:var(--dim);font-size:11.5px">以上为初始场景的核验；改 κ / 起点后，页面用同一套规则实时重算。</p>
      </section>

      <details class="card">
        <summary>Scene JSON（已核验，可下载）</summary>
        <pre id="sceneJson"></pre>
        <button class="btn" id="downloadBtn" type="button">下载 Scene JSON</button>
      </details>
    </aside>
  </main>

  <section class="notes">
    <div class="notes-grid">
      <section class="card">
        <h2>二次型：牛顿法一步收敛</h2>
        <p>设 <b>f(x)=½xᵀQx−bᵀx</b>，Q=Qᵀ≻0。梯度与 Hessian：</p>
        <div class="formula">g(x) = Qx − b
F = Q</div>
        <p>牛顿迭代：</p>
        <div class="formula">x^{k+1} = x^k − Q^{-1}g(x^k)
x^1 = x^0 − Q^{-1}(Qx^0 − b) = Q^{-1}b = x*</div>
        <p>一次迭代就到极小点；收敛阶为 <b>∞</b>（有限步终止）。</p>
      </section>

      <section class="card">
        <h2>两条方向：曲率差在哪</h2>
        <p><b>牛顿方向：</b>d_N=−Q^{-1}g。Q^{-1} 带着各方向的曲率信息，把负梯度“掰”向真正的极小点。</p>
        <p><b>负梯度方向：</b>d_SD=−g。它只垂直于当前等高线，是“最陡下降”的局部方向；除非起点在 Q 的主轴上，否则不指向 x*。</p>
        <div class="formula">d_N = −Q^{-1}g
d_SD = −g
d_N = d_SD  ⇔  x⁰−x* 是 Q 的特征向量</div>
        <p>两条方向的夹角就是曲率差的可视化；椭圆越扁，夹角越大，最速下降越容易锯齿。</p>
      </section>

      <section class="card">
        <h2>图 9-2 怎么读</h2>
        <p>① 同心椭圆是同一组等高线；x* 是中心。</p>
        <p>② 实线 d_N 从 x⁰ 笔直指向 x*：牛顿一步。</p>
        <p>③ 虚线 d_SD 从 x⁰ 沿 −g，垂直于等高线；它不会指向 x*，只会“横着”走到下一条等高线。</p>
        <p>④ 页面把最速下降的后续折线也画出来了：虚线路径在相邻等高线之间来回穿，形成锯齿；牛顿线只有一段。</p>
        <p><b>2D / 3D：</b>这张图是等高线（2D 投影）；函数本身是 3D 抛物面 <b>z=f(x,y)</b>。
          3D 曲面与最速下降锯齿可以看 <a href="最速下降.html">最速下降演示</a>；
          水平切片/参数化可以看 <a href="水平集.html">水平集演示</a>。
          本页专注图 9-2 的 2D 方向对比。</p>
      </section>

      <section class="card">
        <h2>习题 8.18：一步的特征方向条件</h2>
        <p>最速下降要一步到 x*，需要 <b>x⁰−x*</b> 恰好是 Q 的特征向量（初始梯度是 Q 的特征向量）。</p>
        <p>此时 −g 也指向 x*；否则 −g 只垂直于等高线，必须锯齿式前进。</p>
        <p>点“起点在主轴（x）”/“起点在主轴（y）”，可以看到最速下降也变成一步；点“一般起点”则恢复锯齿。牛顿法没有这个限制，任意起点都一步。</p>
      </section>

      <section class="card linkcard">
        <h2>相关演示</h2>
        <p>最速下降的锯齿与精确线搜索：<a href="最速下降.html">最速下降演示 →</a></p>
        <p>等高线/水平集与参数化：<a href="水平集.html">水平集演示 →</a></p>
        <p>约束边界与等高线相切：<a href="index.html">FONC 边界点演示 →</a></p>
      </section>

      <section class="card">
        <h2>一句话总结</h2>
        <p><b>牛顿方向用 Q^{-1} 把曲率信息带进来，所以从任何起点都一步到 x*；
          负梯度只知道“垂直于等高线”，所以只能锯齿。</b></p>
      </section>
    </div>
  </section>

  <footer>
    由「看见变换智能体」的 <b>牛顿法</b> 技能编译：Scene JSON → 本地渲染 → 独立核验。<br>
    牛顿一步、负梯度垂直性、最速下降线搜索与特征方向条件都由同一套二次型几何实时计算。
  </footer>
</div>

<script type="application/json" id="scene-data">__SCENE_JSON__</script>
<script>
(function(){
"use strict";
const scene = JSON.parse(document.getElementById("scene-data").textContent);
const $ = (id) => document.getElementById(id);
const D2R = Math.PI/180, R2D = 180/Math.PI;
const clamp = (x,a,b)=>Math.max(a,Math.min(b,x));
const fmt = (x,n=4)=>(Math.abs(x)<5e-16?0:x).toFixed(n);
const V = {
  add:(a,b)=>[a[0]+b[0],a[1]+b[1]],
  sub:(a,b)=>[a[0]-b[0],a[1]-b[1]],
  mul:(a,s)=>[a[0]*s,a[1]*s],
  dot:(a,b)=>a[0]*b[0]+a[1]*b[1],
  len:(a)=>Math.hypot(a[0],a[1]),
  unit:(a)=>{const n=Math.hypot(a[0],a[1])||1;return [a[0]/n,a[1]/n];}
};
const A1 = scene.problem.lambda1;
const DEF = {kappa: scene.problem.lambda2, x0: scene.start[0], y0: scene.start[1], steps: scene.sd_steps};

const S = {
  kappa: scene.problem.lambda2,
  x0: scene.start[0],
  y0: scene.start[1],
  steps: scene.sd_steps,
  k: 0,
  playing: false,
  showSD: true,
  showTangent: true,
  showAxes: true,
  showAngle: true,
  theme: new URLSearchParams(location.search).get("theme") || scene.theme || "dark",
  raf: 0,
  last: 0,
  tAcc: 0
};
function f(x,y){ return 0.5*(A1*x*x + S.kappa*y*y); }
function grad(x,y){ return [A1*x, S.kappa*y]; }
function alphaAt(x,y){
  const g=grad(x,y);
  const gg=g[0]*g[0]+g[1]*g[1];
  const gag=A1*g[0]*g[0]+S.kappa*g[1]*g[1];
  return gag<=1e-16?0:gg/gag;
}
function computeSD(){
  let x=S.x0, y=S.y0;
  const out=[];
  for (let k=0;k<=S.steps;k++){
    const g=grad(x,y);
    const item={k,x,y,f:f(x,y),gx:g[0],gy:g[1],gn:Math.hypot(g[0],g[1]),
                err:Math.hypot(x,y)};
    if (k>0){
      const p=out[k-1];
      const denom=(item.gn*p.gn)||1;
      item.orth=Math.abs(g[0]*p.gx+g[1]*p.gy)/denom;
    }
    if (k<S.steps){
      const a=alphaAt(x,y);
      item.alpha=a;
      item.nx=x-a*g[0]; item.ny=y-a*g[1];
      x=item.nx; y=item.ny;
    }
    out.push(item);
  }
  const idx = out.findIndex((it, i) => i > 0 && Math.hypot(it.x, it.y) < 1e-9);
  if (idx > 0) out.length = idx + 1;
  return out;
}
function newtonInfo(){
  const g=grad(S.x0,S.y0);
  return {
    x:0,y:0,error:0,residual:0,
    direction:[-S.x0,-S.y0],
    gn:Math.hypot(g[0],g[1])
  };
}
let sd = computeSD();
let newton = newtonInfo();
let path = sd;

const PAL = {
  dark:{
    plotBg:"rgba(8,14,22,.35)", low:[12,45,80], mid:[52,150,170], high:[118,24,168],
    grid:"rgba(148,163,184,.13)", axis:"rgba(148,163,184,.35)",
    level:"rgba(225,240,250,.55)", levelStrong:"rgba(235,248,255,.8)",
    newton:"#59e3ff", sd:"#8fc7ff", grad:"#ff6b6b",
    tangent:"rgba(220,238,250,.45)", right:"rgba(235,248,255,.85)",
    ink:"#e9f0f8", muted:"#93a4b8", dim:"#6b7c91", halo:"#080c12",
    target:"#e9f0f8", axisQ:"rgba(89,227,255,.35)"
  },
  light:{
    plotBg:"rgba(255,255,255,.55)", low:[236,242,247], mid:[120,196,214], high:[92,116,158],
    grid:"rgba(23,34,46,.10)", axis:"rgba(23,34,46,.32)",
    level:"rgba(35,55,75,.42)", levelStrong:"rgba(20,40,60,.78)",
    newton:"#007a68", sd:"#3c5488", grad:"#b2182b",
    tangent:"rgba(35,55,75,.36)", right:"rgba(20,40,60,.80)",
    ink:"#17222e", muted:"#556675", dim:"#8493a3", halo:"#f7f8fa",
    target:"#17222e", axisQ:"rgba(60,84,136,.35)"
  }
};
function pal(){ return PAL[S.theme]||PAL.dark; }

const cv=$("path2d"), ctx=cv.getContext("2d");
let W=900,H=520,dpr=1;
function setupCanvas(){
  const rect=cv.getBoundingClientRect();
  const w=Math.max(320,rect.width||cv.parentElement.clientWidth||900);
  const h=Math.max(200,rect.height||w*580/1000);
  dpr=Math.min(2.5,window.devicePixelRatio||1);
  cv.width=Math.round(w*dpr); cv.height=Math.round(h*dpr);
  ctx.setTransform(dpr,0,0,dpr,0,0);
  W=w; H=h;
}
function makeView(){
  const C0=Math.max(f(S.x0,S.y0),1e-6);
  const rx0=Math.sqrt(2*C0/A1), ry0=Math.sqrt(2*C0/S.kappa);
  const xr=rx0*1.15+0.22, yr=ry0*1.15+0.22;
  const m=76;
  const scale=Math.min((W-2*m)/(2*xr),(H-2*m)/(2*yr));
  return {cx:W/2,cy:H/2,scale,xr,yr,C0};
}
function toScreen(p,v){ return [v.cx+p[0]*v.scale, v.cy-p[1]*v.scale]; }
function mix(a,b,t){ return [Math.round(a[0]+(b[0]-a[0])*t),Math.round(a[1]+(b[1]-a[1])*t),Math.round(a[2]+(b[2]-a[2])*t)]; }
function heat(t){
  const p=pal(); t=clamp(t,0,1);
  const c=t<.5?mix(p.low,p.mid,t*2):mix(p.mid,p.high,(t-.5)*2);
  return "rgb("+c[0]+","+c[1]+","+c[2]+")";
}
function txt(c,s,x,y,color,size,align,weight){
  c.save();
  c.font=(weight||600)+" "+(size||12)+'px "Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif';
  c.textAlign=align||"left"; c.textBaseline="middle";
  c.lineWidth=4; c.strokeStyle=pal().halo; c.strokeText(s,x,y);
  c.fillStyle=color; c.fillText(s,x,y);
  c.restore();
}
function arrow(c,a,b,color,width,head,dash){
  const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy);
  if(L<1) return;
  const ux=dx/L,uy=dy/L,h=Math.min(head||10,L*.45);
  const bx=b[0]-ux*h,by=b[1]-uy*h,nx=-uy,ny=ux;
  c.save();
  c.strokeStyle=color; c.fillStyle=color; c.lineWidth=width; c.lineCap="round";
  if(dash) c.setLineDash(dash);
  c.beginPath(); c.moveTo(a[0],a[1]); c.lineTo(bx,by); c.stroke();
  c.setLineDash([]);
  c.beginPath(); c.moveTo(b[0],b[1]); c.lineTo(bx+nx*h*.5,by+ny*h*.5); c.lineTo(bx-nx*h*.5,by-ny*h*.5);
  c.closePath(); c.fill();
  c.restore();
}
function dot(c,P,r,color,halo){
  c.save(); c.beginPath(); c.arc(P[0],P[1],r,0,Math.PI*2);
  c.fillStyle=color; c.fill();
  if(halo){ c.strokeStyle=halo; c.lineWidth=2; c.stroke(); }
  c.restore();
}
function drawRight(c,origin,u,v,color){
  const s=12;
  const A=[origin[0]+u[0]*s,origin[1]+u[1]*s];
  const B=[origin[0]+(u[0]+v[0])*s,origin[1]+(u[1]+v[1])*s];
  const C=[origin[0]+v[0]*s,origin[1]+v[1]*s];
  c.save(); c.strokeStyle=color; c.lineWidth=1.2; c.globalAlpha=.85;
  c.beginPath(); c.moveTo(A[0],A[1]); c.lineTo(B[0],B[1]); c.lineTo(C[0],C[1]); c.stroke();
  c.restore();
}
function sup(n){
  const map={0:"⁰",1:"¹",2:"²",3:"³",4:"⁴",5:"⁵",6:"⁶",7:"⁷",8:"⁸",9:"⁹"};
  return String(n).split("").map(ch=>map[ch]||ch).join("");
}

function draw(){
  const p=pal(), v=makeView(), g=grad(S.x0,S.y0);
  ctx.setTransform(dpr,0,0,dpr,0,0);
  ctx.clearRect(0,0,W,H);
  ctx.fillStyle=p.plotBg; ctx.fillRect(0,0,W,H);

  /* bands */
  const N=30;
  for (let j=N;j>=1;j--){
    const C=v.C0*j/N;
    const rx=Math.sqrt(2*C/A1), ry=Math.sqrt(2*C/S.kappa);
    const P=toScreen([0,0],v);
    ctx.beginPath(); ctx.ellipse(P[0],P[1],rx*v.scale,ry*v.scale,0,0,Math.PI*2);
    ctx.fillStyle=heat(C/v.C0); ctx.fill();
  }
  /* grid + axes + Q axes */
  ctx.save();
  ctx.strokeStyle=p.grid; ctx.lineWidth=.8;
  for (let xx=Math.ceil(-v.xr);xx<=Math.floor(v.xr);xx++){
    const A=toScreen([xx,-v.yr],v),B=toScreen([xx,v.yr],v);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
  }
  for (let yy=Math.ceil(-v.yr);yy<=Math.floor(v.yr);yy++){
    const A=toScreen([-v.xr,yy],v),B=toScreen([v.xr,yy],v);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
  }
  ctx.strokeStyle=p.axis; ctx.lineWidth=1;
  let A=toScreen([-v.xr,0],v),B=toScreen([v.xr,0],v);
  ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
  A=toScreen([0,-v.yr],v); B=toScreen([0,v.yr],v);
  ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
  if (S.showAxes){
    ctx.strokeStyle=p.axisQ; ctx.lineWidth=1.3; ctx.setLineDash([7,6]);
    A=toScreen([-v.xr,0],v); B=toScreen([v.xr,0],v);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    A=toScreen([0,-v.yr],v); B=toScreen([0,v.yr],v);
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    ctx.setLineDash([]);
    txt(ctx,"Q 主轴",toScreen([v.xr*0.72,0],v)[0],toScreen([v.xr*0.72,0],v)[1]-14,p.axisQ,10.5,"center",600);
  }
  ctx.fillStyle=p.dim; ctx.font='11px "Noto Sans SC",sans-serif'; ctx.textAlign='center';
  for (let xx=Math.ceil(-v.xr);xx<=Math.floor(v.xr);xx++){
    if(xx===0) continue;
    const P=toScreen([xx,0],v); ctx.fillText(String(xx),P[0],P[1]+16);
  }
  ctx.textAlign='right';
  for (let yy=Math.ceil(-v.yr);yy<=Math.floor(v.yr);yy++){
    if(yy===0) continue;
    const P=toScreen([0,yy],v); ctx.fillText(String(yy),P[0]-6,P[1]+4);
  }
  ctx.restore();
  txt(ctx,"x₁",W-18,H/2+20,p.muted,12,"center",600);
  txt(ctx,"x₂",W/2-16,20,p.muted,12,"center",600);

  /* level C0 and SD first level */
  ctx.save();
  for (const k of [0,1]){
    if (k>=sd.length) continue;
    const C=sd[k].f;
    const rx=Math.sqrt(Math.max(0,2*C/A1)), ry=Math.sqrt(Math.max(0,2*C/S.kappa));
    if(rx<1e-6||ry<1e-6) continue;
    const P=toScreen([0,0],v);
    ctx.beginPath(); ctx.ellipse(P[0],P[1],rx*v.scale,ry*v.scale,0,0,Math.PI*2);
    ctx.strokeStyle=k===0?p.levelStrong:p.level; ctx.lineWidth=k===0?1.7:1.1;
    ctx.setLineDash(k===0?[]:[4,5]); ctx.stroke(); ctx.setLineDash([]);
    const th=(60+k*30)*D2R;
    const Q=toScreen([rx*Math.cos(th),ry*Math.sin(th)],v);
    txt(ctx,"C"+k,Q[0]+6,Q[1]-8,p.levelStrong,10.5,"left",600);
  }
  ctx.restore();

  /* SD path */
  if (S.showSD && sd.length>1){
    ctx.save();
    ctx.strokeStyle=p.sd; ctx.lineWidth=2.2; ctx.globalAlpha=.5; ctx.setLineDash([6,5]);
    ctx.beginPath();
    sd.forEach((q,i)=>{const P=toScreen([q.x,q.y],v); i?ctx.lineTo(P[0],P[1]):ctx.moveTo(P[0],P[1]);});
    ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha=1;
    for (let i=0;i<sd.length;i++){
      const P=toScreen([sd[i].x,sd[i].y],v);
      dot(ctx,P,i===0?5:3.5,p.sd,p.halo);
      if (i<=2 || i===sd.length-1){
        txt(ctx,"x"+sup(i),P[0]+8,P[1]+15,p.sd,10.5,"left",600);
      }
    }
    ctx.restore();
    /* first SD step arrow */
    const A=toScreen([sd[0].x,sd[0].y],v), B=toScreen([sd[1].x,sd[1].y],v);
    arrow(ctx,A,B,p.sd,2.2,9,[7,4]);
    const mx=(A[0]+B[0])/2,my=(A[1]+B[1])/2;
    txt(ctx,"d_SD=−g",mx+8,my+16,p.sd,11.5,"left",700);
  }

  /* Newton arrow x0 -> 0 */
  const P0=toScreen([S.x0,S.y0],v), O=toScreen([0,0],v);
  arrow(ctx,P0,O,p.newton,3.4,12);
  const mx=(P0[0]+O[0])/2, my=(P0[1]+O[1])/2;
  txt(ctx,"d_N=−Q⁻¹g",mx+10,my-14,p.newton,12,"left",700);

  /* gradient (normal) at x0 and tangent/right angle */
  const gn=Math.hypot(g[0],g[1])||1;
  const gs=[g[0]/gn,-g[1]/gn]; // screen gradient
  const gt=[-gs[1],gs[0]];
  if (S.showTangent){
    const G=[P0[0]+gs[0]*68,P0[1]+gs[1]*68];
    arrow(ctx,P0,G,p.grad,1.8,8);
    txt(ctx,"∇f",G[0]+6,G[1]-6,p.grad,11,"left",700);
    /* tangent line */
    const T1=[P0[0]-gt[0]*62,P0[1]-gt[1]*62], T2=[P0[0]+gt[0]*62,P0[1]+gt[1]*62];
    ctx.save(); ctx.strokeStyle=p.tangent; ctx.lineWidth=1; ctx.setLineDash([4,5]);
    ctx.beginPath(); ctx.moveTo(T1[0],T1[1]); ctx.lineTo(T2[0],T2[1]); ctx.stroke(); ctx.setLineDash([]);
    ctx.restore();
    drawRight(ctx,P0,[-gt[0],-gt[1]],[ -gs[0],-gs[1] ],p.right);
  }

  /* angle between d_N and -g */
  if (S.showAngle){
    const dN=[-S.x0,-S.y0];
    const dS=[-g[0],-g[1]];
    const a1=Math.atan2(dN[1],dN[0]), a2=Math.atan2(dS[1],dS[0]);
    let delta=a2-a1; while(delta>Math.PI)delta-=2*Math.PI; while(delta<-Math.PI)delta+=2*Math.PI;
    const r=56, N=24; ctx.save(); ctx.strokeStyle=p.right; ctx.lineWidth=1.6; ctx.globalAlpha=.8;
    ctx.beginPath();
    for(let k=0;k<=N;k++){
      const ang=a1+delta*k/N;
      const P=[P0[0]+r*Math.cos(ang),P0[1]-r*Math.sin(ang)];
      k?ctx.lineTo(P[0],P[1]):ctx.moveTo(P[0],P[1]);
    }
    ctx.stroke(); ctx.restore();
    const mid=a1+delta/2;
    const lp=[P0[0]+(r+14)*Math.cos(mid),P0[1]-(r+14)*Math.sin(mid)];
    txt(ctx,"θ="+(Math.abs(delta)*R2D).toFixed(1)+"°",lp[0],lp[1],p.right,11,"center",600);
  }

  /* x0 and x* labels */
  dot(ctx,P0,6,p.newton,p.halo);
  txt(ctx,"x⁰",P0[0]+11,P0[1]-12,p.ink,13,"left",700);
  dot(ctx,O,5,p.ink,p.halo);
  txt(ctx,"x*",O[0]+8,O[1]+16,p.ink,12.5,"left",700);

  /* level legend */
  txt(ctx,"C₀ > C₁ > …",16,20,p.levelStrong,11.5,"left",600);
}

/* ---------- readout/table ---------- */
function oneStepInfo(){
  // 最速下降第一次到 0 的步数（特征方向时 =1）
  for (let i=1;i<sd.length;i++){
    if (Math.hypot(sd[i].x,sd[i].y) < 1e-9) return i;
  }
  return null;
}
function buildTable(){
  const body=$("iterBody"); body.innerHTML="";
  sd.forEach((it)=>{
    const tr=document.createElement("tr"); tr.dataset.k=String(it.k);
    const orth=it.k===0?"—":(it.orth?it.orth.toExponential(0):"0");
    tr.innerHTML="<td>"+it.k+"</td><td>("+fmt(it.x,3)+", "+fmt(it.y,3)+")</td>"+
      "<td>"+fmt(it.f,4)+"</td><td>"+fmt(it.err,3)+"</td>"+
      "<td>"+(it.k<S.steps?fmt(it.alpha,4):"—")+"</td><td>"+orth+"</td>";
    tr.addEventListener("click",()=>{pause();S.k=it.k;updateUI();draw();});
    body.appendChild(tr);
  });
  $("tableNote").textContent="κ="+S.kappa.toFixed(2)+" · 起点 ("+S.x0.toFixed(2)+","+S.y0.toFixed(2)+")";
}
function syncTable(){
  document.querySelectorAll("#iterBody tr").forEach(tr=>{
    tr.classList.toggle("active",Number(tr.dataset.k)===S.k);
  });
}
function currentSD(){
  const k=Math.min(S.k,sd.length-1);
  return sd[k];
}
function updateCompare(){
  const one=oneStepInfo();
  const eig=Math.abs(S.x0)<1e-7 || Math.abs(S.y0)<1e-7;
  const sdSteps = one!==null ? one : S.steps;
  const sdErr = sd[sdSteps] ? sd[sdSteps].err : sd[sd.length-1].err;
  const g=grad(S.x0,S.y0);
  const dN=[-S.x0,-S.y0], dS=[-g[0],-g[1]];
  const dot=V.dot(dN,dS)/((V.len(dN)||1)*(V.len(dS)||1));
  const angle=Math.acos(clamp(dot,-1,1))*R2D;
  $("compareGrid").innerHTML=
    '<div class="cmp newton"><div class="ch"><span class="name">牛顿法</span><span class="pill">1 步</span></div>'+
    '<p>x¹ = x⁰ − Q⁻¹g = x*；<br>误差 <code>0</code>，残差 <code>0</code>；<br>任意起点都一步。</p></div>'+
    '<div class="cmp sd"><div class="ch"><span class="name">最速下降</span><span class="pill">'+sdSteps+' 步</span></div>'+
    '<p>'+(eig?'起点在 Q 主轴上：−g 也指向 x*，一步到达。':
      '起点不在主轴：−g 垂直于等高线，不会直接指向 x*；' + sdSteps + ' 步后误差约 ' + sdErr.toFixed(2) + '。')+
    '<br>与 d_N 夹角 <code>'+angle.toFixed(1)+'°</code>。</p></div>';
  return {eig, sdSteps, sdErr, angle};
}
function updateReadout(){
  const info=updateCompare();
  const it=currentSD();
  const g=grad(it.x,it.y);
  const dN=[-S.x0,-S.y0], dS=[-g[0],-g[1]];
  const dot=V.dot(dN,dS)/((V.len(dN)||1)*(V.len(dS)||1));
  const angle=Math.acos(clamp(dot,-1,1))*R2D;
  $("readout").innerHTML=
    "<dt>牛顿 x¹</dt><dd class=\"pos\">(0.000, 0.000) = x*</dd>"+
    "<dt>牛顿误差</dt><dd class=\"pos\">0</dd>"+
    "<dt>d_N</dt><dd>("+fmt(-S.x0,3)+", "+fmt(-S.y0,3)+")</dd>"+
    "<dt>当前 SD 点</dt><dd>x"+sup(it.k)+" = ("+fmt(it.x,3)+", "+fmt(it.y,3)+")</dd>"+
    "<dt>f(x_k)</dt><dd>"+fmt(it.f,4)+"</dd>"+
    "<dt>‖x_k−x*‖</dt><dd>"+fmt(it.err,4)+"</dd>"+
    "<dt>d_SD=−g</dt><dd>("+fmt(-g[0],3)+", "+fmt(-g[1],3)+")</dd>"+
    "<dt>两方向夹角</dt><dd class=\"acc\">"+angle.toFixed(2)+"°</dd>"+
    "<dt>特征方向</dt><dd>"+(info.eig?"是（SD 也一步）":"否")+"</dd>"+
    "<dt>SD 步数</dt><dd>"+info.sdSteps+"</dd>";
}
function updateCaption(){
  const it=currentSD();
  $("caption").innerHTML="<b>实线：</b>牛顿方向 d_N=−Q⁻¹g，从 x⁰ 一步到 x*。"+
    "<b>虚线：</b>最速下降 d_SD=−g 垂直于等高线；"+
    (Math.abs(S.x0)<1e-7||Math.abs(S.y0)<1e-7
      ? "当前起点在 Q 主轴上，−g 也指向 x*，最速下降同样一步。"
      : "当前起点不在主轴，−g 不指向 x*，只能走锯齿。")+
    "（当前 SD 点：x"+sup(it.k)+"）";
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
  $("playBtn").textContent=S.playing?"❚❚ 暂停":"▶ 播放最速下降";
  $("playBtn2").textContent=S.playing?"❚❚ 暂停":"▶ 播放";
  $("showSD").checked=S.showSD;
  $("showTangent").checked=S.showTangent;
  $("showAxes").checked=S.showAxes;
  $("showAngle").checked=S.showAngle;
  document.querySelectorAll("#presets .preset").forEach(b=>{
    b.classList.toggle("active", Number(b.dataset.kappa)===S.kappa &&
      Math.abs(Number(b.dataset.x)-S.x0)<0.011 &&
      Math.abs(Number(b.dataset.y)-S.y0)<0.011);
  });
}
function updateUI(){
  updateCaption(); updateReadout(); syncTable(); syncControls();
}
function recompute(){
  sd=computeSD(); path=sd; newton=newtonInfo();
  S.k=0; S.playing=false; S.tAcc=0;
  if (S.raf){cancelAnimationFrame(S.raf);S.raf=0;}
  buildTable(); updateUI(); draw();
}

/* ---------- animation ---------- */
function tick(ts){
  if(!S.playing) return;
  if(!S.last) S.last=ts;
  const dt=Math.min(0.06,(ts-S.last)/1000);
  S.last=ts;
  S.tAcc += dt;
  if (S.tAcc >= 0.85){
    S.tAcc=0;
    S.k++;
    if (S.k>=sd.length-1){ S.k=sd.length-1; S.playing=false; }
    updateUI(); draw();
  }
  if(S.playing) S.raf=requestAnimationFrame(tick);
}
function play(){
  if(S.playing) return;
  if(S.k>=sd.length-1) S.k=0;
  S.tAcc=0; S.playing=true; S.last=0; S.tAcc=0;
  updateUI(); draw();
  S.raf=requestAnimationFrame(tick);
}
function pause(){
  S.playing=false;
  if(S.raf){cancelAnimationFrame(S.raf);S.raf=0;}
  updateUI();
}
function togglePlay(){ S.playing?pause():play(); }
function stepFwd(){ pause(); if(S.k<sd.length-1) S.k++; updateUI(); draw(); }
function stepBack(){ pause(); if(S.k>0) S.k--; updateUI(); draw(); }

function readControls(){
  S.kappa=clamp(Number($("kappa").value),1.2,8);
  S.x0=clamp(Number($("x0Range").value),-3.5,3.5);
  S.y0=clamp(Number($("y0Range").value),-2.2,2.2);
  S.steps=clamp(Math.round(Number($("stepsRange").value)),1,10);
}
function updateThemeBtn(){ $("themeBtn").textContent=S.theme==="dark"?"☀ 亮色":"☾ 暗色"; }

function bind(){
  ["kappa","x0Range","y0Range","stepsRange"].forEach(id=>{
    $(id).addEventListener("input",()=>{readControls();recompute();});
  });
  $("playBtn").addEventListener("click",togglePlay);
  $("playBtn2").addEventListener("click",togglePlay);
  $("stepFwdBtn").addEventListener("click",stepFwd);
  $("stepBackBtn").addEventListener("click",stepBack);
  $("resetBtn").addEventListener("click",()=>{pause();S.k=0;updateUI();draw();});
  $("defaultBtn").addEventListener("click",()=>{
    S.kappa=DEF.kappa;S.x0=DEF.x0;S.y0=DEF.y0;S.steps=DEF.steps;
    recompute();
  });
  $("showSD").addEventListener("change",e=>{S.showSD=e.target.checked;draw();});
  $("showTangent").addEventListener("change",e=>{S.showTangent=e.target.checked;draw();});
  $("showAxes").addEventListener("change",e=>{S.showAxes=e.target.checked;draw();});
  $("showAngle").addEventListener("change",e=>{S.showAngle=e.target.checked;draw();});
  $("themeBtn").addEventListener("click",()=>{
    S.theme=S.theme==="dark"?"light":"dark";
    document.documentElement.dataset.theme=S.theme;
    updateThemeBtn(); draw();
  });
  $("presets").addEventListener("click",e=>{
    const b=e.target.closest(".preset"); if(!b) return;
    S.kappa=Number(b.dataset.kappa); S.x0=Number(b.dataset.x); S.y0=Number(b.dataset.y);
    recompute();
  });
  $("downloadBtn").addEventListener("click",()=>{
    const blob=new Blob([JSON.stringify(scene,null,2)],{type:"application/json"});
    const url=URL.createObjectURL(blob);
    const a=document.createElement("a"); a.href=url; a.download="牛顿法场景.json"; a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1500);
  });
  let rt=0;
  window.addEventListener("resize",()=>{clearTimeout(rt);rt=setTimeout(()=>{setupCanvas();draw();},160);});
}

function buildStaticUI(){
  $("subtitle").textContent=scene.subtitle;
  $("checks").innerHTML=scene.checks.map(c=>
    '<li><div><div class="cn">'+c.name+'</div><div class="ce">'+c.expression+'</div></div>'+
    '<span class="cs '+c.status+'">'+c.status+'</span></li>').join("");
  $("stepList").innerHTML=scene.steps_text.map(s=>'<li><b>'+s.title+'</b>'+s.body+'</li>').join("");
  $("sceneJson").textContent=JSON.stringify(scene,null,2);
  $("presets").innerHTML=
    '<button class="preset" data-kappa="4" data-x="2.6" data-y="1.6">一般起点</button>'+
    '<button class="preset" data-kappa="4" data-x="2.6" data-y="0">起点在主轴（x）</button>'+
    '<button class="preset" data-kappa="4" data-x="0" data-y="1.6">起点在主轴（y）</button>';
}

document.documentElement.dataset.theme=S.theme;
updateThemeBtn();
buildStaticUI();
setupCanvas();
$("kappa").value=S.kappa.toFixed(1);
$("x0Range").value=S.x0.toFixed(2);
$("y0Range").value=S.y0.toFixed(2);
$("stepsRange").value=String(S.steps);
buildTable();
bind();
updateUI();
draw();
})();
</script>
</body>
</html>
"""
