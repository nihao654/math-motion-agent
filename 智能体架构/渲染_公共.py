"""渲染公共层：设计令牌、页面骨架、公共 JS 与通用侧栏。

目标：9 个手写渲染器不再各自复制 CSS 变量块、canvas 工具函数和主题逻辑。
渲染器只保留自己的数学绘制代码；页面外壳、主题、画布、拖拽、下载、通用面板
全部从这里取。

本模块不引入任何第三方库；生成的 HTML 仍是单文件、零依赖、可离线打开。
"""
from __future__ import annotations

import html as _html
import json
from typing import Any


# ---------------------------------------------------------------------------
# 设计令牌
# ---------------------------------------------------------------------------
_设计令牌 = r"""
:root, [data-theme="dark"]{
  --bg:#080c12; --panel:#101923; --panel-2:#0c141d;
  --ink:#e9f0f8; --muted:#93a4b8; --dim:#6b7c91; --line:rgba(148,163,184,.16);
  --accent:#59e3ff; --accent-soft:rgba(89,227,255,.12);
  --cyan:#59e3ff; --red:#ff6b6b; --ok:#49e0c2; --bad:#ff6b6b;
  --teal:#49e0c2; --teal-soft:rgba(73,224,194,.12);
  --amber:#c400ff; --amber-soft:rgba(196,0,255,.12);
  --grad:#ff6b6b; --tan:#8fc7ff;
  --omega:#59e3ff; --x1:#ff6b6b; --x2:#49e0c2;
  --glow-1:rgba(89,227,255,.07); --glow-2:rgba(196,0,255,.06);
  --canvas-glow:rgba(73,224,194,.04);
  --halo:#080c12; --shadow:0 30px 70px rgba(0,0,0,.42);
}
/* 学术亮色：纸白底、NPG 深蓝主数据、青绿支持、灰蓝次组、砖红梯度。
   参考 Nature 系期刊常用的 NPG/ggsci 色板，去掉橙、棕、黄、紫。 */
[data-theme="light"]{
  --bg:#f7f8fa; --panel:#ffffff; --panel-2:#f1f4f7;
  --ink:#17222e; --muted:#556675; --dim:#8493a3; --line:rgba(23,34,46,.14);
  --accent:#3c5488; --accent-soft:rgba(60,84,136,.10);
  --cyan:#4dbbd5; --red:#b2182b; --ok:#00a087; --bad:#b2182b;
  --teal:#00a087; --teal-soft:rgba(0,160,135,.10);
  --amber:#00a087; --amber-soft:rgba(0,160,135,.10);
  --grad:#b2182b; --tan:#4dbbd5;
  --omega:#3c5488; --x1:#b2182b; --x2:#00a087;
  --glow-1:rgba(60,84,136,.04); --glow-2:rgba(0,160,135,.03);
  --canvas-glow:rgba(60,84,136,.03);
  --halo:#f7f8fa; --shadow:0 10px 30px rgba(23,34,46,.07);
}
"""


def 设计令牌CSS(扩展变量: str = "") -> str:
    """返回暗色 + 亮色变量块；扩展变量用于覆盖页面主色等。"""
    return _设计令牌 + ("\n" + 扩展变量.strip() + "\n" if 扩展变量.strip() else "")


