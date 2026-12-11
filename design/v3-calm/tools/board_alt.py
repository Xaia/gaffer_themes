from kit import *

SUB = [  # key, name, cat, icon, typ, (col,row)
    ("asset", "creatureAsset", "source", "file", "SceneReader"), ("key", "keyLight", "source", "light", "PxrRectLight"),
    ("world", "world", "scene", "group", "Group"), ("surf", "skinSurface", "look", "shader", "PxrSurface"),
    ("assign", "assignSkin", "look", "brush", "ShaderAssignment"), ("opts", "renderSettings", "globals", "sliders", "StandardOptions"),
    ("ipr", "ipr", "task", "ipr", "InteractiveRender")]

def compact_node(x, y, nm, cat, sel=False, err=False):
    w = max(96, text_w(nm, 11.5) + 30)
    o = ""
    if sel: o += f'<rect x="{x-3}" y="{y-3}" width="{w+6}" height="28" rx="6" fill="none" stroke="{C["accent"]}" stroke-width="1.8"/>'
    o += f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="4" fill="{mix(C["body"], CAT[cat], .35)}" stroke="{C["edge"]}"/><rect x="{x}" y="{y}" width="5" height="22" rx="2" fill="{CAT[cat]}"/>'
    o += f'<text x="{x+12}" y="{y+15}" font-size="11.5" font-weight="600" fill="{C["fg"]}">{nm}</text>'
    o += f'<circle cx="{x+w/2}" cy="{y}" r="3" fill="{PLUG["scene"][0]}"/><circle cx="{x+w/2}" cy="{y+22}" r="3" fill="{PLUG["scene"][0]}"/>'
    return o, (x+w/2, y), (x+w/2, y+22), w

def compact():
    o = []; P = {}
    pos = {"asset": (60, 40), "key": (220, 40), "world": (150, 110), "surf": (30, 180), "assign": (150, 180), "opts": (150, 250), "ipr": (150, 320)}
    for k, nm, cat, ic, t in SUB:
        s, i, ou, w = compact_node(*pos[k], nm, cat, sel=(k == "assign")); P[k] = (i, ou, w); o.append(s)
    W = []
    def wr(a, b, t="scene"): W.append(f'<path d="M{a[0]},{a[1]} C{a[0]},{a[1]+30} {b[0]},{b[1]-30} {b[0]},{b[1]}" stroke="{PLUG[t][0]}" stroke-width="1.5" fill="none"/>')
    wr(P["asset"][1], P["world"][0]); wr(P["key"][1], P["world"][0]); wr(P["world"][1], P["assign"][0]); wr(P["assign"][1], P["opts"][0]); wr(P["opts"][1], P["ipr"][0])
    sx = pos["surf"][0] + P["surf"][2]; W.append(f'<path d="M{sx},{pos["surf"][1]+11} H{pos["assign"][0]}" stroke="{PLUG["shader"][0]}" stroke-width="1.5"/>')
    return svg(760, 440, f'<g transform="translate(170,12) scale(1.18)">{"".join(W + o)}</g>', bg=C["graph"], dots=True)

