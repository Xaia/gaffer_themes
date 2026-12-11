from kit import *
import kit

def swatch_row():
    items = [("source", "file"), ("scene", "group"), ("look", "shader"), ("filter", "funnel"), ("globals", "sliders"), ("task", "render"), ("utility", "grid"), ("expression", "fx"), ("box", "box")]
    keymap = {"utility": "util", "expression": "expr"}
    s = ""
    for i, (nm, ic) in enumerate(items):
        k = keymap.get(nm, nm); x = 20 + i * 142
        s += f'<g transform="translate({x},12)"><rect width="128" height="44" rx="8" fill="{C["body"]}" stroke="{C["edge"]}"/>'
        s += icon(ic, 12, 14, 16, CAT[k]) + f'<text x="38" y="19" font-size="11.5" font-weight="600" fill="{C["fg"]}">{nm}</text><text x="38" y="33" font-size="9.5" fill="{C["faded"]}" font-family="{MONO}">{CAT[k]}</text></g>'
    return svg(1330, 70, s, bg=C["graph"])

def anatomy():
    kit.TINT = False
    n, P = node(0, 0, "assignSkin", "look", "brush", typ="ShaderAssignment", w=210, left="shader", right="filter",
                badges=("expr", "compute"), state=("selected",))
    S = 2.6; ox, oy = 390, 220
    inner = f'<g transform="translate({ox},{oy}) scale({S})">{n}</g>'
    X = lambda v: ox + v*S; Y = lambda v: oy + v*S
    ann = dim(X(0), Y(-22), X(210), Y(-22), "w = max(150, label + badges) · 8px steps")
    ann += dim(X(232), Y(0), X(232), Y(40), "", vertical=True) + f'<text x="{X(232)+8}" y="{Y(20)+4}" font-size="11" fill="#c9ced6" font-family="{MONO}">h 40</text>'
    L = "#9aa0a8"
    def co(px, py, side, ly, text, col=L):
        lx = 350 if side == "L" else 1060
        return (f'<path d="M{px},{py} L{lx + (12 if side=="L" else -12)},{ly} L{lx},{ly}" stroke="{col}" fill="none" stroke-dasharray="3 2"/><circle cx="{px}" cy="{py}" r="3" fill="{col}"/>'
                f'<text x="{lx + (-6 if side=="L" else 6)}" y="{ly+4}" text-anchor="{"end" if side=="L" else "start"}" font-size="12.5" fill="{col}" font-family="{MONO}">{text}</text>')
    ann += co(X(40), Y(4), "L", 120, "neutral body · no colour wash")
    ann += co(X(0), Y(20), "L", 200, "side in · shader = ring port")
    ann += co(X(17), Y(20), "L", 290, "glyph 14px · neutral #b3b8c0")
    ann += co(X(-4), Y(44), "L", 380, "selection ring 2px · accent · offset 4")
    ann += co(X(105), Y(44), "L", 450, "out · scene = capsule 16×6")
    ann += co(X(105), Y(-3), "R", 110, "in · scene = capsule · 2.2px")
    ann += co(X(90), Y(16), "R", 160, "name 12.5 / 600 · user name")
    ann += co(X(196), Y(20), "R", 230, "badge rail · mono · compute=accent")
    ann += co(X(210), Y(20), "R", 300, "side in · filter = diamond, 1.3px")
    ann += co(X(90), Y(31), "R", 400, "type 10/400 · if name ≠ type")
    big = svg(1330, 520, inner + ann, bg=C["graph"], dots=True)

    # glyph options: A neutral (default) / B muted tint / C 2px tick
    def opt(label, tint, x):
        kit.TINT = tint
        a, _ = node(x, 54, "skinSurface", "look", "shader", typ="PxrSurface", w=190, ins=(), outs=(), right="shader")
        b, _ = node(x, 112, "assignSkin", "look", "brush", typ="ShaderAssignment", w=190, state=("selected",))
        c, _ = node(x, 170, "bodyFilter", "filter", "funnel", typ="PathFilter", w=190, ins=(), outs=("filter",))
        kit.TINT = False
        return a + b + c + f'<text x="{x}" y="34" font-size="12" fill="{C["fg"]}" font-weight="700">{label}</text>'
    opts = opt("A · Neutral glyph (default)", False, 24) + opt("B · Muted tint, 30–40% sat", True, 258) + opt("C · 2px tick", "tick", 492)
    small = svg(740, 250, opts, bg=C["graph"])

    v = ""
    a, _ = node(30, 50, "Group", "scene", "group", w=170, array=("scene", 3, 4)); v += a
    v += f'<text x="30" y="118" font-size="11" fill="{C["faded"]}">array plug = comb; dashed slot = next free (PlugAdder)</text>'
    a, _ = node(420, 50, "PxrSurface", "look", "shader", typ=None, w=160, ins=(), outs=(), right="shader"); v += a
    v += f'<text x="420" y="118" font-size="11" fill="{C["faded"]}">shader: side ring ports, flows L→R</text>'
    a, _ = node(700, 50, "keyLight", "source", "light", typ="PxrRectLight", w=170, ins=(), state=("focus",)); v += a
    v += f'<text x="700" y="118" font-size="11" fill="{C["faded"]}">source: no input port</text>'
    v += dotnode(1010, 70, "scene", "Dot · label optional")
    v += f'<text x="980" y="118" font-size="11" fill="{C["faded"]}">Dot: 14px ring, 28px hit area</text>'
    b, _ = boxnode(1210, 50, "LOOKDEV_skin", inner=9, w=200); v += b
    v += f'<text x="1210" y="118" font-size="11" fill="{C["faded"]}">Box: stacked cards + enter ›</text>'
    rows = [("in", "group", "scene"), ("filter", "/…/body", "filter"), ("shader", "PxrSurface", "shader"), ("filter mode", "Replace", "string")]
    a, _ = node(1520, 50, "assignSkin", "look", "brush", typ="ShaderAssignment", w=230, lod="near", rows=rows, ins=(), outs=("scene",)); v += a
    v += f'<text x="1520" y="210" font-size="11" fill="{C["faded"]}">expanded plug rows (≥150% zoom or pinned)</text>'
    variants = svg(2430, 330, f'<g transform="scale(1.3)">{v}</g>', bg=C["graph"], dots=True)

    body = f'''
    <div class="kicker">GAFFER v3 · CALM · GRAPH EDITOR · BOARD 1</div><h1>Node anatomy</h1>
    <div class="lede">v2 gave every job its own channel but then used hue on most of them: wash, chip, six wire colours, coloured badges. v3 keeps the structure and takes the hue away.
    <b style="color:#e4e6e9">Type is the glyph shape.</b> <b style="color:#e4e6e9">State is the badge glyph, the ring and the hatch.</b> <b style="color:#e4e6e9">Data type is wire weight and port shape.</b> Colour is left for three meanings only: <b style="color:#e4e6e9">azure = selected, viewed or edited; red = error; amber = warning.</b></div>
    <div class="row" style="margin-top:30px">
      <div class="card g" style="padding:0;overflow:hidden">{big}</div>
      <div class="col" style="width:1030px">
        <div class="card g"><h2>Category glyph options</h2>{small}<div class="note" style="margin-top:8px"><b>A is the default:</b> the shape (brush, funnel, group…) already says what a node is, as in Houdini and Solaris. B is a user preference (<code>graphEditor:categoryTint</code>) for people who scan by colour. It tints only the 14px glyph. C adds a 2px tick on the left edge and is the loudest thing we'd allow.</div></div>
        <div class="card"><h2>Rules</h2><div class="note">
          <b>Size:</b> 34px for one line, 40px for two. Width = max(150, label + badges), snapped to 8px. Corner radius 8.<br>
          <b>Body:</b> one neutral fill (#2a2b2e), one hairline border. No wash, no chip fill, no header tint.<br>
          <b>Label:</b> the user's name first, the type underneath only when it differs.<br>
          <b>Ports:</b> shape encodes the plug type: capsule = scene, diamond = filter, ring = shader, dot = values, hollow capsule = task.<br>
          <b>Badges:</b> 16px discs in one neutral grey with a light glyph. Red only for error. The computing spinner uses the accent. At most 3, then "+N".<br>
          <b>Flags:</b> FOCUS is filled azure; EDIT is an azure outline. They are the only coloured flags.</div>
          <div class="steal"><b>Steal from:</b> Houdini Solaris and Katana (glyph + name on a neutral body), Linear (colour only for state), Figma (selection ring outside the object).</div></div>
      </div>
    </div>
    <div class="card g" style="margin-top:28px;padding:8px 0 0;overflow:hidden"><h2 style="padding:10px 22px 0">Variants</h2>{variants}</div>
    <div class="card g" style="margin-top:28px;padding:8px 0 0;overflow:hidden"><h2 style="padding:10px 22px 0">The optional 9 muted category hues (preference B only: 30–40% saturation, ~62% lightness)</h2>{swatch_row()}</div>'''
    return page(body)

if __name__ == "__main__":
    shoot([("03-graph-node-anatomy", anatomy(), 2560, 1200, True)])