_基础CSS = r"""
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  min-height:100vh; color:var(--ink);
  background:
    radial-gradient(1100px 600px at 8% -8%, var(--glow-1), transparent 60%),
    radial-gradient(900px 560px at 94% 2%, var(--glow-2), transparent 62%),
    var(--bg);
  font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,-apple-system,sans-serif;
  -webkit-font-smoothing:antialiased;
}
body::before{
  content:""; position:fixed; inset:0; pointer-events:none; opacity:.32;
  background-image:radial-gradient(var(--line) .6px, transparent .6px);
  background-size:26px 26px; mask-image:linear-gradient(to bottom, #000, transparent 72%);
}
[data-theme="light"] body::before{opacity:.10}
.wrap{max-width:1460px; margin:0 auto; padding:30px 26px 60px; position:relative}
.top{display:flex; justify-content:space-between; gap:24px; align-items:flex-start; margin-bottom:22px}
.kicker{font-size:12px; letter-spacing:.22em; color:var(--muted); text-transform:uppercase; margin-bottom:10px}
h1{margin:0 0 10px; font-size:clamp(26px,3vw,40px); line-height:1.2;
  font-family:"Noto Serif SC","Songti SC","SimSun",serif; font-weight:700}
h1 em{font-style:normal; color:var(--accent)}
.sub{margin:0; max-width:920px; color:var(--muted); font-size:14.5px; line-height:1.8}
.top-actions{display:flex; gap:9px; flex-wrap:wrap; justify-content:flex-end; align-items:flex-start}
.theme-btn,.nav-btn{
  flex:0 0 auto; border:1px solid var(--line); background:var(--panel); color:var(--ink);
  border-radius:999px; padding:10px 15px; font-size:13px; cursor:pointer; white-space:nowrap;
  box-shadow:0 6px 20px rgba(0,0,0,.12); transition:.2s; text-decoration:none; display:inline-block;
}
.theme-btn:hover,.nav-btn:hover{border-color:var(--accent); transform:translateY(-1px)}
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
.btn:hover{border-color:var(--accent); background:var(--accent-soft)}
.btn.primary{border-color:var(--accent); background:var(--accent-soft)}
.btn.primary:hover{filter:brightness(1.12)}
.canvas-wrap{border-radius:16px; border:1px solid var(--line); overflow:hidden;
  background:radial-gradient(520px 360px at 50% 45%, var(--canvas-glow), transparent 72%), var(--panel-2)}
canvas{display:block; width:100%; height:auto; touch-action:none}
.caption{margin:11px 4px 4px; color:var(--muted); font-size:13.5px; line-height:1.75; min-height:44px}
.caption b{color:var(--ink); font-weight:600}
.legend{display:flex; flex-wrap:wrap; gap:8px 16px; margin:7px 4px 0; color:var(--muted); font-size:12px}
.legend span{display:inline-flex; align-items:center; gap:7px}
.swatch{width:16px; height:4px; border-radius:2px; display:inline-block}
.dot-sw{width:9px; height:9px; border-radius:50%; display:inline-block}
.steps{display:flex; gap:6px; flex-wrap:wrap}
.step-chip{display:inline-flex; align-items:center; gap:7px; border:1px solid var(--line);
  background:transparent; color:var(--muted); border-radius:999px; padding:6px 11px 6px 7px;
  font-size:12.5px; cursor:pointer; transition:.18s}
.step-chip b{width:20px; height:20px; display:grid; place-items:center; border-radius:50%;
  background:rgba(148,163,184,.14); color:var(--ink); font-size:11px; font-weight:700}
.step-chip:hover{color:var(--ink); border-color:var(--accent)}
.step-chip.active{color:var(--ink); border-color:var(--accent); background:var(--accent-soft)}
.step-chip.active b{background:var(--accent); color:#071018}
.steps-card{padding:17px 20px 15px}
.steps-card h2{margin:0 0 13px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600}
.steps-card ol.steps-list{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:13px 26px; margin:0; padding:0; list-style:none; counter-reset:s}
.steps-card ol.steps-list li{counter-increment:s; position:relative; padding:0 0 0 40px; font-size:12.8px; color:var(--muted); line-height:1.72}
.steps-card ol.steps-list li::before{content:counter(s); position:absolute; left:0; top:0; width:25px; height:25px;
  border-radius:50%; border:1px solid var(--line); display:grid; place-items:center; font-size:11.5px; color:var(--muted);
  background:rgba(148,163,184,.05)}
.steps-card ol.steps-list li.active::before{background:var(--accent); border-color:var(--accent); color:#071018}
.steps-card b{display:block; color:var(--ink); font-weight:600; margin-bottom:2px}
.tablecard{padding:14px 16px 12px; min-width:0}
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
table.iter tbody tr.active td{color:var(--ink); background:var(--accent-soft)}
table.iter tbody tr.active td:first-child{color:var(--accent); font-weight:700}
.mapcard{padding:15px 16px 12px}
.maphead{display:flex; justify-content:space-between; gap:12px; align-items:baseline; margin:0 4px 8px}
.maphead h2{margin:0; font-size:14px; letter-spacing:.06em; color:var(--muted); font-weight:600}
.maphead span{font-size:11.5px; color:var(--dim); text-align:right}
.panel{display:grid; gap:16px}
.panel .card{padding:17px 17px 16px}
.panel h2{margin:0 0 12px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600}
.control-row{display:grid; grid-template-columns:56px minmax(0,1fr) 64px; gap:9px; align-items:center; font-size:12.5px; color:var(--muted); margin-bottom:9px}
.control-row output{text-align:right; color:var(--ink); font-variant-numeric:tabular-nums}
input[type=range]{width:100%; accent-color:var(--accent); cursor:pointer}
.presets{display:flex; flex-wrap:wrap; gap:6px; margin:2px 0 11px}
.preset{border:1px solid var(--line); background:transparent; color:var(--muted); border-radius:999px;
  padding:5px 10px; font-size:11.5px; cursor:pointer; transition:.18s}
.preset:hover{color:var(--ink); border-color:var(--accent)}
.preset.active{color:var(--ink); border-color:var(--accent); background:var(--accent-soft)}
.row{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
.过程控件{display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin:12px 4px 0;
  padding:10px 12px; border:1px solid var(--line); border-radius:12px; background:rgba(148,163,184,.05)}
.过程控件 input[type=range]{flex:1; min-width:180px}
.过程标签{font-size:12px; color:var(--muted); white-space:nowrap}
.过程读数{font-size:12px; color:var(--ink); font-variant-numeric:tabular-nums; white-space:nowrap}
.seg{display:inline-flex; border:1px solid var(--line); border-radius:10px; padding:3px; gap:3px; margin:2px 0 10px}
.seg button{border:0; background:transparent; color:var(--muted); padding:6px 12px; border-radius:7px; font-size:12.5px; cursor:pointer}
.seg button.active{background:var(--accent-soft); color:var(--ink)}
.seg button:disabled{opacity:.35; cursor:default}
.toggles{display:grid; gap:6px; margin:10px 0 12px; font-size:12.5px; color:var(--muted)}
.toggles label{display:flex; align-items:center; gap:8px; cursor:pointer}
.toggles input{accent-color:var(--accent)}
.kv{display:grid; grid-template-columns:118px minmax(0,1fr); gap:5px 10px; font-size:12.5px; line-height:1.65}
.kv dt{color:var(--dim)}
.kv dd{margin:0; color:var(--ink); font-family:"Cambria Math","STIX Two Math",serif; font-variant-numeric:tabular-nums; overflow-wrap:anywhere}
.kv dd .pos{color:var(--accent)}
.kv dd .neg{color:var(--bad)}
ul.checks{list-style:none; margin:0; padding:0; display:grid; gap:9px}
ul.checks li{display:grid; grid-template-columns:minmax(0,1fr) auto; gap:4px 10px; padding-bottom:9px; border-bottom:1px dashed var(--line)}
ul.checks li:last-child{border-bottom:0; padding-bottom:0}
ul.checks .cn{font-size:12.5px; color:var(--ink)}
ul.checks .ce{font-size:11px; color:var(--dim); font-family:"Cambria Math","STIX Two Math",serif}
ul.checks .cs{font-size:11px; align-self:start; padding:2px 8px; border-radius:999px; border:1px solid var(--line); color:var(--accent)}
ul.checks .cs.失败{color:var(--bad); border-color:rgba(248,113,113,.4)}
.definition p,.explain p,.param p,.multi p,.linkcard p{margin:0; color:var(--muted); font-size:12.8px; line-height:1.8}
.definition code,.explain code,.param code{
  font-family:"Cambria Math","STIX Two Math",monospace; color:var(--ink);
  background:rgba(148,163,184,.07); border:1px solid var(--line); border-radius:6px; padding:1px 5px;
}
.notes{margin-top:22px}
.notes-grid{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:22px; align-items:start}
.notes .card{padding:18px 20px 17px}
.notes .param{grid-row:span 2}
.notes h2{margin:0 0 11px; font-size:14px; letter-spacing:.08em; color:var(--muted); font-weight:600}
.notes p{margin:0; color:var(--muted); font-size:12.8px; line-height:1.8}
.notes p b{color:var(--ink)}
.formula{margin:9px 0; padding:10px 12px; border:1px solid var(--line); border-radius:10px;
  background:rgba(0,0,0,.14); font-family:"Cambria Math","STIX Two Math",monospace;
  color:var(--ink); font-size:12.5px; line-height:1.9; white-space:pre-wrap}
.notes .tag,.multi .tag{display:inline-block; font-size:11px; padding:2px 8px; border-radius:999px; border:1px solid var(--line);
  color:var(--accent); margin-right:6px; font-family:"Cambria Math","STIX Two Math",serif}
.circle-box{display:grid; grid-template-columns:190px minmax(0,1fr); gap:12px; align-items:center; margin-top:10px}
.circle-box svg{width:190px; height:auto; border:1px solid var(--line); border-radius:12px; background:rgba(148,163,184,.03)}
.circle-box p{margin:0}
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
  .notes .param{grid-row:auto}
}
@media (max-width:640px){
  .kv{grid-template-columns:104px minmax(0,1fr)}
  .steps-card ol.steps-list{grid-template-columns:1fr}
  .stage-title{font-size:11px}
  .step-chip{font-size:11.5px; padding:5px 8px 5px 6px}
  .step-chip b{width:18px;height:18px}
  .circle-box{grid-template-columns:1fr}
  .circle-box svg{width:100%}
}
"""


