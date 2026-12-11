from kit import *

def anatomy():
    # big node at 3x
    n, P = node(0, 0, "assignSkin", "look", "brush", typ="ShaderAssignment", w=210, left="shader", right="filter",
                badges=("expr", "compute"), state=("selected",))
    S = 2.6
    ox, oy = 390, 220
    inner = f'<g transform="translate({ox},{oy}) scale({S})">{n}</g>'
    X = lambda v: ox + v*S; Y = lambda v: oy + v*S
    ann = dim(X(0), Y(-22), X(210), Y(-22), "w = max(150, label + badges) · 8px steps")
    ann += dim(X(232), Y(0), X(232), Y(40), "", vertical=True) + f'<text x="{X(232)+8}" y="{Y(20)+4}" font-size="11" fill="#e9a23b" font-family="{MONO}">h 40</text>'
    def co(px, py, side, ly, text):
        lx = 350 if side == "L" else 1060
        return (f'<path d="M{px},{py} L{lx + (12 if side=="L" else -12)},{ly} L{lx},{ly}" stroke="{C["info"]}" fill="none" stroke-dasharray="3 2"/><circle cx="{px}" cy="{py}" r="3" fill="{C["info"]}"/>'
                f'<text x="{lx + (-6 if side=="L" else 6)}" y="{ly+4}" text-anchor="{"end" if side=="L" else "start"}" font-size="12.5" fill="{C["info"]}" font-family="{MONO}">{text}</text>')
    ann += co(X(40), Y(4), "L", 120, "category wash · 22% → 0 over 45%")
    ann += co(X(0), Y(20), "L", 200, "side in · shader port 6×16")
    ann += co(X(17), Y(30), "L", 290, "type chip 22×22 r6 + mono icon")
    ann += co(X(-4), Y(44), "L", 380, "selection ring 2px · offset 4 · 7% fill")
    ann += co(X(105), Y(44), "L", 450, "out · scene port 16×6 capsule")
    ann += co(X(105), Y(-3), "R", 110, "in · scene port 16×6 capsule")
    ann += co(X(90), Y(16), "R", 160, "name 12.5 / 600 · user name")
    ann += co(X(196), Y(20), "R", 230, "badge rail · 16px · right-aligned")
    ann += co(X(210), Y(20), "R", 300, "side in · filter port")
    ann += co(X(90), Y(31), "R", 400, "type 10/400 · if name ≠ type")
    big = svg(1330, 520, inner + ann, bg=C["graph"], dots=True)

    # before vs after mini comparison
    def classic(x, y, w, label, fill):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="6" fill="{fill}" stroke="#1a1a1a"/>'
                f'<text x="{x+w/2}" y="{y+17}" text-anchor="middle" font-family="DejaVu Sans" font-weight="700" font-size="11" fill="#e6e6e6">{label}</text>'
                f'<circle cx="{x+w/2}" cy="{y}" r="4" fill="#3d5679" stroke="#222"/><circle cx="{x+w/2}" cy="{y+26}" r="4" fill="#3d5679" stroke="#222"/>')
    cmp_ = (classic(40, 60, 170, "ShaderAssignment", "#7e3c6c") + f'<text x="40" y="34" font-size="12" fill="{C["faded"]}" font-family="{MONO}">TODAY</text>'
            + classic(40, 140, 170, "ShaderAssignment", "#779cbd") + f'<text x="40" y="126" font-size="11" fill="{C["faded"]}">selected = whole node turns blue</text>')
    n2, _ = node(300, 60, "assignSkin", "look", "brush", typ="ShaderAssignment", w=200, left="shader", right="filter")
    n3, _ = node(300, 140, "assignSkin", "look", "brush", typ="ShaderAssignment", w=200, left="shader", right="filter", state=("selected",))
    cmp_ += n2 + n3 + f'<text x="300" y="34" font-size="12" fill="{C["faded"]}" font-family="{MONO}">V2</text><text x="300" y="206" font-size="11" fill="{C["faded"]}">selected keeps identity, gains a ring</text>'
    small = svg(560, 230, cmp_, bg=C["graph"])

    # anatomy variants: compact, two-line, array, shader, dot, box
    v = ""
    a, _ = node(30, 50, "Group", "scene", "group", w=170, array=("scene", 3, 4)); v += a
    v += f'<text x="30" y="118" font-size="11" fill="{C["faded"]}">array plug = comb; dashed slot = next free (PlugAdder)</text>'
    a, _ = node(420, 50, "PxrSurface", "look", "shader", typ=None, w=160, ins=(), outs=(), right="shader"); v += a
    v += f'<text x="420" y="118" font-size="11" fill="{C["faded"]}">shader: side ports only, flows L→R</text>'
    a, _ = node(700, 50, "keyLight", "source", "light", typ="PxrRectLight", w=170, ins=(), state=("focus",)); v += a
    v += f'<text x="700" y="118" font-size="11" fill="{C["faded"]}">source: no input port</text>'
    v += dotnode(1010, 70, "scene", "Dot · label optional")
    v += f'<text x="980" y="118" font-size="11" fill="{C["faded"]}">Dot: 14px ring, 28px hit area</text>'
    b, _ = boxnode(1210, 50, "LOOKDEV_skin", inner=9, w=200); v += b
    v += f'<text x="1210" y="118" font-size="11" fill="{C["faded"]}">Box: stacked cards + enter ›</text>'
    rows = [("in", "group", "scene"), ("filter", "/…/body", "filter"), ("shader", "PxrSurface", "shader"), ("filter mode", "Replace", "string")]
    a, _ = node(1520, 50, "assignSkin", "look", "brush", typ="ShaderAssignment", w=230, lod="near", rows=rows, ins=(), outs=("scene",)); v += a
    v += f'<text x="1520" y="210" font-size="11" fill="{C["faded"]}">expanded plug rows (≥200% zoom or pinned)</text>'
    variants = svg(2430, 330, f'<g transform="scale(1.3)">{v}</g>', bg=C["graph"], dots=True)

    body = f'''
    <div class="kicker">GAFFER v2 · GRAPH EDITOR · BOARD 1</div><h1>Node anatomy</h1>
    <div class="lede">Gaffer today paints the whole node in its category colour and paints the whole node blue when it's selected, so colour has to show type and state at once and ends up doing neither well.
    v2 gives each job its own channel: <b style="color:#e4e6e9">the type goes in a small icon chip</b>, <b style="color:#e4e6e9">the state goes in a badge rail and a ring</b>, and <b style="color:#e4e6e9">the data type goes in the ports</b>. The node body stays neutral graphite, so 300 nodes can sit on screen without the canvas turning into a mess of colour.</div>
    <div class="row" style="margin-top:30px">
      <div class="card g" style="padding:0;overflow:hidden">{big}</div>
      <div class="col" style="width:1030px">
        <div class="card g">{small}<div class="note" style="margin-top:8px">Selection stops replacing colour. The type chip keeps working while the node is selected. The ring is drawn on <b>GraphLayer::Highlighting</b>, which already exists.</div></div>
        <div class="card"><h2>Rules</h2><div class="note">
          <b>Size:</b> 34px for one line, 40px for two. Width = max(150, label + badges), snapped to 8px so stacks of nodes line up. Corner radius 8.<br>
          <b>Label:</b> the user's name comes first. The type name appears underneath only when it differs, so <i>assignSkin / ShaderAssignment</i> but plain <i>Group</i>. Read from <span class="tag t-py">Metadata "nodeGadget:typeLabel"</span>, defaulting to <code>node.typeName()</code>.<br>
          <b>Icon:</b> 14px mono glyph on the chip. Gaffer already reads <span class="tag t-meta">"icon"</span> metadata in StandardNodeGadget; v2 draws it inside the chip.<br>
          <b>Category colour:</b> chip plus a 22% wash from the left edge, never the full body. 9 categories (source, scene, lookdev, filter, globals, task, utility, expression, box) instead of 14 ad-hoc colours.<br>
          <b>Ports:</b> 16×6 capsules on the top and bottom edges for scene flow, 6×16 on the sides for shader and filter. They grow to 20×8 under the cursor and show the plug name.<br>
          <b>Badges:</b> right-aligned rail, at most 3. Anything beyond collapses to "+2".</div>
          <div class="steal"><b>Steal from:</b> Houdini (icon + name + flag rail), Katana (compact, type-coloured strip), Unreal (category header tint), Figma (selection ring outside the object, never a recolour).</div></div>
      </div>
    </div>
    <div class="card g" style="margin-top:28px;padding:8px 0 0;overflow:hidden"><h2 style="padding:10px 22px 0">Variants</h2>{variants}</div>'''
    return page(body)

if __name__ == "__main__":
    shoot([("03-graph-node-anatomy", anatomy(), 2560, 1200, True)])
