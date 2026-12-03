"""从 data/knowledge_base.json 生成单文件交互式知识图谱 HTML。
零外部依赖；支持主题模块 / 时期 / 地域 / 力导向四种布局与多维筛选。
"""
import json, math, os
from collections import defaultdict
import numpy as np
import networkx as nx

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB_PATH = os.path.join(BASE, "data", "knowledge_base.json")
OUT = os.path.join(BASE, "docs", "knowledge_graph.html")
kb = json.load(open(KB_PATH, encoding="utf-8"))
entities, relations, sources, stats = kb["entities"], kb["relations"], kb["sources"], kb["statistics"]
ids = {e["id"] for e in entities}
G = nx.Graph()
G.add_nodes_from(ids)
for r in relations:
    if r["subj"] in ids and r["obj"] in ids:
        G.add_edge(r["subj"], r["obj"])

W, H = 1500, 1000
TYPE_COLOR = {
    "人物":"#C0392B", "作品/器物":"#2980B9", "概念":"#8E44AD",
    "流派/运动":"#E67E22", "机构":"#16A085", "事件":"#D4AC0D",
    "文献":"#7F8C8D", "地点":"#34495E", "学术数据库":"#1F618D",
    "课程/工作室":"#117864",
}
PRED_COLOR = {
    "师承/影响":"#C0392B", "提出/阐释":"#8E44AD", "任职/参与":"#16A085",
    "设计/创作":"#2980B9", "成员/归属":"#E67E22", "演变/转化":"#D35400",
    "批评/回应":"#7D3C98", "著录/引证":"#1F618D", "合作":"#138D75",
    "流散/传播":"#B7950B", "组成部分":"#5D6D7E", "课程/教学":"#148F77",
    "实践/产出":"#2471A3", "展览/展示":"#B03A2E", "所在地":"#566573",
    "发生于":"#AAB7B8", "参与":"#7D6608",
}
MODULES = ["教育制度与课程","人物与师承","作品与器物","视觉与版式",
           "建筑与空间","生产与产业","传播与接受","档案与文献"]
PERIODS = ["前史与思想渊源","魏玛时期","德绍时期","柏林时期","流散与接受","跨国参照"]
REGIONS = ["德国","美国","苏联","法国","荷兰","瑞士","跨国"]


def spread(P, mix=0.58):
    out = np.zeros_like(P); n = len(P)
    for c in (0, 1):
        col = P[:, c]; order = np.argsort(col); rank = np.empty(n)
        rank[order] = np.arange(n) / max(1, n - 1)
        uni = (rank - 0.5) * 2
        lo, hi = col.min(), col.max()
        raw = (col - lo) / (hi - lo if hi > lo else 1) * 2 - 1
        out[:, c] = mix * uni + (1 - mix) * raw
    return out


def relax(P, radii, iters=170, pad=13, step=0.32):
    for _ in range(iters):
        d = P[:, None, :] - P[None, :, :]
        dist = np.sqrt((d * d).sum(-1)) + 1e-6
        mind = radii[:, None] + radii[None, :] + pad
        ov = np.maximum(0.0, mind - dist); np.fill_diagonal(ov, 0.0)
        f = (ov * 0.5 / dist)[..., None] * d
        P = P + np.clip(f.sum(axis=1), -8, 8) * step
    return P


def fit(P, box):
    x0, x1, y0, y1 = box
    for c, (a, b) in enumerate(((x0, x1), (y0, y1))):
        col = P[:, c]; lo, hi = col.min(), col.max()
        P[:, c] = a + (col - lo) / (hi - lo if hi > lo else 1) * (b - a)
    return P


def grid_boxes(cols, rows, x0=40, x1=1460, y0=105, y1=940, gx=18, gy=18):
    cw = (x1 - x0 - gx * (cols - 1)) / cols
    ch = (y1 - y0 - gy * (rows - 1)) / rows
    return [(x0 + c * (cw + gx), x0 + c * (cw + gx) + cw,
             y0 + r * (ch + gy), y0 + r * (ch + gy) + ch)
            for r in range(rows) for c in range(cols)]