# 简略档：只保留图形与最小交互；说明、读数、步骤、主题、动画、高级控件全部隐藏。
简略档CSS = r"""
/* 简略档：一屏布局，禁止纵向滚动 */
html[data-mode="简略"], html[data-mode="简略"] body{
  height:100%; overflow:hidden;
}
[data-mode="简略"] body{min-height:0}
[data-mode="简略"] .wrap{
  height:100vh; max-width:none; padding:10px 14px 8px;
  display:flex; flex-direction:column; gap:6px;
}
[data-mode="简略"] .top{
  flex:0 0 auto; margin:0; align-items:center; gap:10px;
}
[data-mode="简略"] .kicker{display:none !important}
[data-mode="简略"] h1{
  font-size:clamp(18px,2.2vw,28px); line-height:1.15; margin:0 0 2px;
}
[data-mode="简略"] .sub{
  font-size:12px; line-height:1.45; margin:0; max-width:none;
  display:-webkit-box; -webkit-line-clamp:1; -webkit-box-orient:vertical;
  overflow:hidden;
}
[data-mode="简略"] .top-actions{gap:6px}
[data-mode="简略"] .nav-btn{padding:6px 10px; font-size:11.5px}
[data-mode="简略"] .app{
  display:flex; flex:1 1 auto; min-height:0; gap:0; align-items:stretch;
}
[data-mode="简略"] .left-col{
  flex:1 1 auto; min-height:0; height:100%; display:flex;
  flex-direction:column; gap:0;
}
[data-mode="简略"] .stage{
  flex:1 1 auto; min-height:0; height:100%; display:flex; flex-direction:column;
  padding:8px 10px; border-radius:14px;
}
[data-mode="简略"] .stagebar{display:none !important}
[data-mode="简略"] .canvas-wrap{
  flex:1 1 auto; min-height:0; display:flex;
  align-items:center; justify-content:center; border-radius:12px;
}
[data-mode="简略"] .canvas-wrap canvas{
  width:100% !important; height:100% !important;
  max-height:100%; aspect-ratio:auto !important;
}
[data-mode="简略"] .过程控件{
  flex:0 0 auto; margin:8px 0 0; padding:8px 10px; gap:8px;
}
[data-mode="简略"] .过程控件 input[type=range]{min-width:120px}
[data-mode="简略"] .caption,
[data-mode="简略"] footer{display:none !important}
[data-mode="简略"] .说明面板,
[data-mode="简略"] .读数面板,
[data-mode="简略"] .panel { display: none !important; }
[data-mode="简略"] .参数控件,
[data-mode="简略"] .高级控件,
[data-mode="简略"] .主题按钮 { display: none !important; }
"""


