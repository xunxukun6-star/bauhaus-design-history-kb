"""从 data/knowledge_base.json 生成单文件交互式知识图谱 HTML。

零外部依赖：双击即可离线打开；节点可点击 / 拖拽 / 搜索 / 筛选 / 聚焦 / 导出 SVG。
推送到 GitHub 后可用 GitHub Pages 变成在线动态链接。
"""
import json
import math
import os
import numpy as np
import networkx as nx

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB_PATH = os.path.join(BASE, "data", "knowledge_base.json")
OUT = os.path.join(BASE, "docs", "knowledge_graph.html")

kb = json.load(open(KB_PATH, encoding="utf-8"))
entities = kb["entities"]
relations = kb["relations"]
sources = kb["sources"]
stats = kb["statistics"]

src_map = {s["id"]: s for s in sources}
ids = {e["id"] for e in entities}

G = nx.Graph()
G.add_nodes_from(ids)
for r in relations:
    if r["subj"] in ids and r["obj"] in ids:
        G.add_edge(r["subj"], r["obj"])

W, H = 1500, 1000
MAIN_BOX = (80, 1180, 80, 920)     # 主连通分量：x0,x1,y0,y1
SIDE_BOX = (1240, 1460, 80, 925)   # 右侧带：孤立 / 小分量知识元


def _spread(P, mix=0.62):
    """分位数拉伸：把力导向图「中心密、外围疏」的分布拉均匀。"""
    out = np.zeros_like(P)
    n = len(P)
    for c in (0, 1):
        col = P[:, c]
        order = np.argsort(col)
        rank = np.empty(n)
        rank[order] = np.arange(n) / max(1, n - 1)
        uni = (rank - 0.5) * 2
        lo, hi = col.min(), col.max()
        raw = (col - lo) / (hi - lo if hi > lo else 1) * 2 - 1
        out[:, c] = mix * uni + (1 - mix) * raw
    return out


def _relax(P, radii, iters=200, pad=14, step=0.34):
    """向量化去重叠：间距小于两节点半径之和时互斥推开。"""
    for _ in range(iters):
        d = P[:, None, :] - P[None, :, :]
        dist = np.sqrt((d * d).sum(-1)) + 1e-6
        mind = radii[:, None] + radii[None, :] + pad
        ov = np.maximum(0.0, mind - dist)
        np.fill_diagonal(ov, 0.0)
        f = (ov * 0.5 / dist)[..., None] * d
        P = P + np.clip(f.sum(axis=1), -9, 9) * step
    return P


def _fit(P, box):
    x0, x1, y0, y1 = box
    for c, (a, b) in enumerate(((x0, x1), (y0, y1))):
        col = P[:, c]
        lo, hi = col.min(), col.max()
        P[:, c] = a + (col - lo) / (hi - lo if hi > lo else 1) * (b - a)
    return P


# 按连通分量分离布局：主网络单独排，孤立/小分量整齐排到右侧带
comps = sorted(nx.connected_components(G), key=len, reverse=True)
main = list(comps[0])
pm = nx.spring_layout(G.subgraph(main), seed=21, k=0.34, iterations=600, scale=1.0)
Pm = np.array([pm[n] for n in main], dtype=float)
Pm = _spread(Pm, 0.62)
deg_main = {n: G.degree(n) for n in main}
rad = np.array([6 + min(11, math.sqrt(deg_main[n]) * 2.1) for n in main])
Pm = _relax(Pm, rad)
Pm = _fit(Pm, MAIN_BOX)
pos = {n: (float(Pm[i, 0]), float(Pm[i, 1])) for i, n in enumerate(main)}
main_set = set(main)