def grouped_layout(field, order, boxes, seed=41):
    groups = defaultdict(list)
    for e in entities:
        groups[e.get(field, "其他")].append(e["id"])
    pos, info = {}, []
    for i, key in enumerate(order):
        members = groups.get(key, [])
        if i >= len(boxes):
            break
        box = boxes[i]
        info.append({"key":key, "box":box, "total":len(members)})
        if not members:
            continue
        if len(members) == 1:
            pos[members[0]] = ((box[0]+box[1])/2, (box[2]+box[3])/2)
            continue
        sub = G.subgraph(members)
        p = nx.spring_layout(sub, seed=seed+i, k=0.42, iterations=420, scale=1.0)
        P = spread(np.array([p[n] for n in members], dtype=float))
        rad = np.array([6 + min(11, math.sqrt(G.degree(n)) * 2.1) for n in members])
        P = relax(P, rad)
        # 留出区块标题空间
        fitbox = (box[0]+22, box[1]-22, box[2]+48, box[3]-24)
        P = fit(P, fitbox)
        for j, n in enumerate(members):
            pos[n] = (float(P[j,0]), float(P[j,1]))
    # 未出现在 order 中的分组放到最后可用格
    return pos, info


def force_layout():
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    main = list(comps[0]); pos = {}
    pm = nx.spring_layout(G.subgraph(main), seed=21, k=0.36, iterations=650, scale=1.0)
    P = spread(np.array([pm[n] for n in main], dtype=float))
    rad = np.array([6 + min(11, math.sqrt(G.degree(n)) * 2.1) for n in main])
    P = relax(P, rad); P = fit(P, (70, 1150, 105, 930))
    for i, n in enumerate(main):
        pos[n] = (float(P[i,0]), float(P[i,1]))
    rest = [c for c in comps[1:]]
    boxes = grid_boxes(3, 2, x0=1190, x1=1460, y0=120, y1=920, gx=12, gy=16)
    for idx, comp in enumerate(rest):
        members = list(comp); box = boxes[min(idx, len(boxes)-1)]
        cx, cy = (box[0]+box[1])/2, (box[2]+box[3])/2
        if len(members) == 1:
            pos[members[0]] = (cx, cy)
        else:
            pc = nx.spring_layout(G.subgraph(members), seed=70+idx, k=0.7, iterations=250)
            Q = fit(np.array([pc[m] for m in members], dtype=float), (-1,1,-1,1))
            R = min(box[1]-box[0], box[3]-box[2]) * 0.28
            for m, q in zip(members, Q):
                pos[m] = (cx + q[0]*R, cy + q[1]*R)
    info = [{"key":"主连通网络", "box":(55,1165,90,945), "total":len(main)},
            {"key":"小分量", "box":(1180,1470,100,935), "total":len(entities)-len(main)}]
    return pos, info

module_pos, module_info = grouped_layout("module", MODULES, grid_boxes(4,2), seed=41)
period_pos, period_info = grouped_layout("period", PERIODS, grid_boxes(3,2), seed=61)
region_pos, region_info = grouped_layout("region", REGIONS, grid_boxes(4,2), seed=81)
force_pos, force_info = force_layout()
LAYOUTS = {"module":module_pos, "period":period_pos, "region":region_pos, "force":force_pos}
LAYOUT_INFO = {"module":module_info, "period":period_info, "region":region_info, "force":force_info}

nodes = []
for e in entities:
    p = module_pos.get(e["id"], force_pos.get(e["id"], (750,500)))
    nodes.append({
        "id":e["id"], "label":e["label"], "en":e.get("en",""),
        "aliases":e.get("aliases",[]), "type":e["type"], "dates":e.get("dates",""),
        "desc":e.get("desc",""), "src":e.get("src",""), "conf":e.get("conf",""),
        "degree":e.get("degree",0), "ku":e.get("knowledge_unit_id",""),
        "module":e.get("module","其他"), "period":e.get("period","跨国参照"),
        "region":e.get("region","德国"), "color":TYPE_COLOR.get(e["type"],"#95A5A6"),
        "x":round(p[0],1), "y":round(p[1],1),
        "layouts":{k:[round(v[e["id"]][0],1), round(v[e["id"]][1],1)]
                   for k,v in LAYOUTS.items() if e["id"] in v},
    })

edges = []
for r in relations:
    if r["subj"] in ids and r["obj"] in ids:
        edges.append({"id":r["relation_id"],"s":r["subj"],"o":r["obj"],
                      "pred":r["pred"],"src":r["src"],"note":r["note"],"conf":r["conf"],
                      "color":PRED_COLOR.get(r["pred"],"#7F8C8D")})

src_out = [{"id":s["id"],"title":s["title"],"type":s["type"],"author":s.get("author",""),
            "bibliography":s.get("bibliography",""),"access":s.get("access",""),
            "status":s.get("status",""),"use":s.get("use","")} for s in sources]