def 页面骨架(
    *,
    标题: str,
    主体HTML: str,
    附加CSS: str = "",
    脚本: str = "",
    场景: dict[str, Any] | None = None,
    档位: str = "精致",
    眉标: str = "",
    主标题HTML: str = "",
    副标题: str = "",
    顶部动作: str = "",
    页脚: str = "",
    扩展变量: str = "",
) -> str:
    """组装单文件 HTML：设计令牌 + 公共 CSS + 附加 CSS + 场景 JSON + 公共 JS + 页面脚本。"""
    安全标题 = _html.escape(标题)
    场景JSON = ""
    if 场景 is not None:
        场景JSON = json.dumps(场景, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    主标题 = 主标题HTML or 安全标题
    顶部 = f'<div class="top-actions">{顶部动作}</div>' if 顶部动作 else ""
    脚 = f"<footer>{页脚}</footer>" if 页脚 else ""
    return (
        '<!DOCTYPE html>\n'
        f'<html lang="zh-CN" data-theme="dark" data-mode="{_html.escape(档位)}">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{安全标题}</title>\n"
        "<style>\n"
        f"{设计令牌CSS(扩展变量)}\n"
        f"{_基础CSS}\n"
        f"{简略档CSS}\n"
        f"{附加CSS.strip()}\n"
        "</style>\n"
        "</head>\n"
        "<body>\n"
        '<div class="wrap">\n'
        '  <header class="top">\n'
        "    <div>\n"
        f'      <div class="kicker">{眉标}</div>\n'
        f"      <h1>{主标题}</h1>\n"
        f'      <p class="sub" id="subtitle">{副标题}</p>\n'
        "    </div>\n"
        f"    {顶部}\n"
        "  </header>\n"
        f"{主体HTML.strip()}\n"
        f"  {脚}\n"
        "</div>\n"
        f'<script type="application/json" id="scene-data">{场景JSON}</script>\n'
        f"<script>{公共JS}</script>\n"
        f"<script>{脚本}</script>\n"
        "</body>\n"
        "</html>\n"
    )


def 过程控件HTML(过程: dict[str, Any] | None) -> str:
    """只有视图模型带“过程”时才生成播放/进度条。"""
    if not 过程:
        return ""
    标签 = _html.escape(str(过程.get("标签", "起点")))
    末标签 = _html.escape(str(过程.get("末标签", "终点")))
    总步数 = int(过程.get("总步数", 1))
    return (
        '<div class="过程控件">\n'
        '  <button class="btn" id="playBtn" type="button">▶ 播放</button>\n'
        f'  <span class="过程标签">{标签}</span>\n'
        '  <input type="range" id="progress" min="0" max="1" step="0.001" value="0">\n'
        f'  <span class="过程标签">{末标签}</span>\n'
        f'  <output class="过程读数" id="progressOut">0 / {总步数}</output>\n'
        "</div>"
    )


def 通用侧栏HTML(*, 说明: str = "独立核验", 补充HTML: str = "") -> str:
    """通用右侧栏：独立核验 + Scene JSON 下载。放在各渲染器的 aside 中。"""
    return (
        '      <section class="card 说明面板">\n'
        f"        <h2>{说明}</h2>\n"
        '        <ul class="checks" id="checks"></ul>\n'
        f"        {补充HTML}\n"
        "      </section>\n"
        '      <details class="card 说明面板">\n'
        "        <summary>Scene JSON（已核验，可下载）</summary>\n"
        '        <pre id="sceneJson"></pre>\n'
        '        <button class="btn" id="downloadBtn" type="button">下载 Scene JSON</button>\n'
        "      </details>"
    )


# ---------------------------------------------------------------------------
# 公共 JS：工具函数 + 画布 + 主题 + 拖拽 + 通用面板
# ---------------------------------------------------------------------------
公共JS: str = r"""
/* ===== 渲染公共层 ===== */
const $ = (id) => document.getElementById(id);
const D2R = Math.PI / 180, R2D = 180 / Math.PI;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const fmt = (x, n = 4) => (Math.abs(x) < 5e-16 ? 0 : x).toFixed(n);
const V = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1]],
  sub: (a, b) => [a[0] - b[0], a[1] - b[1]],
  mul: (a, s) => [a[0] * s, a[1] * s],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1],
  len: (a) => Math.hypot(a[0], a[1]),
  unit: (a) => { const n = Math.hypot(a[0], a[1]) || 1; return [a[0] / n, a[1] / n]; }
};

/* 主题光晕色缓存：切换主题时由 应用主题 清空 */
let __光晕缓存 = null;
function 光晕色() {
  if (__光晕缓存 === null) {
    __光晕缓存 = getComputedStyle(document.documentElement).getPropertyValue("--halo").trim() || "#080c12";
  }
  return __光晕缓存;
}

/* 颜色插值：两个 RGB 数组之间线性混合 */
function mix(a, b, t) {
  return [Math.round(a[0] + (b[0] - a[0]) * t), Math.round(a[1] + (b[1] - a[1]) * t), Math.round(a[2] + (b[2] - a[2]) * t)];
}

/* 带描边的画布文字：保证在深浅背景上都可读 */
function txt(ctx, s, x, y, color, size, align, weight) {
  ctx.save();
  ctx.font = (weight || 600) + " " + (size || 12) + 'px "Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif';
  ctx.textAlign = align || "left";
  ctx.textBaseline = "middle";
  ctx.lineWidth = 4;
  ctx.strokeStyle = 光晕色();
  ctx.strokeText(s, x, y);
  ctx.fillStyle = color;
  ctx.fillText(s, x, y);
  ctx.restore();
}

/* 二维箭头：从 a 画到 b，head 为箭头长度上限 */
function arrow(ctx, a, b, color, width, head) {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
  if (L < 1) return;
  const ux = dx / L, uy = dy / L, h = Math.min(head || 10, L * .45);
  const bx = b[0] - ux * h, by = b[1] - uy * h, nx = -uy, ny = ux;
  ctx.save();
  ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = width; ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(bx, by); ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(b[0], b[1]); ctx.lineTo(bx + nx * h * .5, by + ny * h * .5); ctx.lineTo(bx - nx * h * .5, by - ny * h * .5);
  ctx.closePath(); ctx.fill();
  ctx.restore();
}

/* 实心圆点；halo 为可选的描边色 */
function dot(ctx, P, r, color, halo) {
  ctx.save();
  ctx.beginPath(); ctx.arc(P[0], P[1], r, 0, Math.PI * 2);
  ctx.fillStyle = color; ctx.fill();
  if (halo) { ctx.strokeStyle = halo; ctx.lineWidth = 2; ctx.stroke(); }
  ctx.restore();
}

/* 折线路径：toS 把数据坐标转成屏幕坐标 */
function path2D(ctx, pts, toS, close) {
  ctx.beginPath();
  for (let i = 0; i < pts.length; i++) {
    const P = toS(pts[i][0], pts[i][1]);
    if (i === 0) ctx.moveTo(P[0], P[1]); else ctx.lineTo(P[0], P[1]);
  }
  if (close) ctx.closePath();
}

/* 直角标记：以 origin 为顶点，u、v 为两条单位边方向 */
function drawRight(c, origin, u, v, color) {
  const s = 12;
  const A = [origin[0] + u[0] * s, origin[1] + u[1] * s];
  const B = [origin[0] + (u[0] + v[0]) * s, origin[1] + (u[1] + v[1]) * s];
  const C = [origin[0] + v[0] * s, origin[1] + v[1] * s];
  c.save();
  c.strokeStyle = color; c.lineWidth = 1.2; c.globalAlpha = .85;
  c.beginPath(); c.moveTo(A[0], A[1]); c.lineTo(B[0], B[1]); c.lineTo(C[0], C[1]); c.stroke();
  c.restore();
}

/* 上标数字：0 → ⁰ */
function sup(n) {
  const map = { 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
  return String(n).split("").map(ch => map[ch] || ch).join("");
}

/* 三维相机：视角 {yaw,pitch,zF}；范围 [[xmin,xmax],[ymin,ymax],[zmin,zmax]] */
function 三维相机(W, H, 视角, 范围, 选项) {
  const o = 选项 || {};
  const cy = Math.cos(视角.yaw), sy = Math.sin(视角.yaw);
  const cp = Math.cos(视角.pitch), sp = Math.sin(视角.pitch);
  const zf = 视角.zF;
  const xs = [], ys = [];
  for (const x of 范围[0]) for (const y of 范围[1]) for (const z of 范围[2]) {
    const xr = x * cy - y * sy, yr = x * sy + y * cy;
    xs.push(xr); ys.push(yr * sp - z * zf * cp);
  }
  const minX = Math.min(...xs), maxX = Math.max(...xs);
  const minY = Math.min(...ys), maxY = Math.max(...ys);
  const 边距 = o.边距 || [100, 90], 最小跨度 = o.最小跨度 || 0.5;
  const scale = Math.min((W - 边距[0]) / (maxX - minX + 最小跨度), (H - 边距[1]) / (maxY - minY + 最小跨度));
  return { scale, cx: W / 2 - (minX + maxX) / 2 * scale, cyS: H / 2 - (minY + maxY) / 2 * scale, cy, sy, cp, sp, zf };
}

/* 三维点投影到屏幕 */
function 三维投影(x, y, z, c) {
  const xr = x * c.cy - y * c.sy, yr = x * c.sy + y * c.cy;
  return [c.cx + xr * c.scale, c.cyS + (yr * c.sp - z * c.zf * c.cp) * c.scale];
}

/* 三维深度：画家算法排序用，越大越远 */
function 三维深度(x, y, z, c) {
  const yr = x * c.sy + y * c.cy;
  return yr * c.cp + z * c.zf * c.sp;
}

/* 曲面网格求值：XS/YS 为坐标数组，求值(x,y) 返回 z；返回 {ZS, 最大值} */
function 曲面网格(XS, YS, 求值) {
  const ZS = [];
  let 最大值 = -Infinity;
  for (let j = 0; j < YS.length; j++) {
    const row = [];
    for (let i = 0; i < XS.length; i++) {
      const z = 求值(XS[i], YS[j]);
      row.push(z);
      if (z > 最大值) 最大值 = z;
    }
    ZS.push(row);
  }
  return { ZS, 最大值 };
}

/* 曲面四边形：按重心深度从远到近排序，供画家算法使用 */
function 曲面四边形(XS, YS, ZS, c, 颜色) {
  const quads = [];
  for (let i = 0; i < XS.length - 1; i++) {
    for (let j = 0; j < YS.length - 1; j++) {
      const z = (ZS[j][i] + ZS[j][i + 1] + ZS[j + 1][i] + ZS[j + 1][i + 1]) / 4;
      const xm = (XS[i] + XS[i + 1]) / 2, ym = (YS[j] + YS[j + 1]) / 2;
      const P = [
        三维投影(XS[i], YS[j], ZS[j][i], c),
        三维投影(XS[i + 1], YS[j], ZS[j][i + 1], c),
        三维投影(XS[i + 1], YS[j + 1], ZS[j + 1][i + 1], c),
        三维投影(XS[i], YS[j + 1], ZS[j + 1][i], c)
      ];
      quads.push({ P, d: 三维深度(xm, ym, z, c), color: 颜色(z) });
    }
  }
  quads.sort((a, b) => b.d - a.d);
  return quads;
}

/* 绘制四边形面片（已排序） */
function 绘制四边形(ctx, quads) {
  for (const q of quads) {
    ctx.beginPath(); ctx.moveTo(q.P[0][0], q.P[0][1]);
    for (let k = 1; k < 4; k++) ctx.lineTo(q.P[k][0], q.P[k][1]);
    ctx.closePath(); ctx.fillStyle = q.color; ctx.fill();
  }
}

/* 二维网格与坐标轴：整数刻度、坐标轴、刻度数字、轴名 */
function 绘制二维网格(ctx, o) {
  const { W, H, toS, p, xMin, xMax, yMin, yMax } = o;
  ctx.save();
  ctx.strokeStyle = p.grid; ctx.lineWidth = .8;
  for (let x = Math.ceil(xMin); x <= Math.floor(xMax); x++) {
    const A = toS(x, yMin), B = toS(x, yMax);
    ctx.beginPath(); ctx.moveTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.stroke();
  }
  for (let y = Math.ceil(yMin); y <= Math.floor(yMax); y++) {
    const A = toS(xMin, y), B = toS(xMax, y);
    ctx.beginPath(); ctx.moveTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.stroke();
  }
  ctx.strokeStyle = o.axis || p.axis || p.baseLine || p.grid; ctx.lineWidth = 1;
  if (yMin <= 0 && 0 <= yMax) {
    const A = toS(xMin, 0), B = toS(xMax, 0);
    ctx.beginPath(); ctx.moveTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.stroke();
  }
  if (xMin <= 0 && 0 <= xMax) {
    const A = toS(0, yMin), B = toS(0, yMax);
    ctx.beginPath(); ctx.moveTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.stroke();
  }
  ctx.fillStyle = p.dim; ctx.font = '11px "Noto Sans SC",sans-serif'; ctx.textAlign = 'center';
  for (let x = Math.ceil(xMin); x <= Math.floor(xMax); x++) {
    if (x === 0) continue;
    const P = toS(x, 0);
    ctx.fillText(String(x), P[0], P[1] + 16);
  }
  ctx.textAlign = 'right';
  for (let y = Math.ceil(yMin); y <= Math.floor(yMax); y++) {
    if (y === 0) continue;
    const P = toS(0, y);
    ctx.fillText(String(y), P[0] - 6, P[1] + 4);
  }
  ctx.restore();
  if (o.xLabel) txt(ctx, o.xLabel, o.xLabelPos[0], o.xLabelPos[1], p.muted, 12, "center", 600);
  if (o.yLabel) txt(ctx, o.yLabel, o.yLabelPos[0], o.yLabelPos[1], p.muted, 12, "center", 600);
}

/* 播放器：统一 tick / play / pause / toggle 的调度 */
function 创建播放器(S, 每帧, 渲染) {
  function tick(ts) {
    if (!S.playing) return;
    if (!S.last) S.last = ts;
    const dt = Math.min(0.08, (ts - S.last) / 1000);
    S.last = ts;
    每帧(dt);
    if (渲染) 渲染();
    if (S.playing) S.raf = requestAnimationFrame(tick);
  }
  function play() {
    if (S.playing) return;
    S.playing = true; S.last = 0;
    if (渲染) 渲染();
    S.raf = requestAnimationFrame(tick);
  }
  function pause() {
    S.playing = false;
    if (S.raf) { cancelAnimationFrame(S.raf); S.raf = 0; }
    if (渲染) 渲染();
  }
  return { tick, play, pause, toggle: () => (S.playing ? pause() : play()) };
}

/* 过程状态：二维/三维引擎共用；进度 0..1 */
const 过程状态 = { 过程: null, 进度: 1, 播放中: false, raf: 0, last: 0, 已绑定: false };

/* 初始化播放 / 暂停 / 进度条 / 空格键；仅当视图模型带“过程”时生效 */
function 初始化过程(过程, 绘制) {
  if (过程状态.已绑定) return;
  过程状态.已绑定 = true;
  过程状态.过程 = 过程 || null;
  if (!过程) { 过程状态.进度 = 1; return; }
  过程状态.进度 = 0;
  const btn = $("playBtn"), bar = $("progress"), out = $("progressOut");
  if (!btn || !bar || !out) return;
  const N = Math.max(1, Number(过程.总步数) || 1);
  function 更新() {
    bar.value = String(过程状态.进度);
    const k = Math.floor(过程状态.进度 * N + 1e-9);
    out.textContent = (过程.模式 === "步进" ? "k = " : "t = ") + k + " / " + N;
    btn.textContent = 过程状态.播放中 ? "❚❚ 暂停" : "▶ 播放";
  }
  function 帧(ts) {
    if (!过程状态.播放中) return;
    if (!过程状态.last) 过程状态.last = ts;
    const dt = Math.min(0.08, (ts - 过程状态.last) / 1000);
    过程状态.last = ts;
    const 时长 = 过程.模式 === "步进" ? N * 0.6 : Math.max(6, Math.min(12, N * 0.06));
    过程状态.进度 = Math.min(1, 过程状态.进度 + dt / 时长);
    更新(); 绘制();
    if (过程状态.进度 >= 1) { 过程状态.播放中 = false; 更新(); return; }
    过程状态.raf = requestAnimationFrame(帧);
  }
  function 播放() {
    if (过程状态.播放中) return;
    if (过程状态.进度 >= 1) 过程状态.进度 = 0;
    过程状态.播放中 = true; 过程状态.last = 0;
    更新(); 过程状态.raf = requestAnimationFrame(帧);
  }
  function 暂停() {
    过程状态.播放中 = false;
    if (过程状态.raf) { cancelAnimationFrame(过程状态.raf); 过程状态.raf = 0; }
    更新();
  }
  btn.addEventListener("click", () => (过程状态.播放中 ? 暂停() : 播放()));
  bar.addEventListener("input", () => {
    过程状态.进度 = Number(bar.value);
    更新(); 绘制();
  });
  document.addEventListener("keydown", e => {
    if (e.code === "Space" && !(e.target instanceof HTMLInputElement)) {
      e.preventDefault();
      过程状态.播放中 ? 暂停() : 播放();
    }
  });
  更新();
}

/* 图元在进度 t 是否可见：缺省全程可见；带 止 时也用于“只显示当前帧” */
function 图元可见(元) {
  const a = 元.出现;
  if (!a) return true;
  const 起 = typeof a.起 === "number" ? a.起 : 0;
  const 止 = typeof a.止 === "number" ? a.止 : 1;
  return 过程状态.进度 + 1e-9 >= 起 && 过程状态.进度 - 1e-9 <= 止;
}

/* 折线按比例裁剪：ratio=0 返回空，ratio=1 返回全量 */
function 裁剪折线(pts, ratio) {
  if (ratio <= 0) return [];
  if (ratio >= 1) return pts;
  let 总长 = 0;
  const 段 = [];
  for (let i = 1; i < pts.length; i++) {
    const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    段.push(L); 总长 += L;
  }
  if (总长 <= 1e-12) return pts.slice(0, 1);
  let 目标 = 总长 * ratio, 已走 = 0;
  const out = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    if (已走 + 段[i - 1] >= 目标) {
      const f = (目标 - 已走) / (段[i - 1] || 1);
      out.push([pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f,
                pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f]);
      break;
    }
    已走 += 段[i - 1];
    out.push(pts[i]);
  }
  return out;
}

/* 三维坐标架：在 (x,y) 处画 x₁/x₂/z 三个方向 */
function 绘制坐标架(ctx, x, y, c, p) {
  const o = [x, y];
  const axes = [[1, 0, 0, "x₁"], [0, 1, 0, "x₂"], [0, 0, 1, "z"]];
  const scale = 26;
  ctx.save();
  ctx.lineWidth = 1.6; ctx.font = '600 11px "Noto Sans SC",sans-serif';
  for (const [ax, ay, az, label] of axes) {
    const XR = ax * c.cy - ay * c.sy, YR = ax * c.sy + ay * c.cy;
    const dx = XR * scale, dy = (YR * c.sp - az * c.zf * c.cp) * scale * 0.9;
    ctx.strokeStyle = label === "z" ? p.saddle : p.muted;
    ctx.beginPath(); ctx.moveTo(o[0], o[1]); ctx.lineTo(o[0] + dx, o[1] + dy); ctx.stroke();
    ctx.fillStyle = label === "z" ? p.saddle : p.muted;
    ctx.fillText(label, o[0] + dx * 1.18 - 4, o[1] + dy * 1.18 + 3);
  }
  ctx.restore();
}

/* 自适应当前容器尺寸，返回 [宽, 高, dpr] */
function 公共画布(canvas, ctx, aspect) {
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(320, rect.width || canvas.parentElement.clientWidth || 900);
  const h = Math.max(200, rect.height || w * aspect);
  const dpr = Math.min(2.5, window.devicePixelRatio || 1);
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return [w, h, dpr];
}

/* 拖拽旋转：视角对象需有 yaw / pitch；变化() 负责重绘 */
function 绑定拖拽旋转(canvas, 视角, 变化, 选项) {
  const o = 选项 || {};
  const sx = o.灵敏度X || 0.008, sy = o.灵敏度Y || 0.006;
  const minP = o.最小仰角 !== undefined ? o.最小仰角 : 0.14;
  const maxP = o.最大仰角 !== undefined ? o.最大仰角 : 1.22;
  let drag = null;
  canvas.addEventListener("pointerdown", e => {
    drag = { x: e.clientX, y: e.clientY };
    canvas.setPointerCapture && canvas.setPointerCapture(e.pointerId);
    canvas.style.cursor = "grabbing";
    e.preventDefault();
  });
  canvas.addEventListener("pointermove", e => {
    if (!drag) return;
    视角.yaw += (e.clientX - drag.x) * sx;
    视角.pitch = clamp(视角.pitch + (e.clientY - drag.y) * sy, minP, maxP);
    drag = { x: e.clientX, y: e.clientY };
    变化();
  });
  const end = () => { drag = null; canvas.style.cursor = "grab"; };
  canvas.addEventListener("pointerup", end);
  canvas.addEventListener("pointercancel", end);
}

/* 窗口缩放：去抖后调用回调 */
function 绑定窗口缩放(回调) {
  let t = 0;
  window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(回调, 160); });
}

/* 应用主题：改 data-theme、按钮文案，并清空光晕缓存 */
function 应用主题(S, btn) {
  document.documentElement.dataset.theme = S.theme;
  __光晕缓存 = null;
  if (btn) btn.textContent = S.theme === "dark" ? "☀ 亮色" : "☾ 暗色";
}

/* 绑定主题按钮；重绘() 负责重画所有画布 */
function 绑定主题(btn, S, 重绘) {
  if (!btn) return;
  btn.addEventListener("click", () => {
    S.theme = S.theme === "dark" ? "light" : "dark";
    应用主题(S, btn);
    重绘();
  });
}

/* 绑定 Scene JSON 下载 */
function 绑定下载(btn, scene, 文件名) {
  if (!btn) return;
  btn.addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(scene, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = 文件名 || "场景.json"; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
  });
}

/* 填充通用面板：副标题、核验列表、步骤列表、Scene JSON 预览 */
function 填充通用面板(scene, 步骤字段) {
  const steps = scene[步骤字段 || "steps"] || scene.steps || [];
  const sub = $("subtitle"); if (sub && scene.subtitle) sub.textContent = scene.subtitle;
  if ($("checks")) $("checks").innerHTML = (scene.checks || []).map(c =>
    '<li><div><div class="cn">' + c.name + '</div><div class="ce">' + (c.expression || "") + '</div></div>' +
    '<span class="cs ' + c.status + '">' + c.status + '</span></li>').join("");
  if ($("stepList")) $("stepList").innerHTML = steps.map(s => '<li><b>' + s.title + '</b>' + s.body + '</li>').join("");
  if ($("sceneJson")) $("sceneJson").textContent = JSON.stringify(scene, null, 2);
}
"""