def rich():
    o = []; W = []
    def card(x, y, nm, cat, ic, typ, rows, thumb=None, sel=False, w=230):
        th = (70 if w > 200 else 96) if thumb else 0
        h = 38 + th + 22 * len(rows) + 8
        s = ""
        if sel: s += f'<rect x="{x-4}" y="{y-4}" width="{w+8}" height="{h+8}" rx="11" fill="none" stroke="{C["accent"]}" stroke-width="2"/>'
        s += f'<rect x="{x}" y="{y+3}" width="{w}" height="{h}" rx="8" fill="#000" opacity=".35"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{C["body"]}" stroke="{C["edge"]}"/>'
        s += f'<path d="M{x},{y+8} a8,8 0 0 1 8,-8 h{w-16} a8,8 0 0 1 8,8 v30 h-{w} z" fill="{mix(C["body"], CAT[cat], .55)}"/>'
        s += f'<rect x="{x+8}" y="{y+8}" width="22" height="22" rx="6" fill="{mix(CAT[cat], "#000000", .2)}"/>' + icon(ic, x+12, y+12, 14)
        s += f'<text x="{x+38}" y="{y+18}" font-size="12.5" font-weight="600" fill="{C["fg"]}">{nm}</text><text x="{x+38}" y="{y+31}" font-size="10" fill="{C["faded"]}">{typ}</text>'
        yy = y + 38
        if thumb:
            s += f'<rect x="{x+8}" y="{yy+6}" width="{w-16}" height="{th-12}" rx="4" fill="{thumb}"/>'
            yy += th
        for (lab, val, pt) in rows:
            s += f'<circle cx="{x}" cy="{yy+11}" r="4" fill="{PLUG[pt][0]}" stroke="{C["graph"]}" stroke-width="1.5"/><text x="{x+12}" y="{yy+15}" font-size="11" fill="{C["faded"]}">{lab}</text><text x="{x+w-10}" y="{yy+15}" text-anchor="end" font-size="10.5" font-family="{MONO}" fill="{C["fg"]}">{val}</text>'
            yy += 22
        return s, (x+w, y+38+th+11), (x, y+38+th+11), (x+w, y+38+th+11+22*(len(rows)-1))
    o.append('<defs><radialGradient id="rsph" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#e8c8b0"/><stop offset=".5" stop-color="#a07a64"/><stop offset="1" stop-color="#2a201b"/></radialGradient>'
             '<linearGradient id="rsc" x1="0" x2="1"><stop offset="0" stop-color="#3a3f47"/><stop offset="1" stop-color="#5a6270"/></linearGradient></defs>')
    a = card(20, 20, "world", "scene", "group", "Group", [("in0", "creatureAsset", "scene"), ("in1", "keyLight", "scene"), ("out", "", "scene")], thumb="url(#rsc)")
    b = card(20, 222, "skinSurface", "look", "shader", "PxrSurface", [("baseColor", "0.62 .44 .38", "color"), ("roughness", "0.350", "float"), ("sssGain", "0.820", "float"), ("out", "", "shader")], thumb="url(#rsph)")
    c = card(300, 150, "assignSkin", "look", "brush", "ShaderAssignment", [("in", "", "scene"), ("shader", "", "shader"), ("filter", "", "filter"), ("out", "", "scene")], sel=True)
    d = card(560, 40, "ipr", "task", "ipr", "InteractiveRender", [("in", "", "scene"), ("state", "running", "string")], thumb="url(#rsph)", w=190)
    W.append(f'<path d="M{a[3][0]},{a[3][1]} C{a[3][0]+50},{a[3][1]} {c[2][0]-50},{c[2][1]} {c[2][0]},{c[2][1]}" stroke="{PLUG["scene"][0]}" stroke-width="2" fill="none"/>')
    W.append(f'<path d="M{b[3][0]},{b[3][1]} C{b[3][0]+50},{b[3][1]} {c[2][0]-50},{c[2][1]+22} {c[2][0]},{c[2][1]+22}" stroke="{PLUG["shader"][0]}" stroke-width="2" fill="none"/>')
    W.append(f'<path d="M{c[3][0]},{c[3][1]} C{c[3][0]+40},{c[3][1]} {d[2][0]-40},{d[2][1]} {d[2][0]},{d[2][1]}" stroke="{PLUG["scene"][0]}" stroke-width="2" fill="none"/>')
    o += W + [a[0], b[0], c[0], d[0]]
    o.append(f'<text x="300" y="424" font-size="11" fill="{C["faded"]}">4 of 7 nodes fit · creatureAsset, keyLight, renderSettings off-screen</text>')
    return svg(760, 440, "".join(o), bg=C["graph"], dots=True)

def plus():
    o = []; W = []
    n = {}
    def N(k, *a, **kw): s, P = node(*a, **kw); n[k] = P; o.append(s)
    N("asset", 40, 30, "creatureAsset", "source", "file", typ="SceneReader", w=170, ins=())
    N("key", 230, 30, "keyLight", "source", "light", typ="PxrRectLight", w=160, ins=(), badges=("expr",))
    N("world", 140, 110, "world", "scene", "group", typ="Group", w=160, array=("scene", 2, 3))
    rows = [("baseColor", "0.62 .44 .38", "color"), ("roughness", "0.350", "float"), ("sssGain", "0.820", "float")]
    N("surf", 440, 120, "skinSurface", "look", "shader", typ="PxrSurface", w=220, ins=(), outs=(), left="shader", lod="near", rows=rows)
    N("assign", 130, 200, "assignSkin", "look", "brush", typ="ShaderAssignment", w=190, right="shader", state=("selected",), badges=("cached",))
    N("opts", 135, 280, "renderSettings", "globals", "sliders", typ="StandardOptions", w=180, badges=("sheet",))
    N("ipr", 135, 356, "ipr", "task", "ipr", typ="InteractiveRender", w=180, outs=(), state=("focus",), badges=("compute",))
    W.append(wire(n["asset"]["out0"], n["world"]["in0"]) + wire(n["key"]["out0"], n["world"]["in1"]) + wire(n["world"]["out0"], n["assign"]["in0"], state="up"))
    W.append(wire(n["surf"]["L"], n["assign"]["R"], "shader", (-1, 0), (-1, 0), state="up") + wire(n["assign"]["out0"], n["opts"]["in0"]) + wire(n["opts"]["out0"], n["ipr"]["in0"]))
    o.insert(0, "".join(W))
    o.append(f'<g transform="translate(440,96)"><rect width="128" height="18" rx="9" fill="{C["s4"]}" stroke="{C["s6"]}"/><text x="64" y="12.5" text-anchor="middle" font-size="10" fill="{C["faded"]}">PIN · plug rows</text></g>')
    return svg(760, 440, "".join(o), bg=C["graph"], dots=True)

