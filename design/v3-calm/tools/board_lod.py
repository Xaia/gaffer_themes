from kit import *
import graph_scene, random

PW, PH = 790, 560

def far_panel():
    random.seed(4)
    o = []
    groups = [("ASSETS", 30, 30, 360, 120, CAT["source"]), ("LOOKDEV · skin", 60, 190, 300, 160, CAT["look"]),
              ("LOOKDEV · eyes", 420, 40, 300, 150, CAT["look"]), ("LIGHT RIG", 430, 230, 320, 120, CAT["source"]),
              ("RENDER", 200, 400, 420, 130, CAT["task"])]
    blocks = []
    for (t, x, y, w, h, c) in groups:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c}" fill-opacity=".10" stroke="{c}" stroke-opacity=".45"/>')
    cats = ["source", "scene", "look", "filter", "globals", "task", "util"]
    # main spine + branches
    spine = [(205, 60 + i*34) for i in range(0, 11)]
    for (t, gx, gy, gw, gh, c) in groups:
        n = int(gw*gh/5200)
        for i in range(n):
            bx = gx + 14 + (i % 4) * (gw-28)/4
            by = gy + 40 + (i // 4) * 26
            if by + 10 > gy + gh - 6: continue
            blocks.append((bx, by, random.choice(cats)))
    for i in range(len(blocks)-1):
        a, b = blocks[i], blocks[i+1]
        if abs(a[1]-b[1]) < 60 and random.random() < .7:
            o.append(f'<path d="M{a[0]+24},{a[1]+10} C{a[0]+24},{a[1]+24} {b[0]+24},{b[1]-14} {b[0]+24},{b[1]}" stroke="{PLUG["scene"][0]}" stroke-opacity=".55" stroke-width="1.2" fill="none"/>')
    o.append(f'<path d="M230,140 C230,300 470,250 470,420" stroke="{PLUG["scene"][0]}" stroke-width="1.6" fill="none"/>')
    o.append(f'<path d="M560,180 C560,300 520,330 520,420" stroke="{PLUG["scene"][0]}" stroke-width="1.6" fill="none"/>')
    for (bx, by, cat) in blocks:
        o.append(f'<rect x="{bx}" y="{by}" width="48" height="10" rx="3" fill="{mix(C["body"], CAT[cat], .6)}"/>')
    # special: selected, error, focus blocks keep a screen-constant label
    sp = [(110, 262, "assignSkin", "selected"), (300, 470, "Outputs", "error"), (420, 470, "ipr", "focus")]
    for (x, y, nm, st) in sp:
        col = {"selected": C["accent"], "error": C["error"], "focus": C["accent"]}[st]
        o.append(f'<rect x="{x}" y="{y}" width="48" height="10" rx="3" fill="{mix(C["body"], CAT["look"], .6)}"/>')
        o.append(f'<rect x="{x-3}" y="{y-3}" width="54" height="16" rx="5" fill="none" stroke="{col}" stroke-width="1.6"/>')
        o.append(f'<g transform="translate({x+56},{y-2})"><rect width="{text_w(nm, 11)+14}" height="17" rx="4" fill="{C["s3"]}" stroke="{col}" stroke-opacity=".7"/><text x="7" y="12.5" font-size="11" font-weight="600" fill="{C["fg"]}">{nm}</text></g>')
    for (t, x, y, w, h, c) in groups:
        o.append(f'<text x="{x+12}" y="{y+24}" font-size="16" font-weight="700" fill="{mix(c, "#ffffff", .45)}" letter-spacing=".5">{t}</text>')
    return svg(PW, PH, "".join(o), bg=C["graph"], dots=True)

def mid_panel():
    s, _ = graph_scene.scene(lod="mid", highlight=True, overlays=False, w=1782, h=676, dx=0)
    return svg(PW, PH, f'<g transform="translate(-345,-130)">{s}</g>', bg=C["graph"], dots=True)

def near_panel():
    o = []
    rows_s = [("baseColor", "0.62 0.44 0.38", "color"), ("diffuseGain", "1.000", "float"), ("roughness", "0.350", "float"),
              ("subsurfaceGain", "0.820", "float"), ("subsurfaceDmfp", "8.20 3.10 1.40", "color"), ("presence", "1.000", "float")]
    rows_a = [("shader", "← skinSurface", "shader"), ("filter", "← bodyFilter", "filter"), ("shaderType", "surface", "string"), ("inherit", "on", "bool")]
    a, PA = node(20, 30, "skinSurface", "look", "shader", typ="PxrSurface", w=230, lod="near", rows=rows_s, ins=(), outs=(), right="shader")
    b, PB = node(36, 10, "assignSkin", "look", "brush", typ="ShaderAssignment", w=230, lod="near", rows=rows_a, state=("selected",), badges=("cached",))
    t1 = f'<g transform="translate(10,40) scale(1.5)">'
    g = (f'<g transform="translate(0,40) scale(1.45)">{a}</g>'
         f'<g transform="translate(360,100) scale(1.45)">'
         f'{b}</g>')
    # wire from skinSurface right to assign shader row (approx in screen space)
    sx = 20*1.45 + 230*1.45; sy = 40 + (30+20)*1.45
    tx = 360 + 36*1.45; ty = 100 + PB["row:shader"][1]*1.45
    w = f'<path d="M{sx},{sy} C{sx+60},{sy} {tx-60},{ty} {tx},{ty}" stroke="{PLUG["shader"][0]}" stroke-width="2.4" fill="none"/>'
    fx, fy = 300, 440
    w += f'<path d="M{fx+60},{fy} C{fx+60},{fy-80} {tx-60},{ty+32} {tx},{ty+32}" stroke="{PLUG["filter"][0]}" stroke-width="2.2" fill="none"/>'
    w += f'<g transform="translate({fx},{fy})"><rect width="120" height="30" rx="7" fill="{C["body"]}" stroke="{C["edge"]}"/><rect x="5" y="5" width="20" height="20" rx="5" fill="{CAT["filter"]}"/><text x="32" y="20" font-size="13" font-weight="600" fill="{C["fg"]}">bodyFilter</text></g>'
    note = f'<text x="20" y="{PH-20}" font-size="12" fill="{C["faded"]}">Values are live and editable: drag-scrub numbers, click a swatch. Same widgets as the Node Editor (PlugValueWidget).</text>'
    return svg(PW, PH, w + g + note, bg=C["graph"], dots=True)

def board():
    cols = [("35% · far", "Overview", far_panel(),
             "Nodes become 48×10 category blocks with no text. <b>Backdrop titles stay at 16px on screen</b> (Figma frames), so the graph reads like a map. Only selected, error and focus nodes keep a name chip. Ports, badges and wire chevrons are hidden.",
             "raster scale &lt; 0.5"),
            ("100% · mid", "Working", mid_panel(),
             "The default. Icon chip, name and type label, typed port capsules, up to 3 badges, flags, the inline error strip and midpoint chevrons. Plug labels only on hover.",
             "0.5 – 1.5"),
            ("200% · near", "Detail", near_panel(),
             "Nodes unfold into plug rows with <b>live values</b> (Substance/Blender), but only for nodes pinned as rich or when zoomed past 1.5×. Side ports attach to their row, so you can wire a shader parameter directly on the canvas.",
             "&gt; 1.5 · or pinned")]
    cards = "".join(f'''<div class="card g" style="flex:1;padding:0;overflow:hidden"><div style="padding:16px 18px 10px;display:flex;align-items:baseline;gap:12px">
        <b style="font-size:22px">{z}</b><span class="note">{n}</span><span style="margin-left:auto" class="tag t-cpp">{r}</span></div>{p}
        <div class="note" style="padding:12px 18px 18px">{d}</div></div>''' for z, n, p, d, r in cols)
    body = f'''<div class="kicker">GAFFER v2 · GRAPH EDITOR · BOARD 4</div><h1>Level of detail at three zooms</h1>
    <div class="lede">Gaffer draws every node the same way at every zoom: at 30% you get unreadable 4px text, and at 300% you get one giant name with nothing extra.
    v2 picks what to draw from <code>ViewportGadget</code> raster scale, using three discrete levels with 120ms crossfades and hysteresis (±0.05) so nodes don't flicker at the thresholds.</div>
    <div class="row" style="margin-top:28px;gap:24px">{cards}</div>
    <div class="row" style="margin-top:24px"><div class="card" style="flex:1"><h2>How</h2><div class="note">
      <span class="tag t-cpp">C++</span> <code>GraphGadget::renderLayer</code> computes <code>lod = f( viewportGadget()-&gt;getCameraTransform scale )</code> once per frame and passes it through <code>Style::State</code> (new enum <code>LOD::Far/Mid/Near</code>). <code>StandardNodeGadget::renderLayer</code>, <code>StandardNodule</code> and <code>StandardConnectionGadget</code> branch on it. Far blocks skip text entirely, which <b>also speeds up</b> drawing big graphs (most cost today is in text layout).<br>
      <span class="tag t-cpp">C++</span> <code>BackdropNodeGadget</code>: at Far, draw the title with <code>Style::renderText</code> in raster space (like AnnotationsGadget does) so it stays a constant size on screen.<br>
      <span class="tag t-py">Python</span> + <span class="tag t-meta">metadata</span> <code>nodeGadget:lod:pinNear</code> (bool, per node, toggled from the context menu "Show plug rows"). Near rows reuse <code>noduleLayout</code> sections, so array and compound plugs lay out as they do today.</div>
      <div class="steal"><b>Steal from:</b> Figma (frame titles at constant size, content simplified when zoomed out), Substance Designer (rich node bodies with thumbnails and parameters), Blender (inline sockets with values), Google Maps (discrete levels with crossfades).</div></div></div>'''
    return page(body)

if __name__ == "__main__":
    shoot([("06-graph-lod", board(), 2560, 1100, True)])