facets = {
    "module":[k for k in MODULES if any(e.get("module")==k for e in entities)],
    "period":[k for k in PERIODS if any(e.get("period")==k for e in entities)],
    "region":[k for k in REGIONS if any(e.get("region")==k for e in entities)],
}
payload = json.dumps({
    "nodes":nodes,"edges":edges,"sources":src_out,"stats":stats,
    "typeColor":TYPE_COLOR,"predColor":PRED_COLOR,"facets":facets,
    "layoutInfo":LAYOUT_INFO,"W":W,"H":H,
    "repo":"https://github.com/xunxukun6-star/bauhaus-design-history-kb",
}, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>包豪斯专题知识库 · 动态知识元图谱 v1.3</title>
<style>
:root{--bg:#f5f6f8;--panel:#fff;--line:#dfe3e8;--text:#1f2933;--muted:#6b7785;--accent:#1F618D;--chip:#eef2f6}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:"Microsoft YaHei","PingFang SC","Hiragino Sans GB",sans-serif;background:var(--bg);color:var(--text)}
body.dark{--bg:#161b22;--panel:#1e2530;--line:#303a47;--text:#e6edf3;--muted:#9aa7b4;--accent:#58a6ff;--chip:#252d38}
header{height:58px;display:flex;align-items:center;gap:12px;padding:0 18px;background:var(--panel);border-bottom:1px solid var(--line)}
header h1{font-size:15px;margin:0;letter-spacing:.3px;white-space:nowrap}
.badges{display:flex;gap:7px;flex-wrap:wrap}
.badge{font-size:11px;color:var(--muted);background:var(--chip);border:1px solid var(--line);border-radius:20px;padding:3px 9px;white-space:nowrap}
.spacer{flex:1}
header a{font-size:12px;color:var(--accent);text-decoration:none;white-space:nowrap}
header button{font-size:12px;padding:5px 10px;border:1px solid var(--line);background:var(--chip);color:var(--text);border-radius:6px;cursor:pointer}
header button:hover{border-color:var(--accent)}
#app{display:flex;height:calc(100% - 58px);min-height:0}
aside{width:252px;flex:0 0 252px;background:var(--panel);border-right:1px solid var(--line);overflow-y:auto;padding:14px}
aside.right{width:360px;flex:0 0 360px;border-right:none;border-left:1px solid var(--line)}
.sec{margin-bottom:17px}
.sec h3{font-size:11px;color:var(--muted);font-weight:600;letter-spacing:1.1px;margin:0 0 8px}
input[type=text]{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:7px;background:var(--bg);color:var(--text);font-size:13px;outline:none}
input[type=text]:focus{border-color:var(--accent)}
.chips{display:flex;flex-wrap:wrap;gap:5px}
.chip{font-size:11px;padding:4px 7px;border:1px solid var(--line);border-radius:5px;background:var(--bg);cursor:pointer;user-select:none;display:flex;align-items:center;gap:5px}
.chip .dot{width:8px;height:8px;border-radius:50%;flex:0 0 8px}
.chip.off{opacity:.35;text-decoration:line-through}
.chip:hover{border-color:var(--accent)}
label.row{display:flex;align-items:center;gap:7px;font-size:12px;margin:6px 0;cursor:pointer}
select{width:100%;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--text);font-size:12px;margin-bottom:7px}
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
.srcbox b{color:var(--accent)} .srcbox a{color:var(--accent)}
.srcref{cursor:pointer;border-bottom:1px dashed var(--accent)}
.rel{font-size:11.5px;border-left:3px solid var(--accent);padding:7px 9px;margin-bottom:7px;background:var(--bg);border-radius:0 6px 6px 0;line-height:1.6}
.rel .rid{font-family:Consolas,monospace;font-size:10px;color:var(--muted)}
.rel .who{cursor:pointer;color:var(--accent);font-weight:600}
.rel .note{color:var(--muted)}
.empty{font-size:12px;color:var(--muted);line-height:1.9}
.statgrid{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-bottom:12px}
.statcard{background:var(--bg);border:1px solid var(--line);border-radius:7px;padding:8px 10px}
.statcard b{display:block;font-size:18px;color:var(--accent)} .statcard span{font-size:10px;color:var(--muted)}
.legend{font-size:11px;color:var(--muted);line-height:1.8}
.node{cursor:pointer} .node circle{stroke:#fff;stroke-width:1.6}
.node text{font-size:10px;font-weight:600;pointer-events:none;paint-order:stroke;stroke:rgba(255,255,255,.85);stroke-width:2.6px;stroke-linejoin:round}
.edge{fill:none;stroke-linecap:round}
</style>
</head>
<body>
<header>
  <h1>包豪斯（1919—1933）及其国际传播 · 动态知识元图谱</h1>
  <div class="badges" id="badges"></div><span class="spacer"></span>
  <a id="repoLink" href="#" target="_blank">GitHub 仓库 ↗</a>
  <button onclick="resetView()">全图</button>
  <button onclick="toggleTheme()">明/暗</button>
  <button onclick="exportSVG()">导出 SVG</button>
</header>
<div id="app">
  <aside>
    <div class="sec"><h3>检索知识元</h3>
      <input type="text" id="search" placeholder="名称 / 别名 / KU / ID，回车定位" autocomplete="off">
      <div style="font-size:11px;color:var(--muted);margin-top:6px" id="searchInfo">输入即高亮，回车定位并打开详情</div>
    </div>
    <div class="sec"><h3>布局模式</h3>
      <select id="layoutSel">
        <option value="module">主题模块分区（8 模块）</option>
        <option value="period">历史时期分区（6 时期）</option>
        <option value="region">地域分区（7 地域）</option>
        <option value="force">全局力导向</option>
      </select>
      <div style="font-size:11px;color:var(--muted)">切换布局会重新排列节点，不改变筛选条件。</div>
    </div>
    <div class="sec"><h3>导航维度</h3>
      <select id="moduleSel"></select><select id="periodSel"></select><select id="regionSel"></select>
    </div>
    <div class="sec"><h3>实体类型</h3><div class="chips" id="typeChips"></div></div>
    <div class="sec"><h3>关系类型</h3><div class="chips" id="predChips"></div></div>
    <div class="sec"><h3>显示选项</h3>
      <label class="row"><input type="checkbox" id="focusMode"> 仅显示选中节点的一阶邻居</label>
      <label class="row"><input type="checkbox" id="crossMode"> 显示跨区连接（模块 / 时期 / 地域）</label>
      <select id="labelSel"><option value="main">主要节点标签（默认）</option><option value="all">全部标签</option><option value="none">隐藏标签</option></select>
      <select id="confSel"><option value="low">全部置信度</option><option value="medium">medium 及以上</option><option value="high">仅 high</option></select>
      <div id="visibleStat" style="font-size:11px;color:var(--accent);margin-top:7px"></div>
    </div>
    <div class="sec"><h3>图例</h3><div class="legend">节点按实体类型着色，大小随关联度数递增；边按关系类型着色。实线 = high，虚线 = medium / low。分区布局默认只显示区内关系，勾选「显示跨区连接」可看跨模块 / 跨时期 / 跨地域联系。同一对节点的多种关系以曲线分开。</div></div>
  </aside>
  <div id="stage">
    <svg id="svg" viewBox="0 0 1500 1000" preserveAspectRatio="xMidYMid meet">
      <g id="viewport"><g id="bgLayer"></g><g id="edgesLayer"></g><g id="nodesLayer"></g></g>
    </svg>
    <div class="hint">滚轮缩放 · 拖拽空白平移 · 拖拽节点调整 · 点击查详情 · 左侧可切换四种布局</div>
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
  typeOn:new Set(Object.keys(KB.typeColor)), predOn:new Set(Object.keys(KB.predColor)),
  conf:"low", focus:false, cross:false, labelMode:"main", layout:"module",
  module:"all", period:"all", region:"all", selected:null,
  tx:0, ty:0, scale:1,
};
const CONF_RANK={low:0,medium:1,high:2};
const svg=document.getElementById("svg"), vp=document.getElementById("viewport");
const eLayer=document.getElementById("edgesLayer"), nLayer=document.getElementById("nodesLayer"), bgLayer=document.getElementById("bgLayer");
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function mk(tag,attrs){const el=document.createElementNS(NS,tag);for(const k in attrs)el.setAttribute(k,attrs[k]);return el;}
function svgPoint(cx,cy){const r=svg.getBoundingClientRect(),k=Math.min(r.width/KB.W,r.height/KB.H);return {x:(cx-r.left-(r.width-KB.W*k)/2)/k,y:(cy-r.top-(r.height-KB.H*k)/2)/k,k:1/k};}
function applyTransform(){vp.setAttribute("transform",`translate(${state.tx},${state.ty}) scale(${state.scale})`);}
function nodePos(n){const p=n.layouts&&n.layouts[state.layout];return p?{x:p[0],y:p[1]}:{x:n.x,y:n.y};}

document.getElementById("repoLink").href=KB.repo;
document.getElementById("badges").innerHTML=[
 ["知识元",KB.stats["知识元总数"]],["知识关系",KB.stats["知识关系总数"]],
 ["文献来源",KB.stats["文献来源总数"]],["最大连通分量",KB.stats["最大连通分量节点数"]+" 节点"]
].map(([k,v])=>`<span class="badge">${k} <b>${v}</b></span>`).join("");

function buildChips(host,obj,set){
 host.innerHTML=Object.keys(obj).map(k=>`<span class="chip" data-k="${esc(k)}"><i class="dot" style="background:${obj[k]}"></i>${esc(k)}</span>`).join("");
 host.querySelectorAll(".chip").forEach(c=>c.onclick=()=>{const k=c.dataset.k;if(set.has(k)){set.delete(k);c.classList.add("off");}else{set.add(k);c.classList.remove("off");}render();});
}
buildChips(document.getElementById("typeChips"),KB.typeColor,state.typeOn);
buildChips(document.getElementById("predChips"),KB.predColor,state.predOn);
function fillSelect(id,label,values,key){
 const el=document.getElementById(id);
 el.innerHTML=`<option value="all">${label}：全部</option>`+values.map(v=>`<option value="${esc(v)}">${esc(v)}</option>`).join("");
 el.onchange=e=>{state[key]=e.target.value;render();};
}
fillSelect("moduleSel","主题模块",KB.facets.module,"module");
fillSelect("periodSel","历史时期",KB.facets.period,"period");
fillSelect("regionSel","地域",KB.facets.region,"region");
document.getElementById("layoutSel").onchange=e=>{state.layout=e.target.value;state.selected=null;state.tx=0;state.ty=0;state.scale=1;render();};
document.getElementById("focusMode").onchange=e=>{state.focus=e.target.checked;render();};
document.getElementById("crossMode").onchange=e=>{state.cross=e.target.checked;render();};
document.getElementById("labelSel").onchange=e=>{state.labelMode=e.target.value;render();};
document.getElementById("confSel").onchange=e=>{state.conf=e.target.value;render();};

function visibleNodeIds(){
 let s=new Set(KB.nodes.filter(n=>state.typeOn.has(n.type)&&CONF_RANK[n.conf]>=CONF_RANK[state.conf]
   &&(state.module==="all"||n.module===state.module)
   &&(state.period==="all"||n.period===state.period)
   &&(state.region==="all"||n.region===state.region)).map(n=>n.id));
 if(state.focus&&state.selected&&s.has(state.selected)){
  const keep=new Set([state.selected]);
  KB.edges.forEach(e=>{if(e.s===state.selected)keep.add(e.o);if(e.o===state.selected)keep.add(e.s);});
  s=new Set([...s].filter(id=>keep.has(id)));
 }
 return s;
}
function visibleEdges(vset){
 return KB.edges.filter(e=>{
  if(!vset.has(e.s)||!vset.has(e.o)||!state.predOn.has(e.pred)||CONF_RANK[e.conf]<CONF_RANK[state.conf])return false;
  if(state.layout!=="force"&&!state.cross){
   const a=nodeById[e.s],b=nodeById[e.o];
   if(a[state.layout]!==b[state.layout])return false;
  }
  return true;
 });
}
function relatedIds(id){const s=new Set([id]);KB.edges.forEach(e=>{if(e.s===id)s.add(e.o);if(e.o===id)s.add(e.s);});return s;}

function renderBackground(vset){
 bgLayer.innerHTML="";
 const dark=document.body.classList.contains("dark");
 KB.layoutInfo[state.layout].forEach((info,i)=>{
  const [x0,x1,y0,y1]=info.box;
  const visible=KB.nodes.filter(n=>vset.has(n.id)&&n[state.layout]===info.key).length;
  bgLayer.appendChild(mk("rect",{x:x0,y:y0,width:x1-x0,height:y1-y0,rx:10,
   fill:dark?"#202936":"#ffffff","fill-opacity":dark?"0.55":"0.72",
   stroke:dark?"#3a4656":"#d7dde4","stroke-width":"1"}));
  const t=mk("text",{x:x0+14,y:y0+25,fill:dark?"#c9d4df":"#52616f","font-size":"13","font-weight":"700","font-family":"Microsoft YaHei,sans-serif"});
  t.textContent=`${info.key}  ${visible}/${info.total}`;bgLayer.appendChild(t);
 });
 if(state.layout==="force"){
  const t=mk("text",{x:1325,y:955,"text-anchor":"middle",fill:dark?"#9aa7b4":"#7b8896","font-size":"11","font-family":"Microsoft YaHei,sans-serif"});
  t.textContent="小分量";bgLayer.appendChild(t);
 }
}
function edgePath(a,b,curve){
 const dx=b.x-a.x,dy=b.y-a.y,cx=(a.x+b.x)/2-dy*curve,cy=(a.y+b.y)/2+dx*curve;
 return `M ${a.x} ${a.y} Q ${cx} ${cy} ${b.x} ${b.y}`;
}
function renderEdges(ves){
 eLayer.innerHTML="";
 const groups={};
 ves.forEach(e=>{const k=[e.s,e.o].sort().join("|");(groups[k]||(groups[k]=[])).push(e);});
 Object.values(groups).forEach(arr=>arr.forEach((e,i)=>{
  const a=nodeById[e.s],b=nodeById[e.o];if(!a||!b)return;
  const pa=nodePos(a),pb=nodePos(b),curve=(i-(arr.length-1)/2)*0.16;
  const active=!state.selected||e.s===state.selected||e.o===state.selected;
  const p=mk("path",{d:edgePath(pa,pb,curve),stroke:e.color,"stroke-width":active?1.9:0.7,
   "stroke-opacity":active?0.82:0.08,"stroke-dasharray":e.conf==="high"?"none":"4 4",class:"edge"});
  p.dataset.rid=e.id;p.dataset.s=e.s;p.dataset.o=e.o;p.dataset.curve=curve;
  eLayer.appendChild(p);
 }));
}
function render(){
 const vset=visibleNodeIds(),ves=visibleEdges(vset),near=state.selected?relatedIds(state.selected):null;
 document.getElementById("visibleStat").textContent=`当前可见 ${vset.size} 个知识元 / ${ves.length} 条关系`;
 renderBackground(vset);renderEdges(ves);nLayer.innerHTML="";
 KB.nodes.forEach(n=>{
  if(!vset.has(n.id))return;
  const p=nodePos(n),active=!state.selected||near.has(n.id),isSel=state.selected===n.id;
  const g=mk("g",{class:"node","data-id":n.id,transform:`translate(${p.x},${p.y})`,opacity:active?1:0.12});
  const r=6+Math.min(11,Math.sqrt(n.degree)*2.1);
  const tip=mk("title");tip.textContent=`${n.label}｜${n.type}｜${n.module}｜${n.period}｜${n.region}｜出处 ${n.src}｜${n.ku}｜关联度 ${n.degree}`;g.appendChild(tip);
  g.appendChild(mk("circle",{r:r,fill:n.color,"fill-opacity":isSel?1:0.9,stroke:isSel?"#111":"#fff","stroke-width":isSel?3:1.6}));
  const showLab=state.labelMode==="all"||(state.labelMode==="main"&&(n.degree>=5||n.type==="机构"||n.type==="流派/运动"||n.type==="课程/工作室"));
  if(showLab){
   const t=mk("text",{x:r+3,y:3.5,fill:document.body.classList.contains("dark")?"#e6edf3":"#1f2933","font-family":"Microsoft YaHei,sans-serif","font-weight":"600",stroke:document.body.classList.contains("dark")?"rgba(22,27,34,.9)":"rgba(255,255,255,.9)","stroke-width":"2.6px","paint-order":"stroke","stroke-linejoin":"round"});
   t.dataset.role="label";t.textContent=n.label.length>11?n.label.slice(0,10)+"…":n.label;g.appendChild(t);
  }
  g.onclick=ev=>{ev.stopPropagation();select(n.id);};g.onmousedown=ev=>startDragNode(ev,n);nLayer.appendChild(g);
 });
 applyTransform();if(state.selected)renderDetail(state.selected);else renderOverview();
}

svg.addEventListener("wheel",ev=>{ev.preventDefault();const p=svgPoint(ev.clientX,ev.clientY),f=ev.deltaY<0?1.14:1/1.14,ns=Math.min(6,Math.max(0.28,state.scale*f));state.tx=p.x-(p.x-state.tx)*(ns/state.scale);state.ty=p.y-(p.y-state.ty)*(ns/state.scale);state.scale=ns;applyTransform();},{passive:false});
let drag=null;
svg.addEventListener("mousedown",ev=>{if(ev.target.closest(".node"))return;drag={kind:"pan",x:ev.clientX,y:ev.clientY,tx:state.tx,ty:state.ty};svg.classList.add("grabbing");});
window.addEventListener("mousemove",ev=>{
 if(!drag)return;const K=svgPoint(ev.clientX,ev.clientY).k;
 if(drag.kind==="pan"){state.tx=drag.tx+(ev.clientX-drag.x)*K;state.ty=drag.ty+(ev.clientY-drag.y)*K;applyTransform();}
 else{
  const n=drag.node,k2=K/state.scale,p=nodePos(n);p[0]=drag.nx+(ev.clientX-drag.x)*k2;p[1]=drag.ny+(ev.clientY-drag.y)*k2;
  if(n.layouts)n.layouts[state.layout]=p;else{n.x=p[0];n.y=p[1];}
  drag.g.setAttribute("transform",`translate(${p[0]},${p[1]})`);
  renderEdges(visibleEdges(visibleNodeIds()));
 }
});
window.addEventListener("mouseup",()=>{drag=null;svg.classList.remove("grabbing");});
function startDragNode(ev,n){ev.stopPropagation();const p=nodePos(n);drag={kind:"node",x:ev.clientX,y:ev.clientY,nx:p[0],ny:p[1],node:n,g:ev.target.closest(".node")};}
function resetView(){state.tx=0;state.ty=0;state.scale=1;state.selected=null;render();}
function centerOn(n){const p=nodePos(n);state.scale=1.7;state.tx=750-p[0]*state.scale;state.ty=500-p[1]*state.scale;applyTransform();}
function select(id){state.selected=id;centerOn(nodeById[id]);render();}
svg.addEventListener("click",ev=>{if(!ev.target.closest(".node")){state.selected=null;render();}});

function srcHtml(src){const [sid,page]=String(src).split("@"),s=srcById[sid],label=sid+(page?" · "+page:"");if(!s)return `<span class="srcref">${esc(label)}</span>`;return `<span class="srcref" onclick="showSrc('${sid}')">${esc(label)} ↗</span>`;}
function showSrc(sid){
 const s=srcById[sid];if(!s)return;const urls=(s.access||"").match(/https?:\/\/[^\s；;，,]+/g)||[];
 document.getElementById("detail").innerHTML=`<div class="sec"><h3>来源登记 · ${esc(sid)}</h3><div style="font-size:14px;font-weight:600;line-height:1.5;margin-bottom:8px">${esc(s.title)}</div><div class="kv"><b>类型</b>${esc(s.type)}<br><b>责任者</b>${esc(s.author||"—")}<br><b>书目</b>${esc(s.bibliography||"—")}<br><b>核验级别</b>${esc(s.status||"—")}<br><b>用途</b>${esc(s.use||"—")}</div>${urls.length?`<div class="srcbox"><b>获取地址</b><br>${urls.map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(u)}</a>`).join("<br>")}</div>`:`<div class="srcbox">本项为教材章节 / 纸本著录，无在线获取地址；页码见知识元出处标注。</div>`}<button style="font-size:12px;padding:6px 12px;border:1px solid var(--line);background:var(--chip);color:var(--text);border-radius:6px;cursor:pointer" onclick="state.selected=null;render()">返回图谱</button></div>`;
}
function renderDetail(id){
 const n=nodeById[id],rels=KB.edges.filter(e=>e.s===id||e.o===id);
 const relHtml=rels.map(e=>{const out=e.s===id,other=nodeById[out?e.o:e.s];return `<div class="rel" style="border-left-color:${e.color}"><span class="rid">${esc(e.id)}</span> · ${esc(e.pred)} ${out?"→":"←"} <span class="who" onclick="select('${esc(other.id)}')">${esc(other.label)}</span><br><span class="note">${esc(e.note||"")}</span><br><span class="rid">出处 ${esc(e.src)} · 置信度 ${esc(e.conf)}</span></div>`;}).join("");
 document.getElementById("detail").innerHTML=`<h2>${esc(n.label)}</h2><div class="en">${esc(n.en||"")} ${n.dates?" · "+esc(n.dates):""}</div><div style="margin-bottom:10px"><span class="pill" style="border-color:${n.color};color:${n.color}">${esc(n.type)}</span><span class="pill">${esc(n.module)}</span><span class="pill">${esc(n.period)}</span><span class="pill">${esc(n.region)}</span><span class="pill">置信度 ${esc(n.conf)}</span><span class="pill">关联度 ${n.degree}</span><span class="pill" style="font-family:Consolas,monospace">${esc(n.ku)}</span></div><div class="kv">${n.aliases.length?`<b>别名</b>${esc(n.aliases.join(" / "))}<br>`:""}<b>ID</b><span style="font-family:Consolas,monospace">${esc(n.id)}</span><br><b>出处</b>${srcHtml(n.src)}</div><div class="srcbox" style="font-size:12px;line-height:1.8">${esc(n.desc||"")}</div><div class="sec"><h3>关联关系（${rels.length} 条）</h3>${relHtml||'<div class="empty">无关联关系</div>'}</div>`;
}
function renderOverview(){
 const s=KB.stats;
 document.getElementById("detail").innerHTML=`<div class="sec"><h3>知识库概览</h3><div class="statgrid"><div class="statcard"><b>${s["知识元总数"]}</b><span>知识元</span></div><div class="statcard"><b>${s["知识关系总数"]}</b><span>知识关系</span></div><div class="statcard"><b>${s["文献来源总数"]}</b><span>文献来源</span></div><div class="statcard"><b>${s["孤立知识元数"]}</b><span>孤立知识元</span></div></div><div class="empty"><b style="color:var(--text)">四种阅读方式</b><br>· 主题模块：看教育、作品、视觉、建筑、生产、传播、档案如何互锁。<br>· 历史时期：看前史、魏玛、德绍、柏林、流散与跨国参照。<br>· 地域：看德国、美国、苏联、法国等空间的迁移与接受。<br>· 全局力导向：看跨模块的隐性关联。<br><br>· 点击节点 → 查看 KU 锚点、三维导航标签、描述、出处与关系。<br>· 点击出处 → 打开来源登记卡；点击关系对端 → 跳转。<br>· 多关系节点对以曲线分开，避免关系重叠。<br><br><b style="color:var(--text)">结构指标</b><br>实体类型 ${Object.keys(s["实体类型分布"]).length} 类 · 关系类型 ${Object.keys(s["关系类型分布"]).length} 类<br>最大连通分量 ${s["最大连通分量节点数"]} 节点 · 平均度 ${s["平均度"]}<br>悬空引用 ${s["核验"]["悬空引用"]} · 无效出处 ${s["核验"]["无效出处"]}</div></div>`;
}

const search=document.getElementById("search");
search.addEventListener("input",()=>{const q=search.value.trim().toLowerCase();let hit=0;nLayer.querySelectorAll(".node").forEach(g=>{const n=nodeById[g.dataset.id],hay=[n.label,n.en,n.id,n.ku,...(n.aliases||[])].join(" ").toLowerCase(),ok=!q||hay.includes(q);if(ok)hit++;g.setAttribute("opacity",ok?"1":"0.08");});document.getElementById("searchInfo").textContent=q?`匹配 ${hit} 个知识元，回车定位第一个`:"输入即高亮，回车定位并打开详情";});
search.addEventListener("keydown",ev=>{if(ev.key!=="Enter")return;const q=search.value.trim().toLowerCase();if(!q)return;const n=KB.nodes.find(n=>[n.label,n.en,n.id,n.ku,...(n.aliases||[])].join(" ").toLowerCase().includes(q));if(n)select(n.id);});

function exportSVG(){const clone=svg.cloneNode(true);clone.setAttribute("xmlns",NS);clone.setAttribute("width",String(KB.W));clone.setAttribute("height",String(KB.H));clone.setAttribute("style","background:#ffffff;font-family:Microsoft YaHei,sans-serif");const blob=new Blob(['<?xml version="1.0" encoding="UTF-8"?>\n'+new XMLSerializer().serializeToString(clone)],{type:"image/svg+xml;charset=utf-8"});const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="包豪斯知识图谱_当前视图.svg";a.click();URL.revokeObjectURL(a.href);}
function toggleTheme(){const dark=document.body.classList.toggle("dark");render();}
render();
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
html = HTML.replace("__PAYLOAD__", payload)
for path in (OUT, os.path.join(BASE, "index.html")):
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
print(f"生成: {OUT}")
print(f"节点 {len(nodes)} / 关系 {len(edges)} / 来源 {len(src_out)}")
print(f"布局: module / period / region / force")
print(f"大小 {os.path.getsize(OUT)/1024:.1f} KB")