def board():
    cols = [("A", "Compact", "Nuke / Katana", compact(), "28 nodes per 1080p screen",
             ["Densest: fits huge production graphs", "Fast to draw and read for experts", "Familiar to Nuke/Katana users"],
             ["No room for badges, types or state", "Shader networks become unreadable dots", "Closest to a reskin, which is what v1 was criticised for"]),
            ("B", "Rich", "Substance / Blender / ComfyUI", rich(), "6 nodes per 1080p screen",
             ["Thumbnails and parameters right on the canvas", "Great for shader networks", "Very approachable"],
             ["4× less dense: a 300-node lookdev script becomes a scroll-fest", "Thumbnails cost a compute per node, which fights Gaffer's lazy evaluation", "Duplicates the Node Editor"]),
            ("C", "Compact-plus · recommended", "v2 default + LOD + pin", plus(), "18 nodes per 1080p screen",
             ["Mid LOD stays compact enough for production scale", "State and type visible on every node", "Rich rows only where you want them: pinned nodes or zoom > 150%", "Same code path as the LOD system: one feature, not two"],
             ["More states to design and test", "Pinning is one more concept to learn"])]
    cards = ""
    for L, t, src, sv, dens, pros, cons in cols:
        rec = L == "C"
        cards += (f'<div class="card g" style="flex:1;padding:0;overflow:hidden;{"box-shadow:0 0 0 2px " + C["accent"] if rec else ""}">'
                  f'<div style="padding:16px 18px 10px;display:flex;align-items:baseline;gap:12px"><b style="font-size:26px;color:{C["accent"] if rec else C["fg"]}">{L}</b><b style="font-size:18px">{t}</b><span class="note">{src}</span>'
                  f'<span style="margin-left:auto" class="tag t-meta">{dens}</span></div>{sv}'
                  f'<div style="display:flex;gap:18px;padding:14px 18px 18px"><div style="flex:1;min-width:0"><div class="note" style="color:{C["success"]};font-weight:700;margin-bottom:4px">+</div>' + "".join(f'<div class="note">{p}</div>' for p in pros) + '</div>'
                  f'<div style="flex:1;min-width:0"><div class="note" style="color:{C["error"]};font-weight:700;margin-bottom:4px">−</div>' + "".join(f'<div class="note">{c}</div>' for c in cons) + '</div></div></div>')
    body = f'''<div class="kicker">GAFFER v2 · GRAPH EDITOR · BOARD 9 · DIRECTION</div><h1>Alternative directions: compact or rich</h1>
    <div class="lede">The same 7-node lookdev subgraph drawn three ways at the same zoom. Pick based on what Gaffer graphs really look like: hundreds of scene-processing nodes with a few shader networks. That is a compact problem with rich islands.</div>
    <div class="row" style="margin-top:28px;gap:24px">{cards}</div>
    <div class="card" style="margin-top:24px"><h2>Recommendation: C, Compact-plus</h2><div class="note" style="font-size:14px;line-height:1.6">
    Go with <b>C</b>. A Gaffer script is a long vertical river of scene filters where density wins, so a full Substance-style canvas (B) would make every production script 4× taller for a benefit that only shader networks get. A pure Nuke-style compact canvas (A) can't carry the state Gaffer users need to see (bypass, context, expression/spreadsheet drivers, compute, errors), and it lands back in "you only changed colours". <b>Compact-plus</b> keeps Gaffer's vertical flow and scale, puts state on every node in a disciplined badge rail, and gets B's best idea (parameters on the canvas) through <b>the same LOD machinery</b>: zoom in and nodes open up, or pin "show plug rows" on the few shader nodes you live in. Thumbnails stay opt-in (future: per-node "preview" pin backed by a cheap low-res render) so we never fight lazy evaluation.</div></div>'''
    return page(body)

if __name__ == "__main__":
    shoot([("11-graph-alternative-directions", board(), 2560, 1100, True)])
