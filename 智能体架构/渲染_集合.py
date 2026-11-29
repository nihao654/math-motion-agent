"""通用集合可视化渲染器。

一个渲染器处理多种集合题型：
- 1–3 个集合的维恩图（元素落在不同区域，结果高亮）
- 任意集合的元素卡片
- 笛卡尔积网格
- 关系有向图
- 幂集 Hasse 图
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
    --bg:#f7f8fa;--panel:#fff;--panel2:#f1f4f7;--line:#d7dfe7;
    --text:#1b2733;--muted:#556675;--ink:#17222e;--blue:#3c5488;
    --teal:#00a087;--gold:#007a68;--green:#007a68;--red:#b2182b;
    --chip:#fff;--chip-line:#cfd9e3;--result:#eaf6f3;--result-line:#007a68;
  }
  body.dark{
    --bg:#080c12;--panel:#101923;--panel2:#0c141d;--line:rgba(148,163,184,.16);
    --text:#e9f0f8;--muted:#93a4b8;--ink:#e9f0f8;--blue:#59e3ff;
    --teal:#49e0c2;--gold:#8fc7ff;--green:#49e0c2;--red:#ff6b6b;
    --chip:#16243a;--chip-line:#314666;--result:rgba(73,224,194,.12);--result-line:#49e0c2;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);
    font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;line-height:1.6;
    transition:background .2s,color .2s}
  header{padding:22px 28px 14px;border-bottom:1px solid var(--line);
    background:radial-gradient(ellipse at 15% 0%,rgba(44,201,184,.14),transparent 55%),
               radial-gradient(ellipse at 90% 10%,rgba(122,156,255,.12),transparent 50%),#07101d;
    color:#fff}
  body.dark header{background:radial-gradient(ellipse at 15% 0%,rgba(73,224,194,.14),transparent 55%),
               radial-gradient(ellipse at 90% 10%,rgba(89,227,255,.12),transparent 50%),#07101d}
  body:not(.dark) header{background:radial-gradient(ellipse at 15% 0%,rgba(0,160,135,.07),transparent 55%),
               radial-gradient(ellipse at 90% 10%,rgba(60,84,136,.06),transparent 50%),#ffffff;
    color:var(--text)}
  body:not(.dark) header .eyebrow{color:var(--teal)}
  body:not(.dark) header h1{color:var(--ink)}
  body:not(.dark) header p{color:var(--muted)}
  body:not(.dark) header .theme{border-color:var(--line);background:var(--panel);color:var(--ink)}
  body:not(.dark) header .expression{background:var(--panel2);border-color:var(--line);color:var(--ink)}
  .header-top{display:flex;justify-content:space-between;gap:16px;align-items:flex-start}
  .eyebrow{font-size:11px;letter-spacing:.2em;color:#9fe8dd;font-weight:800}
  h1{margin:5px 0 3px;font-size:24px;color:#fff}
  header p{margin:0;color:#c9d9ef;font-size:13px;max-width:900px}
  .theme{border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.12);color:#fff;
    border-radius:999px;padding:7px 13px;cursor:pointer;font:inherit;font-size:12px;white-space:nowrap}
  .expression{margin-top:13px;display:inline-block;background:rgba(255,255,255,.12);
    border:1px solid rgba(255,255,255,.24);border-radius:10px;padding:7px 13px;
    font:600 15px ui-monospace,Consolas,monospace;color:#fff}
  main{display:grid;grid-template-columns:minmax(0,1fr) 350px;gap:16px;padding:16px;
    max-width:1360px;margin:0 auto;align-items:start}
  .stage,.card,details{background:var(--panel);border:1px solid var(--line);border-radius:16px;
    box-shadow:0 16px 42px rgba(0,0,0,.16)}
  body:not(.dark) .stage,body:not(.dark) .card,body:not(.dark) details{box-shadow:0 6px 22px rgba(30,50,80,.06)}
  .stage{padding:10px}
  .canvas-wrap{position:relative;border-radius:12px;overflow:hidden;background:var(--panel2);min-height:480px}
  #diagram{width:100%;min-height:480px;display:flex;align-items:center;justify-content:center}
  #diagram svg{width:100%;height:auto;display:block}
  .badge{position:absolute;left:12px;top:12px;color:var(--teal);font-size:12px;
    background:var(--panel);border:1px solid var(--line);padding:4px 10px;border-radius:999px}
  aside{display:flex;flex-direction:column;gap:13px}
  .card{padding:14px 16px}
  .card h2{margin:0 0 8px;font-size:12px;color:var(--muted);letter-spacing:.08em}
  .result-expr{font:600 13px ui-monospace,Consolas,monospace;color:var(--blue);margin-bottom:5px}
  .result-main{font:700 18px ui-monospace,Consolas,monospace;color:var(--ink);word-break:break-word}
  .result-note{font-size:11px;color:var(--muted);margin-top:5px}
  .set-row{display:flex;gap:8px;align-items:flex-start;padding:6px 0;border-bottom:1px solid var(--line)}
  .set-row:last-child{border-bottom:0}
  .set-name{font:800 13px ui-monospace,Consolas,monospace;color:var(--ink);min-width:28px}
  .chips{display:flex;gap:5px;flex-wrap:wrap}
  .chip{display:inline-block;padding:1px 7px;border-radius:7px;background:var(--chip);
    border:1px solid var(--chip-line);font:12px ui-monospace,Consolas,monospace;color:var(--text)}
  .chip.result{background:var(--result);border-color:var(--result-line);color:var(--green);font-weight:700}
  .check{display:flex;justify-content:space-between;gap:8px;padding:5px 0;border-bottom:1px solid var(--line);font-size:12px}
  .check:last-child{border-bottom:0}
  .check span{color:var(--muted)}
  .check strong{color:var(--ink);text-align:right;font-family:ui-monospace,Consolas,monospace;font-size:11px}
  .check.failed strong{color:var(--red)}
  .step{display:flex;gap:8px;padding:7px 0;border-bottom:1px solid var(--line);font-size:12px}
  .step:last-child{border-bottom:0}
  .step .n{width:20px;height:20px;border-radius:50%;background:var(--panel2);border:1px solid var(--line);
    display:grid;place-items:center;font:800 10px ui-monospace,Consolas,monospace;color:var(--muted);flex:none}
  .step strong{display:block;color:var(--ink);font-size:12px}
  .step p{margin:1px 0 0;color:var(--muted);font-size:11.5px}
  details{padding:10px 13px}
  summary{cursor:pointer;color:var(--teal);font-size:13px;font-weight:700}
  pre{white-space:pre-wrap;word-break:break-word;font:11px/1.5 ui-monospace,Consolas,monospace;
    background:var(--panel2);color:var(--text);padding:12px;border-radius:8px;max-height:300px;overflow:auto;
    border:1px solid var(--line)}
  .download{margin-top:8px;width:100%}
  button.dl{border:1px solid var(--line);background:var(--panel2);color:var(--text);
    padding:7px 13px;border-radius:8px;cursor:pointer;font:inherit;font-size:12px}
  button.dl:hover{border-color:var(--blue);color:var(--blue)}
  .small{font-size:11px;color:var(--muted)}
  .element-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:11px;padding:18px}
  .element-card{border:1px solid var(--line);border-radius:12px;padding:12px;background:var(--panel)}
  .element-card h3{margin:0 0 6px;font-size:14px;color:var(--ink)}
  .product-table{border-collapse:collapse;margin:18px auto;font-size:13px}
  .product-table th,.product-table td{border:1px solid var(--line);padding:7px 10px;text-align:center;
    font-family:ui-monospace,Consolas,monospace}
  .product-table th{background:var(--panel2);color:var(--ink)}
  .product-table td.result{background:var(--result);color:var(--green);font-weight:700}
  .lattice-note{font-size:12px;color:var(--muted);text-align:center;padding:10px}
  @media(max-width:1000px){main{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
  <div class="header-top">
    <div>
      <div class="eyebrow">MATH MOTION · SET THEORY</div>
      <h1 id="title">__TITLE__</h1>
      <p id="subtitle"></p>
    </div>
    <button class="theme" id="themeToggle">暗色</button>
  </div>
  <div class="expression" id="expression"></div>
</header>
<main>
  <section class="stage">
    <div class="canvas-wrap">
      <div id="diagram"></div>
      <div class="badge" id="badge">集合图</div>
    </div>
  </section>
  <aside>
    <div class="card">
      <h2>结果</h2>
      <div class="result-expr" id="resultExpr"></div>
      <div class="result-main" id="resultMain"></div>
      <div class="result-note" id="resultNote"></div>
    </div>
    <div class="card">
      <h2>集合</h2>
      <div id="setList"></div>
    </div>
    <div class="card">
      <h2>程序核验</h2>
      <div id="checks"></div>
    </div>
    <div class="card">
      <h2>步骤</h2>
      <div id="steps"></div>
    </div>
    <details>
      <summary>查看场景 JSON</summary>
      <pre id="jsonView"></pre>
      <button class="dl download" id="download">下载 scene.json</button>
    </details>
  </aside>
</main>
<script>
const SCENE = __SCENE_JSON__;
const NS = "http://www.w3.org/2000/svg";
const $ = id => document.getElementById(id);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g,
  c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let theme = SCENE.theme || new URLSearchParams(location.search).get("theme") || "light";

function applyTheme(){
  document.body.classList.toggle("dark", theme === "dark");
  $("themeToggle").textContent = theme === "dark" ? "亮色" : "暗色";
  localStorage.setItem("mm-set-theme", theme);
}
applyTheme();
$("title").textContent = SCENE.title || "集合可视化";
$("subtitle").textContent = SCENE.subtitle || "输入任意有限集合题，自动解析运算并选择图形。";
$("expression").textContent = SCENE.expression || "";
$("badge").textContent = ({
  venn:"维恩图", elements:"元素卡片", product:"笛卡尔积", relation:"关系图",
  lattice:"幂集格", numberline:"数轴"
}[SCENE.diagram] || "集合图");

function svg(tag, attrs={}, textContent){
  const el = document.createElementNS(NS, tag);
  for (const [k,v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  if (textContent != null) el.textContent = textContent;
  return el;
}
function chipWidth(text){ return Math.max(30, 12 + String(text).length * 8); }
function addChip(parent, text, x, y, result){
  const w = chipWidth(text), h = 22;
  const g = svg("g", {class: result ? "chip-g result" : "chip-g"});
  g.appendChild(svg("rect", {x:x-w/2, y:y-h/2, width:w, height:h, rx:7,
    fill: result ? "var(--result)" : "var(--chip)",
    stroke: result ? "var(--result-line)" : "var(--chip-line)", "stroke-width":1}));
  const t = svg("text", {x:x, y:y+4, "text-anchor":"middle",
    "font-size":12, "font-family":"Microsoft YaHei, PingFang SC, sans-serif",
    fill: result ? "var(--green)" : "var(--text)"}, text);
  g.appendChild(t); parent.appendChild(g);
}
function resultSet(){
  if (SCENE.result_type !== "set" || !Array.isArray(SCENE.result)) return new Set();
  return new Set(SCENE.result.map(String));
}

function renderVenn(){
  const sets = SCENE.sets.slice(0,3);
  const n = sets.length;
  $("diagram").innerHTML = "";
  const root = svg("svg", {viewBox:"0 0 640 460", role:"img"});
  const rs = resultSet();
  if (n === 1){
    const s = sets[0];
    root.appendChild(svg("circle", {cx:320, cy:230, r:155, fill:s.color, "fill-opacity":.16,
      stroke:s.color, "stroke-width":2}));
    root.appendChild(svg("text", {x:320, y:92, "text-anchor":"middle", "font-size":16,
      "font-weight":700, fill:"var(--text)"}, `${s.name}（|${s.name}|=${s.elements.length}）`));
    s.elements.forEach((e,i)=>{
      const cols = 4, row = Math.floor(i/cols), col = i%cols;
      addChip(root, e, 320 + (col-1.5)*62, 210 + (row-(Math.ceil(s.elements.length/cols)-1)/2)*28, rs.has(String(e)));
    });
    if (SCENE.universe && SCENE.universe.length){
      const outside = SCENE.universe.filter(e => !s.elements.includes(e));
      outside.forEach((e,i)=>addChip(root, e, 70 + (i%3)*64, 380 + Math.floor(i/3)*28, rs.has(String(e))));
      root.appendChild(svg("rect", {x:14, y:14, width:612, height:432, fill:"none",
        stroke:"var(--line)", "stroke-dasharray":"6 5", rx:10}));
      root.appendChild(svg("text", {x:28, y:38, "font-size":12, fill:"var(--muted)"}, "U"));
    }
  } else if (n === 2){
    const centers = [{x:235,y:225},{x:405,y:225}];
    sets.forEach((s,i)=>{
      root.appendChild(svg("circle", {cx:centers[i].x, cy:centers[i].y, r:145,
        fill:s.color, "fill-opacity":.15, stroke:s.color, "stroke-width":2}));
    });
    const regions = {
      [sets[0].name]: [150,225], [sets[1].name]: [490,225],
      [sets[0].name+sets[1].name]: [320,225], "": [70,70]
    };
    placeByMembership(root, sets, regions, rs);
    root.appendChild(svg("text", {x:150, y:70, "font-size":14, "font-weight":700, fill:"var(--text)"},
      `${sets[0].name}（|${sets[0].name}|=${sets[0].elements.length}）`));
    root.appendChild(svg("text", {x:490, y:70, "text-anchor":"end", "font-size":14, "font-weight":700, fill:"var(--text)"},
      `${sets[1].name}（|${sets[1].name}|=${sets[1].elements.length}）`));
  } else {
    const centers = [{x:250,y:165},{x:390,y:165},{x:320,y:295}];
    sets.forEach((s,i)=>{
      root.appendChild(svg("circle", {cx:centers[i].x, cy:centers[i].y, r:130,
        fill:s.color, "fill-opacity":.14, stroke:s.color, "stroke-width":2}));
    });
    const [A,B,C] = sets.map(s=>s.name);
    const regions = {
      [A]:[185,125], [B]:[455,125], [C]:[320,390],
      [A+B]:[320,120], [A+C]:[230,275], [B+C]:[410,275],
      [A+B+C]:[320,205], "": [70,65]
    };
    placeByMembership(root, sets, regions, rs);
    [[A,185,50],[B,455,50],[C,320,450]].forEach(([name,x,y])=>{
      root.appendChild(svg("text", {x, y, "text-anchor":"middle", "font-size":14,
        "font-weight":700, fill:"var(--text)"}, `${name}（|${name}|=${sets.find(s=>s.name===name).elements.length}）`));
    });
  }
  $("diagram").appendChild(root);
}

function placeByMembership(root, sets, anchors, rs){
  const buckets = new Map();
  const all = new Set();
  sets.forEach(s => s.elements.forEach(e => all.add(String(e))));
  if (SCENE.universe) SCENE.universe.forEach(e => all.add(String(e)));
  all.forEach(e=>{
    const key = sets.filter(s => s.elements.map(String).includes(e)).map(s=>s.name).sort().join("");
    if (!buckets.has(key)) buckets.set(key, []);
    buckets.get(key).push(e);
  });
  buckets.forEach((items,key)=>{
    const [ax, ay] = anchors[key] || anchors[""] || [70,70];
    items.slice(0,10).forEach((e,i)=>{
      const cols = 2, col = i % cols, row = Math.floor(i/cols);
      addChip(root, e, ax + (col - .5) * Math.min(70, 20 + chipWidth(e)), ay + (row - (Math.min(items.length,10)-1)/4) * 26,
        rs.has(String(e)));
    });
    if (items.length > 10){
      root.appendChild(svg("text", {x:ax, y:ay+70, "text-anchor":"middle", "font-size":11,
        fill:"var(--muted)"}, `+${items.length-10}`));
    }
  });
}

function renderElements(){
  const wrap = document.createElement("div");
  wrap.className = "element-grid";
  const rs = resultSet();
  (SCENE.sets || []).forEach(s=>{
    const card = document.createElement("div");
    card.className = "element-card";
    card.innerHTML = `<h3>${esc(s.name)} <span class="small">|${esc(s.name)}|=${s.elements.length}</span></h3>
      <div class="chips">${s.elements.map(e =>
        `<span class="chip ${rs.has(String(e)) ? "result" : ""}">${esc(e)}</span>`).join("") || "<span class='small'>∅</span>"}</div>`;
    wrap.appendChild(card);
  });
  if (SCENE.result_type === "set"){
    const card = document.createElement("div");
    card.className = "element-card";
    card.innerHTML = `<h3>结果 ${esc(SCENE.expression)}</h3>
      <div class="chips">${(SCENE.result || []).map(e =>
        `<span class="chip result">${esc(e)}</span>`).join("") || "<span class='small'>∅</span>"}</div>`;
    wrap.appendChild(card);
  }
  $("diagram").innerHTML = "";
  $("diagram").appendChild(wrap);
}

function renderProduct(){
  const [A,B] = SCENE.sets;
  if (!A || !B){ renderElements(); return; }
  const result = new Set((SCENE.result || []).map(p => p.join("|")));
  const table = document.createElement("table");
  table.className = "product-table";
  const thead = document.createElement("thead");
  thead.innerHTML = `<tr><th>${esc(A.name)} \\ ${esc(B.name)}</th>${B.elements.map(b => `<th>${esc(b)}</th>`).join("")}</tr>`;
  table.appendChild(thead);
  const tbody = document.createElement("tbody");
  A.elements.forEach(a=>{
    const tr = document.createElement("tr");
    tr.innerHTML = `<th>${esc(a)}</th>` + B.elements.map(b=>{
      const key = `${a}|${b}`;
      return `<td class="${result.has(key) ? "result" : ""}">(${esc(a)}, ${esc(b)})</td>`;
    }).join("");
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);
  $("diagram").innerHTML = "";
  $("diagram").appendChild(table);
}

function renderRelation(){
  const pairs = SCENE.relation || [];
  const from = SCENE.from_set, to = SCENE.to_set;
  const fromSet = SCENE.sets.find(s=>s.name===from) || {elements:[]};
  const toSet = SCENE.sets.find(s=>s.name===to) || {elements:[]};
  const left = Array.from(new Set([...fromSet.elements.map(String), ...pairs.map(p=>String(p[0]))]));
  const right = Array.from(new Set([...toSet.elements.map(String), ...pairs.map(p=>String(p[1]))]));
  const H = Math.max(360, Math.max(left.length, right.length) * 56 + 80);
  $("diagram").innerHTML = "";
  const root = svg("svg", {viewBox:`0 0 640 ${H}`, role:"img"});
  const defs = svg("defs");
  const marker = svg("marker", {id:"arrow", markerWidth:10, markerHeight:10, refX:8, refY:3, orient:"auto"});
  marker.appendChild(svg("path", {d:"M0,0 L0,6 L9,3 z", fill:"var(--blue)"}));
  defs.appendChild(marker); root.appendChild(defs);
  const node = (x,y,label,color)=>{
    const g = svg("g");
    g.appendChild(svg("rect", {x:x-40, y:y-16, width:80, height:32, rx:8,
      fill:"var(--panel2)", stroke:color || "var(--line)", "stroke-width":1.5}));
    g.appendChild(svg("text", {x, y:y+5, "text-anchor":"middle", "font-size":13,
      "font-weight":700, fill:"var(--text)"}, label));
    root.appendChild(g);
  };
  const leftY = i => 60 + i * 56;
  const rightY = i => 60 + i * 56;
  left.forEach((e,i)=>node(140,leftY(i),e,SCENE.sets.find(s=>s.name===from)?.color));
  right.forEach((e,i)=>node(500,rightY(i),e,SCENE.sets.find(s=>s.name===to)?.color));
  pairs.forEach(([a,b])=>{
    const i = left.indexOf(String(a)), j = right.indexOf(String(b));
    if (i < 0 || j < 0) return;
    const x1=180, y1=leftY(i), x2=460, y2=rightY(j);
    const mid=(x1+x2)/2;
    root.appendChild(svg("path", {d:`M ${x1} ${y1} C ${mid} ${y1}, ${mid} ${y2}, ${x2} ${y2}`,
      fill:"none", stroke:"var(--blue)", "stroke-width":1.8, "marker-end":"url(#arrow)"}));
  });
  root.appendChild(svg("text", {x:140, y:24, "text-anchor":"middle", "font-size":13,
    "font-weight":700, fill:"var(--muted)"}, from));
  root.appendChild(svg("text", {x:500, y:24, "text-anchor":"middle", "font-size":13,
    "font-weight":700, fill:"var(--muted)"}, to));
  $("diagram").appendChild(root);
}

function renderLattice(){
  const baseName = SCENE.base_set;
  const base = (SCENE.sets.find(s=>s.name===baseName) || SCENE.sets[0] || {elements:[]}).elements.map(String);
  if (base.length > 4){
    const note = document.createElement("div");
    note.className = "lattice-note";
    note.textContent = `|${baseName}|=${base.length}，幂集有 2^${base.length}=${2**base.length} 个子集；当前只对 |A|≤4 绘制 Hasse 图，完整子集列表见右侧结果。`;
    $("diagram").innerHTML = ""; $("diagram").appendChild(note);
    return;
  }
  const all = [];
  const n = base.length;
  for (let mask=0; mask<(1<<n); mask++){
    const subset = base.filter((_,i)=>mask & (1<<i));
    all.push({mask, subset, size:subset.length});
  }
  const levels = Array.from({length:n+1}, ()=>[]);
  all.forEach(x=>levels[x.size].push(x));
  const W=640, H=Math.max(360, (n+1)*110);
  $("diagram").innerHTML = "";
  const root = svg("svg", {viewBox:`0 0 ${W} ${H}`, role:"img"});
  const positions = new Map();
  levels.forEach((nodes, level)=>{
    const y = 50 + level * 105;
    nodes.forEach((node, i)=>{
      const x = W/2 + (i - (nodes.length-1)/2) * Math.min(120, 420/Math.max(nodes.length,1));
      positions.set(node.mask, [x,y]);
      const label = node.subset.length ? `{${node.subset.join(",")}}` : "∅";
      const g = svg("g");
      g.appendChild(svg("rect", {x:x-38, y:y-14, width:76, height:28, rx:7,
        fill:"var(--panel2)", stroke:"var(--teal)", "stroke-width":1.2}));
      g.appendChild(svg("text", {x, y:y+4, "text-anchor":"middle", "font-size":11,
        fill:"var(--text)", "font-family":"ui-monospace,Consolas,monospace"}, label));
      root.appendChild(g);
    });
  });
  all.forEach(a=>all.forEach(b=>{
    if (a.size+1 !== b.size) return;
    if ((a.mask & b.mask) !== a.mask) return;
    const p1=positions.get(a.mask), p2=positions.get(b.mask);
    if (!p1 || !p2) return;
    root.appendChild(svg("line", {x1:p1[0], y1:p1[1]+14, x2:p2[0], y2:p2[1]-14,
      stroke:"var(--line)", "stroke-width":1.2}));
  }));
  $("diagram").appendChild(root);
}

function renderSide(){
  $("resultExpr").textContent = SCENE.expression || "";
  $("resultMain").textContent = SCENE.result_display || "—";
  $("resultNote").textContent = SCENE.result_note || (
    SCENE.result_type === "truth" ? "真值由集合运算直接判断" :
    SCENE.result_type === "power" ? `幂集大小 2^|${SCENE.base_set}| = ${SCENE.result.length}` :
    SCENE.result_type === "product" ? `共 ${SCENE.result.length} 个有序对` : ""
  );
  const sets = SCENE.sets || [];
  $("setList").innerHTML = sets.map(s=>`
    <div class="set-row"><div class="set-name" style="color:${s.color}">${esc(s.name)}</div>
      <div class="chips">${s.elements.map(e=>`<span class="chip">${esc(e)}</span>`).join("") || "<span class='small'>∅</span>"}</div>
    </div>`).join("");
  $("checks").innerHTML = (SCENE.checks || []).map(c=>`
    <div class="check ${c.status === "失败" ? "failed" : ""}">
      <span>${esc(c.name)}</span><strong>${esc(c.value)} · ${esc(c.status)}</strong>
    </div>`).join("") || "<div class='small'>暂无核验项</div>";
  $("steps").innerHTML = (SCENE.steps || []).map((s,i)=>`
    <div class="step"><div class="n">${i+1}</div><div><strong>${esc(s.title)}</strong>
      <p>${esc(s.body)}</p></div></div>`).join("");
  $("jsonView").textContent = JSON.stringify(SCENE, null, 2);
}

const diagram = SCENE.diagram || "elements";
if (diagram === "venn") renderVenn();
else if (diagram === "product") renderProduct();
else if (diagram === "relation") renderRelation();
else if (diagram === "lattice") renderLattice();
else renderElements();
renderSide();

$("themeToggle").addEventListener("click", ()=>{
  theme = theme === "dark" ? "light" : "dark";
  applyTheme();
  const diagram = SCENE.diagram || "elements";
  if (diagram === "venn") renderVenn();
  else if (diagram === "product") renderProduct();
  else if (diagram === "relation") renderRelation();
  else if (diagram === "lattice") renderLattice();
  else renderElements();
});
$("download").addEventListener("click", ()=>{
  const blob = new Blob([JSON.stringify(SCENE, null, 2)], {type:"application/json"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "集合场景.json";
  a.click();
  URL.revokeObjectURL(a.href);
});
</script>
</body>
</html>
"""


def render_set_html(spec: dict[str, Any]) -> str:
    payload = json.dumps(spec, ensure_ascii=False).replace("<", "\\u003c")
    title = html.escape(str(spec.get("title", "集合可视化")))
    return _TEMPLATE.replace("__SCENE_JSON__", payload).replace("__TITLE__", title)