rest = [c for c in comps[1:]]
COLS, ROWS = 3, 16
x0, x1, y0, y1 = SIDE_BOX
cw, ch = (x1 - x0) / COLS, (y1 - y0) / ROWS
for idx, c in enumerate(rest):
    cx = x0 + (idx % COLS + 0.5) * cw
    cy = y0 + (min(idx // COLS, ROWS - 1) + 0.5) * ch
    members = list(c)
    if len(members) == 1:
        pos[members[0]] = (cx, cy)
    else:
        pc = nx.spring_layout(G.subgraph(members), seed=31 + idx, k=0.7,
                              iterations=260, scale=1.0)
        Q = _fit(np.array([pc[m] for m in members], dtype=float), (-1, 1, -1, 1))
        R = min(cw, ch) * 0.32
        for m, q in zip(members, Q):
            pos[m] = (cx + q[0] * R, cy + q[1] * R)

TYPE_COLOR = {
    "人物": "#C0392B", "作品/器物": "#2980B9", "概念": "#8E44AD",
    "流派/运动": "#E67E22", "机构": "#16A085", "事件": "#D4AC0D",
    "文献": "#7F8C8D", "地点": "#34495E", "学术数据库": "#1F618D",
}
PRED_COLOR = {
    "师承/影响": "#C0392B", "提出/阐释": "#8E44AD", "任职/参与": "#16A085",
    "设计/创作": "#2980B9", "成员/归属": "#E67E22", "演变/转化": "#D35400",
    "批评/回应": "#7D3C98", "著录/引证": "#1F618D", "合作": "#138D75",
    "流散/传播": "#B7950B",
}

nodes = []
for e in entities:
    p = pos[e["id"]]
    nodes.append({
        "id": e["id"], "label": e["label"], "en": e.get("en", ""),
        "aliases": e.get("aliases", []), "type": e["type"],
        "dates": e.get("dates", ""), "desc": e.get("desc", ""),
        "src": e.get("src", ""), "conf": e.get("conf", ""),
        "degree": e.get("degree", 0), "ku": e.get("knowledge_unit_id", ""),
        "x": round(p[0], 1), "y": round(p[1], 1),
        "isMain": e["id"] in main_set,
        "color": TYPE_COLOR.get(e["type"], "#95A5A6"),
    })

edges = []
for r in relations:
    if r["subj"] in ids and r["obj"] in ids:
        edges.append({
            "id": r["relation_id"], "s": r["subj"], "o": r["obj"],
            "pred": r["pred"], "src": r["src"], "note": r["note"],
            "conf": r["conf"], "color": PRED_COLOR.get(r["pred"], "#7F8C8D"),
        })

src_out = []
for s in sources:
    src_out.append({
        "id": s["id"], "title": s["title"], "type": s["type"],
        "author": s.get("author", ""), "bibliography": s.get("bibliography", ""),
        "access": s.get("access", ""), "status": s.get("status", ""),
        "use": s.get("use", ""),
    })

payload = json.dumps({
    "nodes": nodes, "edges": edges, "sources": src_out,
    "stats": stats, "typeColor": TYPE_COLOR, "predColor": PRED_COLOR,
    "W": W, "H": H,
    "repo": "https://github.com/xunxukun6-star/bauhaus-design-history-kb",
}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>包豪斯专题知识库 · 动态知识元图谱</title>
<style>
:root{--bg:#f5f6f8;--panel:#fff;--line:#dfe3e8;--text:#1f2933;--muted:#6b7785;--accent:#1F618D;--chip:#eef2f6}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:"Microsoft YaHei","PingFang SC","Hiragino Sans GB",sans-serif;background:var(--bg);color:var(--text)}
body.dark{--bg:#161b22;--panel:#1e2530;--line:#303a47;--text:#e6edf3;--muted:#9aa7b4;--accent:#58a6ff;--chip:#252d38}
header{height:58px;display:flex;align-items:center;gap:14px;padding:0 18px;background:var(--panel);border-bottom:1px solid var(--line)}
header h1{font-size:16px;margin:0;letter-spacing:.5px;white-space:nowrap}
.badges{display:flex;gap:8px;flex-wrap:wrap}
.badge{font-size:11px;color:var(--muted);background:var(--chip);border:1px solid var(--line);border-radius:20px;padding:3px 10px;white-space:nowrap}
.spacer{flex:1}
header a{font-size:12px;color:var(--accent);text-decoration:none;white-space:nowrap}
header button{font-size:12px;padding:5px 11px;border:1px solid var(--line);background:var(--chip);color:var(--text);border-radius:6px;cursor:pointer}
header button:hover{border-color:var(--accent)}
#app{display:flex;height:calc(100% - 58px);min-height:0}
aside{width:238px;flex:0 0 238px;background:var(--panel);border-right:1px solid var(--line);overflow-y:auto;padding:14px}
aside.right{width:352px;flex:0 0 352px;border-right:none;border-left:1px solid var(--line)}
.sec{margin-bottom:18px}
.sec h3{font-size:11px;color:var(--muted);font-weight:600;letter-spacing:1.2px;margin:0 0 9px;text-transform:uppercase}
input[type=text]{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:7px;background:var(--bg);color:var(--text);font-size:13px;outline:none}
input[type=text]:focus{border-color:var(--accent)}
.chips{display:flex;flex-wrap:wrap;gap:5px}
.chip{font-size:11px;padding:4px 8px;border:1px solid var(--line);border-radius:5px;background:var(--bg);cursor:pointer;user-select:none;display:flex;align-items:center;gap:5px}
.chip .dot{width:8px;height:8px;border-radius:50%;flex:0 0 8px}
.chip.off{opacity:.35;text-decoration:line-through}
.chip:hover{border-color:var(--accent)}
label.row{display:flex;align-items:center;gap:7px;font-size:12px;margin:6px 0;cursor:pointer;color:var(--text)}
select{width:100%;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--text);font-size:12px}
#stage{flex:1;min-width:0;position:relative;overflow:hidden;background:var(--bg)}
svg{width:100%;height:100%;display:block;cursor:grab}
svg.grabbing{cursor:grabbing}
.hint{position:absolute;left:14px;bottom:12px;font-size:11px;color:var(--muted);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:6px 10px;line-height:1.6}
.detail h2{font-size:17px;margin:0 0 4px;line-height:1.35}
.detail .en{font-size:12px;color:var(--muted);margin-bottom:10px}
.kv{font-size:12px;line-height:1.85;margin-bottom:12px}
.kv b{color:var(--muted);font-weight:500;display:inline-block;min-width:62px}
.pill{display:inline-block;font-size:10px;padding:2px 8px;border-radius:20px;border:1px solid var(--line);margin:0 4px 4px 0;color:var(--muted)}
.srcbox{border:1px solid var(--line);border-radius:7px;padding:9px 10px;font-size:11px;line-height:1.7;background:var(--bg);margin-bottom:12px;word-break:break-all}
.srcbox b{color:var(--accent)}
.srcbox a{color:var(--accent)}
.srcref{cursor:pointer;border-bottom:1px dashed var(--accent)}
.rel{font-size:11.5px;border-left:3px solid var(--accent);padding:7px 9px;margin-bottom:7px;background:var(--bg);border-radius:0 6px 6px 0;line-height:1.6}
.rel .rid{font-family:Consolas,monospace;font-size:10px;color:var(--muted)}
.rel .who{cursor:pointer;color:var(--accent);font-weight:600}
.rel .note{color:var(--muted)}
.empty{font-size:12px;color:var(--muted);line-height:1.9}
.statgrid{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-bottom:12px}
.statcard{background:var(--bg);border:1px solid var(--line);border-radius:7px;padding:8px 10px}
.statcard b{display:block;font-size:18px;color:var(--accent)}
.statcard span{font-size:10px;color:var(--muted)}
.legend{font-size:11px;color:var(--muted);line-height:1.8}
.node{cursor:pointer}
.node circle{stroke:#fff;stroke-width:1.6}
.node text{font-size:10px;font-weight:600;pointer-events:none;paint-order:stroke;stroke:rgba(255,255,255,.85);stroke-width:2.6px;stroke-linejoin:round}
.edge{stroke-linecap:round}
.hidden{display:none}
</style>
</head>
<body>
<header>
  <h1>包豪斯（1919—1933）及其国际传播 · 动态知识元图谱</h1>
  <div class="badges" id="badges"></div>
  <span class="spacer"></span>
  <a id="repoLink" href="#" target="_blank">GitHub 仓库 ↗</a>
  <button onclick="focusMain()">聚焦主网络</button>
  <button onclick="toggleTheme()">明/暗</button>
  <button onclick="resetView()">全图</button>
  <button onclick="exportSVG()">导出 SVG</button>
</header>
<div id="app">
  <aside>
    <div class="sec">
      <h3>检索知识元</h3>
      <input type="text" id="search" placeholder="名称 / 别名 / KU / ID，回车定位" autocomplete="off">
      <div style="font-size:11px;color:var(--muted);margin-top:6px" id="searchInfo">输入即高亮，回车定位并打开详情</div>
    </div>
    <div class="sec">
      <h3>实体类型（9 类）</h3>
      <div class="chips" id="typeChips"></div>
    </div>
    <div class="sec">
      <h3>关系类型（10 类）</h3>
      <div class="chips" id="predChips"></div>
    </div>
    <div class="sec">
      <h3>显示选项</h3>
      <label class="row"><input type="checkbox" id="focusMode"> 仅显示选中节点的一阶邻居</label>
      <div style="font-size:11px;color:var(--muted);margin:9px 0 5px">节点标签</div>
      <select id="labelSel">
        <option value="main">主要节点（度数≥5，默认）</option>
        <option value="all">全部显示</option>
        <option value="none">隐藏（悬停查看）</option>
      </select>
      <div style="font-size:11px;color:var(--muted);margin:9px 0 5px">最低置信度</div>
      <select id="confSel">
        <option value="low">全部（high / medium / low）</option>
        <option value="medium">medium 及以上</option>
        <option value="high">仅 high</option>
      </select>
    </div>
    <div class="sec">
      <h3>图例</h3>
      <div class="legend">节点按实体类型着色，大小随关联度数递增；<br>边按关系类型着色，选中节点时其一阶关系高亮、其余淡出。<br>实线 = high，虚线 = medium / low。<br><br><b>布局说明</b>：左侧为主连通网络（122 节点）；右侧虚线框内为 42 个孤立知识元及其余小分量，按连通分量整齐排布，不参与主网络挤压。悬停任意节点可看完整名称。</div>
    </div>
  </aside>
  <div id="stage">
    <svg id="svg" viewBox="0 0 1500 1000" preserveAspectRatio="xMidYMid meet">
      <g id="viewport"><g id="bgLayer"></g><g id="edgesLayer"></g><g id="nodesLayer"></g></g>
    </svg>
    <div class="hint">滚轮缩放 · 拖拽空白处平移 · 拖拽节点调整位置 · 点击节点查看知识元详情与出处</div>
  </div>
  <aside class="right detail" id="detail"></aside>
</div>

<script>
const KB = __PAYLOAD__;
const NS = "http://www.w3.org/2000/svg";
const nodeById = {}, srcById = {};
KB.nodes.forEach(n => nodeById[n.id] = n);
KB.sources.forEach(s => srcById[s.id] = s);

const state = {
  typeOn: new Set(Object.keys(KB.typeColor)),
  predOn: new Set(Object.keys(KB.predColor)),
  conf: "low", focus: false, labelMode: "main",
  selected: null, hoverSrc: null,
  tx: 0, ty: 0, scale: 1,
};
const CONF_RANK = {low:0, medium:1, high:2};
const svg = document.getElementById("svg");
const vp = document.getElementById("viewport");
const eLayer = document.getElementById("edgesLayer");
const nLayer = document.getElementById("nodesLayer");

/* 屏幕坐标 → SVG viewBox 坐标（兼容 preserveAspectRatio=meet 的任意窗口比例） */
function svgPoint(cx,cy){
  const r=svg.getBoundingClientRect();
  const k=Math.min(r.width/KB.W, r.height/KB.H);
  return {x:(cx-r.left-(r.width-KB.W*k)/2)/k,
          y:(cy-r.top-(r.height-KB.H*k)/2)/k, k:1/k};
}

function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function mk(tag, attrs){const el=document.createElementNS(NS,tag);for(const k in attrs)el.setAttribute(k,attrs[k]);return el;}

/* ---------- 顶栏徽章 ---------- */
document.getElementById("repoLink").href = KB.repo;
document.getElementById("badges").innerHTML = [
  ["知识元", KB.stats["知识元总数"]], ["知识关系", KB.stats["知识关系总数"]],
  ["文献来源", KB.stats["文献来源总数"]], ["最大连通分量", KB.stats["最大连通分量节点数"] + " 节点"],
].map(([k,v])=>`<span class="badge">${k} <b>${v}</b></span>`).join("");

/* ---------- 筛选控件 ---------- */
function buildChips(host, obj, set){
  host.innerHTML = Object.keys(obj).map(k=>
    `<span class="chip" data-k="${esc(k)}"><i class="dot" style="background:${obj[k]}"></i>${esc(k)}</span>`).join("");
  host.querySelectorAll(".chip").forEach(c=>c.onclick=()=>{
    const k=c.dataset.k;
    if(set.has(k)){set.delete(k);c.classList.add("off");}else{set.add(k);c.classList.remove("off");}
    render();
  });
}
buildChips(document.getElementById("typeChips"), KB.typeColor, state.typeOn);
buildChips(document.getElementById("predChips"), KB.predColor, state.predOn);
document.getElementById("focusMode").onchange = e=>{state.focus=e.target.checked;render();};
document.getElementById("labelSel").onchange = e=>{state.labelMode=e.target.value;render();};
document.getElementById("confSel").onchange = e=>{state.conf=e.target.value;render();};

/* ---------- 可见性 ---------- */
function visibleNodeIds(){
  let s = new Set(KB.nodes.filter(n=>state.typeOn.has(n.type) && CONF_RANK[n.conf]>=CONF_RANK[state.conf]).map(n=>n.id));
  if(state.focus && state.selected && s.has(state.selected)){
    const keep = new Set([state.selected]);
    KB.edges.forEach(e=>{ if(e.s===state.selected) keep.add(e.o); if(e.o===state.selected) keep.add(e.s); });
    s = new Set([...s].filter(id=>keep.has(id)));
  }
  return s;
}
function visibleEdges(vset){
  return KB.edges.filter(e => vset.has(e.s) && vset.has(e.o) && state.predOn.has(e.pred)
      && CONF_RANK[e.conf]>=CONF_RANK[state.conf]);
}
function relatedIds(id){
  const s=new Set([id]);
  KB.edges.forEach(e=>{if(e.s===id)s.add(e.o);if(e.o===id)s.add(e.s);});
  return s;
}

/* ---------- 绘制 ---------- */
function render(){
  const vset = visibleNodeIds();
  const ves = visibleEdges(vset);
  const near = state.selected ? relatedIds(state.selected) : null;
  eLayer.innerHTML=""; nLayer.innerHTML="";

  ves.forEach(e=>{
    const a=nodeById[e.s], b=nodeById[e.o];
    if(!a||!b) return;
    const active = !state.selected || e.s===state.selected || e.o===state.selected;
    const line = mk("line", {
      x1:a.x, y1:a.y, x2:b.x, y2:b.y, stroke:e.color,
      "stroke-width": active?2.0:0.8, "stroke-opacity": active?0.85:0.10,
      "stroke-dasharray": e.conf==="high"?"none":"4 4", class:"edge",
    });
    line.dataset.rid=e.id;
    eLayer.appendChild(line);
  });

  KB.nodes.forEach(n=>{
    if(!vset.has(n.id)) return;
    const active = !state.selected || near.has(n.id);
    const isSel = state.selected===n.id;
    const g = mk("g", {class:"node", "data-id":n.id, transform:`translate(${n.x},${n.y})`,
                       opacity: active?1:0.13});
    const r = 6 + Math.min(11, Math.sqrt(n.degree)*2.1);
    const tip = mk("title");
    tip.textContent = `${n.label}｜${n.type}｜出处 ${n.src}｜${n.ku}｜关联度 ${n.degree}`;
    g.appendChild(tip);
    g.appendChild(mk("circle", {r:r, fill:n.color,
      "fill-opacity": isSel?1:0.9,
      stroke: isSel?"#111":"#fff", "stroke-width": isSel?3:1.6}));
    const showLab = state.labelMode==="all" ||
        (state.labelMode==="main" && (n.degree>=5 || n.type==="机构" || n.type==="流派/运动"));
    if(showLab){
      const t = mk("text", {x:r+3, y:3.5, fill:"#1f2933",
        "font-family":"Microsoft YaHei,sans-serif", "font-weight":"600",
        stroke:"rgba(255,255,255,.9)", "stroke-width":"2.6px",
        "paint-order":"stroke", "stroke-linejoin":"round"});
      t.dataset.role="label";
      t.textContent = n.label.length>11 ? n.label.slice(0,10)+"…" : n.label;
      g.appendChild(t);
    }
    g.onclick = ev=>{ev.stopPropagation();select(n.id);};
    g.onmousedown = ev=>startDragNode(ev,n);
    nLayer.appendChild(g);
  });
  applyTransform();
  if(state.selected) renderDetail(state.selected); else renderOverview();
}

/* ---------- 视口变换 ---------- */
function applyTransform(){ vp.setAttribute("transform",`translate(${state.tx},${state.ty}) scale(${state.scale})`); }
svg.addEventListener("wheel", ev=>{
  ev.preventDefault();
  const p=svgPoint(ev.clientX,ev.clientY), mx=p.x, my=p.y;
  const f = ev.deltaY<0 ? 1.14 : 1/1.14;
  const ns = Math.min(6, Math.max(0.28, state.scale*f));
  state.tx = mx-(mx-state.tx)*(ns/state.scale);
  state.ty = my-(my-state.ty)*(ns/state.scale);
  state.scale = ns; applyTransform();
},{passive:false});

let drag=null;
svg.addEventListener("mousedown", ev=>{
  if(ev.target.closest(".node")) return;
  drag={kind:"pan", x:ev.clientX, y:ev.clientY, tx:state.tx, ty:state.ty};
  svg.classList.add("grabbing");
});
window.addEventListener("mousemove", ev=>{
  if(!drag) return;
  const K=svgPoint(ev.clientX,ev.clientY).k;
  if(drag.kind==="pan"){
    state.tx=drag.tx+(ev.clientX-drag.x)*K; state.ty=drag.ty+(ev.clientY-drag.y)*K; applyTransform();
  } else {
    const n=drag.node, k2=K/state.scale;
    n.x=drag.nx+(ev.clientX-drag.x)*k2; n.y=drag.ny+(ev.clientY-drag.y)*k2;
    drag.g.setAttribute("transform",`translate(${n.x},${n.y})`);
    // 实时更新相连边
    eLayer.querySelectorAll("line").forEach(l=>{
      const e=KB.edges.find(x=>x.id===l.dataset.rid); if(!e) return;
      if(e.s===n.id){l.setAttribute("x1",n.x);l.setAttribute("y1",n.y);}
      if(e.o===n.id){l.setAttribute("x2",n.x);l.setAttribute("y2",n.y);}
    });
  }
});
window.addEventListener("mouseup", ()=>{drag=null;svg.classList.remove("grabbing");});
function startDragNode(ev,n){
  ev.stopPropagation();
  drag={kind:"node", x:ev.clientX, y:ev.clientY, nx:n.x, ny:n.y, node:n,
        g:ev.target.closest(".node")};
}
function resetView(){state.tx=0;state.ty=0;state.scale=1;state.selected=null;applyTransform();render();}
function focusMain(){
  state.scale=1.22;
  state.tx=KB.W/2-630*state.scale; state.ty=KB.H/2-500*state.scale;
  applyTransform();
}
function centerOn(n){
  state.scale=1.7; state.tx=750-n.x*state.scale; state.ty=500-n.y*state.scale;
  applyTransform();
}

/* ---------- 选中与详情 ---------- */
function select(id){state.selected=id;centerOn(nodeById[id]);render();}
svg.addEventListener("click", ev=>{ if(!ev.target.closest(".node")){state.selected=null;render();} });

function srcHtml(src){
  const [sid,page]=String(src).split("@");
  const s=srcById[sid];
  const label = sid + (page?" · "+page:"");
  if(!s) return `<span class="srcref" title="未找到来源登记">${esc(label)}</span>`;
  const urls=(s.access||"").match(/https?:\/\/[^\s；;，,]+/g)||[];
  return `<span class="srcref" onclick="showSrc('${sid}')" title="点击查看来源登记">${esc(label)} ↗</span>`;
}
function showSrc(sid){
  const s=srcById[sid]; if(!s) return;
  const urls=(s.access||"").match(/https?:\/\/[^\s；;，,]+/g)||[];
  document.getElementById("detail").innerHTML = `
    <div class="sec"><h3>来源登记 · <span style="color:var(--accent)">${esc(sid)}</span></h3>
    <div style="font-size:14px;font-weight:600;line-height:1.5;margin-bottom:8px">${esc(s.title)}</div>
    <div class="kv"><b>类型</b>${esc(s.type)}<br><b>责任者</b>${esc(s.author||"—")}<br>
    <b>书目</b>${esc(s.bibliography||"—")}<br><b>核验级别</b>${esc(s.status||"—")}<br>
    <b>用途</b>${esc(s.use||"—")}</div>
    ${urls.length?`<div class="srcbox"><b>获取地址</b><br>${urls.map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(u)}</a>`).join("<br>")}</div>`:
      `<div class="srcbox">本项为教材章节 / 纸本著录，无在线获取地址；页码见知识元出处标注。</div>`}
    <button style="font-size:12px;padding:6px 12px;border:1px solid var(--line);background:var(--chip);color:var(--text);border-radius:6px;cursor:pointer" onclick="state.selected=null;render()">返回图谱</button></div>`;
}

function renderDetail(id){
  const n=nodeById[id];
  const rels=KB.edges.filter(e=>e.s===id||e.o===id);
  const relHtml=rels.map(e=>{
    const out=e.s===id, other=nodeById[out?e.o:e.s];
    return `<div class="rel" style="border-left-color:${e.color}">
      <span class="rid">${esc(e.id)}</span> · ${esc(e.pred)} ${out?"→":"←"}
      <span class="who" onclick="select('${esc(other.id)}')">${esc(other.label)}</span><br>
      <span class="note">${esc(e.note||"")}</span><br>
      <span class="rid">出处 ${esc(e.src)} · 置信度 ${esc(e.conf)}</span></div>`;
  }).join("");
  document.getElementById("detail").innerHTML=`
    <h2>${esc(n.label)}</h2>
    <div class="en">${esc(n.en||"")} ${n.dates?" · "+esc(n.dates):""}</div>
    <div style="margin-bottom:10px">
      <span class="pill" style="border-color:${n.color};color:${n.color}">${esc(n.type)}</span>
      <span class="pill">置信度 ${esc(n.conf)}</span>
      <span class="pill">关联度 ${n.degree}</span>
      <span class="pill" style="font-family:Consolas,monospace">${esc(n.ku)}</span>
    </div>
    <div class="kv">${n.aliases.length?`<b>别名</b>${esc(n.aliases.join(" / "))}<br>`:""}
      <b>ID</b><span style="font-family:Consolas,monospace">${esc(n.id)}</span><br>
      <b>出处</b>${srcHtml(n.src)}</div>
    <div class="srcbox" style="font-size:12px;line-height:1.8">${esc(n.desc||"")}</div>
    <div class="sec"><h3>关联关系（${rels.length} 条）</h3>${relHtml||'<div class="empty">无关联关系</div>'}</div>`;
}

function renderOverview(){
  const s=KB.stats;
  document.getElementById("detail").innerHTML=`
    <div class="sec"><h3>知识库概览</h3>
      <div class="statgrid">
        <div class="statcard"><b>${s["知识元总数"]}</b><span>知识元</span></div>
        <div class="statcard"><b>${s["知识关系总数"]}</b><span>知识关系</span></div>
        <div class="statcard"><b>${s["文献来源总数"]}</b><span>文献来源</span></div>
        <div class="statcard"><b>${s["最大连通分量节点数"]}</b><span>最大连通分量</span></div>
      </div>
      <div class="empty">
        <b style="color:var(--text)">如何阅读</b><br>
        · 点击任意节点 → 右侧显示该知识元的著录信息（锚点 ID、别名、年代、描述、出处、置信度）与全部关联关系。<br>
        · 点击「出处」→ 打开来源登记卡，含书目与在线获取地址。<br>
        · 点击关系中的对端名称 → 跳转到该知识元。<br>
        · 左侧按实体类型 / 关系类型 / 置信度筛选，或开启「一阶邻居」聚焦局部子图。<br>
        · 「导出 SVG」可保存当前视图，用于报告插图。<br><br>
        <b style="color:var(--text)">来源分层</b><br>
        W 教材章节 ${s["文献来源分层"].W} · P 一手原典图录 ${s["文献来源分层"].P} ·
        S 权威研究 ${s["文献来源分层"].S} · D 学术数据库与图像著录 ${s["文献来源分层"].D}<br>
        核验级别 A ${s["文献核验级别分布"].A} / B ${s["文献核验级别分布"].B}；
        悬空引用 ${s["核验"]["悬空引用"]} · 无效出处 ${s["核验"]["无效出处"]}。
      </div></div>`;
}

/* ---------- 搜索 ---------- */
const search=document.getElementById("search");
search.addEventListener("input", ()=>{
  const q=search.value.trim().toLowerCase();
  let hit=0;
  nLayer.querySelectorAll(".node").forEach(g=>{
    const n=nodeById[g.dataset.id];
    const hay=[n.label,n.en,n.id,n.ku,...(n.aliases||[])].join(" ").toLowerCase();
    const ok=!q||hay.includes(q); if(ok)hit++;
    g.setAttribute("opacity", ok?"1":"0.08");
  });
  document.getElementById("searchInfo").textContent = q?`匹配 ${hit} 个知识元，回车定位第一个`:"输入即高亮，回车定位并打开详情";
});
search.addEventListener("keydown", ev=>{
  if(ev.key!=="Enter")return;
  const q=search.value.trim().toLowerCase(); if(!q)return;
  const n=KB.nodes.find(n=>[n.label,n.en,n.id,n.ku,...(n.aliases||[])].join(" ").toLowerCase().includes(q));
  if(n)select(n.id);
});

/* ---------- 导出 / 主题 ---------- */
function exportSVG(){
  const clone=svg.cloneNode(true);
  clone.setAttribute("xmlns",NS); clone.setAttribute("width",String(KB.W)); clone.setAttribute("height",String(KB.H));
  clone.setAttribute("style","background:#ffffff;font-family:Microsoft YaHei,sans-serif");
  const blob=new Blob(['<?xml version="1.0" encoding="UTF-8"?>\n'+new XMLSerializer().serializeToString(clone)],
                      {type:"image/svg+xml;charset=utf-8"});
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob);
  a.download="包豪斯知识图谱_当前视图.svg"; a.click(); URL.revokeObjectURL(a.href);
}
function toggleTheme(){
  const dark=document.body.classList.toggle("dark");
  nLayer.querySelectorAll('text[data-role=label]').forEach(t=>t.setAttribute("fill",dark?"#e6edf3":"#1f2933"));
}

/* 右侧带的边界提示：让「孤立知识元整齐排布」的布局意图可读 */
(function drawBackground(){
  const bg=document.getElementById("bgLayer");
  bg.appendChild(mk("rect",{x:1228,y:58,width:244,height:884,rx:10,
    fill:"#1F618D","fill-opacity":"0.035",stroke:"#c2ccd6","stroke-width":"1.2",
    "stroke-dasharray":"6 6"}));
  const t=mk("text",{x:1350,y:80,"text-anchor":"middle",fill:"#7b8896",
    "font-size":"11","font-family":"Microsoft YaHei,sans-serif"});
  t.textContent="孤立 / 小分量知识元（51）";
  bg.appendChild(t);
})();

render();
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
html = HTML.replace("__PAYLOAD__", payload)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

# 根目录同步一份 index.html，供 GitHub Pages 以仓库根 URL 直接访问
ROOT_INDEX = os.path.join(BASE, "index.html")
with open(ROOT_INDEX, "w", encoding="utf-8") as f:
    f.write(html)

print(f"生成: {OUT}")
print(f"生成: {ROOT_INDEX}  (GitHub Pages 入口)")
print(f"节点 {len(nodes)} / 边 {len(edges)} / 来源 {len(src_out)}")
print(f"大小 {os.path.getsize(OUT)/1024:.1f} KB")
