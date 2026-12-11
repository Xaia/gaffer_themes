from kit import *
import graph_scene

def stub(x, y, t, out=True):
    c = PLUG[t][0]
    return f'<rect x="{x-8}" y="{y-3}" width="16" height="6" rx="3" fill="{c}" stroke="{C["graph"]}" stroke-width="1.5"/>'

def wires():
    # A: type legend
    types = [("scene", "ScenePlug · data", "solid 2.0"), ("filter", "FilterPlug · data", "solid 1.6"), ("shader", "Shader out / closure", "solid 1.6, horizontal"),
             ("color", "Color3f/4f plug", "solid 1.4"), ("float", "Float / numeric", "solid 1.4"), ("string", "String / path", "solid 1.4"),
             ("task", "TaskPlug · dependency", "dashed 7/5, 1.8"), ("aux", "Expression / Spreadsheet (auxiliary)", "dotted 2/4, 1.2")]
    a = ""
    for i, (t, lab, sty) in enumerate(types):
        y = 30 + i*44
        a += wire((40, y), (360, y), t, (1, 0), (1, 0)) + stub(40, y, t) + stub(360, y, t)
        a += f'<text x="390" y="{y+4}" font-size="13" font-weight="600" fill="{C["fg"]}">{lab}</text><text x="650" y="{y+4}" font-size="11.5" fill="{C["faded"]}" font-family="{MONO}">{PLUG[t][0]} · {sty}</text>'
    legend = svg(900, 380, a, bg=C["graph"])
    # B: routing comparison
    def mini(orth=False, dots=False):
        s = ""
        n1, P1 = node(30, 30, "world", "scene", "group", typ="Group", w=150)
        n2, P2 = node(330, 210, "assignSkin", "look", "brush", typ="ShaderAssignment", w=190, left="shader")
        n3, P3 = node(40, 220, "skinSurface", "look", "shader", typ="PxrSurface", w=150, ins=(), outs=(), right="shader")
        a, b = P1["out0"], P2["in0"]
        if orth:
            my = (a[1]+b[1])/2
            s += f'<path d="M{a[0]},{a[1]} V{my-10} Q{a[0]},{my} {a[0]+10},{my} H{b[0]-10} Q{b[0]},{my} {b[0]},{my+10} V{b[1]}" stroke="{PLUG["scene"][0]}" stroke-width="2" fill="none"/>'
            s += f'<path d="M-4,-4 L1.5,0 L-4,4" transform="translate({(a[0]+b[0])/2},{my}) rotate(0)" stroke="{PLUG["scene"][0]}" stroke-width="1.8" fill="none"/>'
        elif dots:
            dp = (a[0]+70, a[1]+70)
            s += wire(a, dp, "scene", arrow=False) + wire(dp, b, "scene") + dotnode(*dp, "scene", "toLookdev")
        else:
            s += wire(a, b, "scene")
        s += wire(P3["R"], P2["L"], "shader", (1, 0), (1, 0))
        return svg(600, 300, s + n1 + n2 + n3, bg=C["graph"], dots=True)
    routing = (f'<div class="row" style="gap:18px">'
               f'<div style="flex:1"><div class="note"><b>Curved (default).</b> Tangents follow the port side and are capped at 90px, so long wires stay calm.</div>{mini()}</div>'
               f'<div style="flex:1"><div class="note"><b>Orthogonal (per-graph option).</b> 10px rounded elbows. Good for dense task graphs and wrangling dispatch trees.</div>{mini(orth=True)}</div>'
               f'<div style="flex:1"><div class="note"><b>Dots.</b> A 14px ring with a 28px hit area and an optional label. Alt-click on a wire still drops one (existing <code>m_dotPreview</code>).</div>{mini(dots=True)}</div></div>')
    # C: path highlight
    def ph(mode):
        s, _ = graph_scene.scene(highlight=(mode == "up"), overlays=False, w=1782, h=676, dx=0)
        return svg(1200, 448, f'<g transform="translate(0,0) scale(0.66)">{s}</g>', bg=C["graph"])
    path = (f'<div class="row" style="gap:18px"><div style="flex:1"><div class="note"><b>Off:</b> every wire at full strength (today).</div>{ph("off")}</div>'
            f'<div style="flex:1"><div class="note"><b>Upstream (recommended default):</b> select assignSkin and everything feeding it gets a halo and +0.8px. Unrelated auxiliary wires drop to 38%.</div>{ph("up")}</div></div>')
    # D: interactions
    d = ""
    n1, P1 = node(40, 40, "assignSkin", "look", "brush", typ="ShaderAssignment", w=190)
    n2, P2 = node(40, 230, "LOOKDEV_eyes", "box", "box", typ="Box · 9 nodes", w=190)
    d += wire(P1["out0"], P2["in0"], "scene", state="hover") + n1 + n2
    d += f'<g transform="translate(150,135)"><rect width="300" height="40" rx="6" fill="{C["fg"]}"/><text x="10" y="16" font-size="11.5" font-weight="600" fill="#15171a">assignSkin.out → LOOKDEV_eyes.in</text><text x="10" y="31" font-size="10.5" fill="#444">ScenePlug · click select · Alt-click Dot · drag to rewire</text></g>'
    # insert on wire
    n3, P3 = node(560, 40, "renderSettings", "globals", "sliders", typ="StandardOptions", w=190)
    n4, P4 = node(560, 260, "Outputs", "globals", "monitor", w=190)
    d += f'<path d="M{P3["out0"][0]},{P3["out0"][1]} V{P4["in0"][1]}" stroke="{C["accent"]}" stroke-width="3" stroke-dasharray="1 0"/>' + n3 + n4
    n5, _ = node(680, 140, "AttributeTweaks", "look", "attr", w=190, state=("hover",))
    d += f'<g opacity=".92">{n5}</g><text x="680" y="200" font-size="11" fill="{C["accent"]}">drop to insert · wire highlights</text>'
    # minimised connection stub
    n6, P6 = node(1000, 140, "Render", "task", "render", w=170, outs=("task",))
    d += f'<path d="M{P6["in0"][0]},{P6["in0"][1]} v-26" stroke="{PLUG["scene"][0]}" stroke-width="2"/><g transform="translate({P6["in0"][0]-40},{P6["in0"][1]-48})"><rect width="80" height="20" rx="10" fill="{C["s4"]}" stroke="{PLUG["scene"][0]}"/><text x="40" y="14" text-anchor="middle" font-size="10.5" fill="{C["fg"]}">◂ Outputs</text></g>' + n6
    d += f'<text x="1000" y="215" font-size="11" fill="{C["faded"]}">minimised input · click stub to jump</text>'
    inter = svg(1260, 330, d, bg=C["graph"], dots=True)
    # E: backdrops and boxes
    e = backdrop(30, 30, 520, 150, "LOOKDEV", "creature skin · PxrSurface", col=CAT["look"])
    na, _ = node(60, 90, "skinSurface", "look", "shader", typ="PxrSurface", w=160, ins=(), outs=(), right="shader")
    nb, _ = node(300, 90, "assignSkin", "look", "brush", typ="ShaderAssignment", w=200, left="shader")
    e += na + nb
    e += backdrop(30, 230, 520, 0, "LOOKDEV", col=CAT["look"], collapsed=True, count=6)
    e += f'<text x="30" y="292" font-size="11" fill="{C["faded"]}">collapsed: wires re-route to the pill edge, ports aggregate</text>'
    bx, _ = boxnode(640, 80, "LOOKDEV_eyes", inner=9, w=200, peek=True)
    e += bx + f'<text x="640" y="160" font-size="11" fill="{C["faded"]}">hover 400ms → Peek · › or double-click → enter</text>'
    org = svg(1260, 320, e, bg=C["graph"], dots=True)
    body = f'''<div class="kicker">GAFFER v2 · GRAPH EDITOR · BOARD 3</div><h1>Wire system and organisation</h1>
    <div class="lede">Today every wire is the same 1.5px grey except task wires, so you can't tell scene flow from filter flow from shader flow without hovering.
    v2 makes the plug type visible on every wire: colour for the type, <b style="color:#e4e6e9">a solid line for data, a dashed line for dependencies, a dotted line for drivers</b>. A chevron at the midpoint gives the flow direction, and selecting a node lights up the path that feeds it.</div>
    <div class="row" style="margin-top:28px"><div class="card g" style="width:940px"><h2>Per-type styling</h2>{legend}</div>
      <div class="card" style="flex:1"><h2>Rules</h2><div class="note">
        <b>Width scales with importance:</b> scene 2.0, filter and shader 1.6, values 1.4, aux 1.2. Today the width is clamped at 1.5px in <code>StandardStyle::renderConnection</code>.<br>
        <b>Direction:</b> a chevron at the curve midpoint, shown only for wires longer than 60px on screen and only at zoom ≥ 60%.<br>
        <b>Selected wire:</b> accent colour, 2.8px plus a 25% halo. <b>Hovered:</b> +30% lighter, +0.8px, and a tooltip naming both ends.<br>
        <b>Colours come from metadata:</b> <span class="tag t-meta">connectionGadget:color</span> per plug type, registered for Scene/Filter/Shader/Task/values in a startup file. That alone ships the colours with zero C++. Width and dash need C++: <span class="tag t-meta">connectionGadget:style</span> = solid | dashed | dotted, read in StandardConnectionGadget.<br>
        <b>Path highlight:</b> a GraphGadget pass that walks <code>upstreamNodes</code> from the selection (≤ 2k nodes per frame budget) and sets a <code>Highlighted::Upstream</code> state on each ConnectionGadget. Toggle it from the graph toolbar: Off / ↑ / ↓ / ↕.</div>
        <div class="steal"><b>Steal from:</b> Unreal Blueprints (typed wire colour and thickness), Houdini (dashed dependency wires), Nuke (Dots, arrowheads), Blender (dragging a node onto a wire inserts it), Katana (highlighting the selected path).</div></div></div>
    <div class="card g" style="margin-top:28px"><h2>Routing</h2>{routing}</div>
    <div class="card g" style="margin-top:28px"><h2>Highlighting the upstream path of the selected node</h2>{path}</div>
    <div class="row" style="margin-top:28px"><div class="card g" style="flex:1"><h2>Wire interaction</h2>{inter}</div></div>
    <div class="row" style="margin-top:28px"><div class="card g" style="flex:1"><h2>Backdrops and Boxes</h2>{org}
      <div class="note" style="margin-top:10px"><b>Backdrops</b> get a real header bar with a colour strip, title and description, a collapse ▾ (new: collapsed backdrops become a 34px pill with a node count) and a resize grip. Titles stay at a constant screen size when zoomed out (see the LOD board).
      <b>Boxes</b> keep the stacked-card silhouette so you know there's more inside. Hover shows a live Peek thumbnail of the subgraph; › or double-click dives in, and the breadcrumb bar takes you back. <b>No inline expand:</b> expanding in place (Houdini-style) breaks the vertical layout, so Peek and dive is the better trade.</div></div></div>'''
    return page(body)

if __name__ == "__main__":
    shoot([("05-graph-wires-organisation", wires(), 2560, 1200, True)])
