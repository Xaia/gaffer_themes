from kit import *

def panel(w, h, inner): return svg(w, h, inner, bg=C["graph"], dots=True)

def tab_menu(x, y, query, items, w=430, filt=None, recent=True):
    o = [f'<g transform="translate({x},{y})">']
    hh = 46 + (24 if filt else 0) + 30 * len(items) + (22 if recent else 0) + 36
    o.append(f'<rect y="4" width="{w}" height="{hh}" rx="10" fill="#000" opacity=".4"/><rect width="{w}" height="{hh}" rx="10" fill="{C["s3"]}" stroke="{C["s6"]}"/>')
    o.append(f'<rect x="8" y="8" width="{w-16}" height="30" rx="7" fill="{C["s1"]}" stroke="{C["accent"]}"/>' + icon("search", 16, 15, 15, C["faded"]))
    o.append(f'<text x="40" y="28" font-size="13.5" fill="{C["fg"]}">{query}<tspan fill="{C["accent"]}">|</tspan></text><text x="{w-18}" y="28" text-anchor="end" font-size="10.5" fill="{C["dis"]}" font-family="{MONO}">Tab</text>')
    yy = 46
    if filt:
        o.append(f'<g transform="translate(10,{yy})"><rect width="{text_w(filt, 11)+26}" height="19" rx="9.5" fill="{mix(C["s3"], PLUG["scene"][0], .25)}" stroke="{PLUG["scene"][0]}"/><text x="10" y="13.5" font-size="11" fill="{C["fg"]}">{filt}  ✕</text></g>'); yy += 24
    if recent:
        o.append(f'<text x="14" y="{yy+14}" font-size="10" font-weight="700" letter-spacing="1" fill="{C["dis"]}">BEST MATCHES</text>'); yy += 22
    for i, (nm, cat, ic, path, key) in enumerate(items):
        if i == 0: o.append(f'<rect x="6" y="{yy}" width="{w-12}" height="28" rx="6" fill="{mix(C["s3"], C["accent"], .22)}"/>')
        o.append(f'<rect x="14" y="{yy+4}" width="20" height="20" rx="5" fill="{CAT[cat]}"/>' + icon(ic, 17, yy+7, 14))
        o.append(f'<text x="44" y="{yy+18.5}" font-size="12.5" font-weight="600" fill="{C["fg"]}">{nm}</text><text x="{44+text_w(nm)+10}" y="{yy+18.5}" font-size="11" fill="{C["faded"]}">{path}</text>')
        if key: o.append(f'<text x="{w-16}" y="{yy+18.5}" text-anchor="end" font-size="10.5" fill="{C["dis"]}" font-family="{MONO}">{key}</text>')
        yy += 30
    o.append(f'<line x1="0" y1="{yy+6}" x2="{w}" y2="{yy+6}" stroke="{C["border"]}"/><text x="14" y="{yy+25}" font-size="10.5" fill="{C["dis"]}">↑↓ move · ⏎ add · ⇧⏎ add + connect · ⌥⏎ insert on wire · ⌘F find existing</text>')
    o.append("</g>")
    return "".join(o)

def p_tab():
    n, P = node(60, 60, "assignSkin", "look", "brush", typ="ShaderAssignment", w=200, state=("selected",))
    items = [("AttributeTweaks", "look", "attr", "Scene › Attributes", "⇧A"), ("Attributes", "look", "attr", "Scene › Attributes", ""),
             ("AttributeQuery", "util", "grid", "Scene › Query", ""), ("CustomAttributes", "look", "attr", "Scene › Attributes", ""),
             ("ShaderTweaks", "look", "brush", "Scene › Shader", ""), ("PxrAttribute", "look", "shader", "RenderMan › Pattern", "")]
    ghost = f'<rect x="80" y="152" width="200" height="40" rx="8" fill="none" stroke="{C["accent"]}" stroke-dasharray="5 4" opacity=".7"/><path d="M160,102 V152" stroke="{PLUG["scene"][0]}" stroke-dasharray="5 4" stroke-width="2"/>'
    return panel(790, 470, n + ghost + tab_menu(330, 40, "attr", items) +
                 f'<text x="80" y="214" font-size="11" fill="{C["faded"]}">ghost preview: auto-connected</text><text x="80" y="230" font-size="11" fill="{C["faded"]}">below the selection</text>')

def p_drag():
    o = []
    src, PS = node(60, 40, "assignSkin", "look", "brush", typ="ShaderAssignment", w=200, state=("selected",))
    a, PA = node(380, 210, "renderSettings", "globals", "sliders", typ="StandardOptions", w=200)
    b, PB = node(570, 110, "Group", "scene", "group", w=150, array=("scene", 1, 2))
    c, PC = node(80, 330, "bodyFilter", "filter", "funnel", typ="PathFilter", w=180, ins=(), outs=("filter",))
    d, PD = node(560, 330, "skinSurface", "look", "shader", typ="PxrSurface", w=180, ins=(), outs=(), right="shader")
    tgt = PA["in0"]
    o.append(f'<path d="M{PS["out0"][0]},{PS["out0"][1]} C{PS["out0"][0]},{PS["out0"][1]+90} {tgt[0]},{tgt[1]-90} {tgt[0]},{tgt[1]}" stroke="{PLUG["scene"][0]}" stroke-width="2.6" fill="none"/>')
    o += [src, a, b, f'<g opacity=".35">{c}{d}</g>']
    for (px, py) in [PA["in0"], PB["in1"]]:
        o.append(f'<rect x="{px-14}" y="{py-6}" width="28" height="12" rx="6" fill="{PLUG["scene"][0]}" opacity=".35"/><rect x="{px-10}" y="{py-4}" width="20" height="8" rx="4" fill="{PLUG["scene"][0]}" stroke="#fff" stroke-width="1.2"/>')
    o.append(f'<circle cx="{tgt[0]}" cy="{tgt[1]}" r="14" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.5"/>')
    o.append(f'<g transform="translate({tgt[0]+18},{tgt[1]-38})"><rect width="196" height="22" rx="5" fill="{C["fg"]}"/><text x="8" y="15" font-size="11" fill="#15171a">⟶ renderSettings.in  (ScenePlug)</text></g>')
    o.append(f'<text x="80" y="450" font-size="11" fill="{C["faded"]}">incompatible nodes fade to 35% · compatible ports pulse · snap radius 24px on screen</text>')
    return panel(790, 470, "".join(o))

def p_drop():
    o = []
    src, PS = node(60, 40, "assignSkin", "look", "brush", typ="ShaderAssignment", w=200, state=("selected",))
    e = (300, 190)
    o.append(f'<path d="M{PS["out0"][0]},{PS["out0"][1]} C{PS["out0"][0]},{PS["out0"][1]+80} {e[0]},{e[1]-80} {e[0]},{e[1]}" stroke="{PLUG["scene"][0]}" stroke-width="2.4" fill="none" stroke-dasharray="6 4"/><circle cx="{e[0]}" cy="{e[1]}" r="5" fill="{PLUG["scene"][0]}"/>')
    items = [("StandardOptions", "globals", "sliders", "Scene › Globals", ""), ("Outputs", "globals", "monitor", "Scene › Globals", ""),
             ("Prune", "scene", "prune", "Scene › Hierarchy", ""), ("InteractiveRender", "task", "ipr", "Render", "")]
    o.append(src + tab_menu(320, 180, "", items, w=420, filt="accepts ScenePlug", recent=True))
    o.append(f'<text x="60" y="450" font-size="11" fill="{C["faded"]}">release on empty canvas → Tab menu pre-filtered by plug type</text>')
    return panel(790, 470, "".join(o))

def p_box():
    o = []
    o.append(f'<g transform="translate(14,12)"><rect width="520" height="28" rx="7" fill="{C["s3"]}" stroke="{C["s6"]}"/>' + icon("home", 10, 6, 15, C["faded"]) +
             f'<text x="34" y="18.5" font-size="12" fill="{C["faded"]}">lookdev_creature_v012 <tspan fill="{C["s6"]}">  ›  </tspan>LOOKDEV_eyes<tspan fill="{C["s6"]}">  ›  </tspan><tspan fill="{C["fg"]}" font-weight="600">irisShading</tspan></text>'
             f'<text x="508" y="18.5" text-anchor="end" font-size="11" fill="{C["faded"]}" font-family="{MONO}">↑ U · 84%</text></g>')
    # box boundary rails
    o.append(f'<rect x="0" y="52" width="820" height="26" fill="{mix(C["graph"], CAT["box"], .2)}"/><text x="14" y="69" font-size="10.5" font-weight="700" letter-spacing="1" fill="{C["faded"]}">BOX INPUTS</text>')
    o.append(f'<rect x="0" y="420" width="820" height="26" fill="{mix(C["graph"], CAT["box"], .2)}"/><text x="14" y="437" font-size="10.5" font-weight="700" letter-spacing="1" fill="{C["faded"]}">BOX OUTPUTS</text>')
    pin = [(300, "in", "scene"), (470, "irisTint", "color"), (600, "filter", "filter")]
    for (x, lab, t) in pin:
        o.append(f'<rect x="{x-8}" y="75" width="16" height="6" rx="3" fill="{PLUG[t][0]}"/><text x="{x+12}" y="70" font-size="11" fill="{C["fg"]}">{lab}</text>')
    n1, P1 = node(220, 130, "irisSurface", "look", "shader", typ="PxrSurface", w=170, ins=(), outs=(), right="shader")
    n2, P2 = node(440, 210, "assignIris", "look", "brush", typ="ShaderAssignment", w=190, left="shader", right="filter")
    n3, P3 = node(400, 310, "irisAttrs", "look", "attr", typ="CustomAttributes", w=180)
    o.append(wire((300, 81), P2["in0"], "scene") + wire((470, 81), (P1["box"][0]+85, P1["box"][1]), "color") + wire((600, 81), P2["R"], "filter", (0, 1), (-1, 0)))
    o.append(wire(P1["R"], P2["L"], "shader", (1, 0), (1, 0)) + wire(P2["out0"], P3["in0"], "scene") + wire(P3["out0"], (P3["out0"][0], 420), "scene"))
    o.append(n1 + n2 + n3)
    o.append(f'<text x="30" y="385" font-size="11" fill="{C["faded"]}">promoted plugs become rails</text><text x="30" y="400" font-size="11" fill="{C["faded"]}">at the edges, not floating BoxIn nodes</text>')
    mw, mh, mx, my = 170, 96, 606, 316
    mm = f'<g transform="translate({mx},{my})"><rect width="{mw}" height="{mh}" rx="8" fill="{C["s2"]}" fill-opacity=".94" stroke="{C["s6"]}"/>'
    for (bx, by, bw) in [(40, 18, 30), (70, 34, 34), (72, 48, 32), (20, 60, 24), (110, 22, 30), (120, 70, 28)]:
        mm += f'<rect x="{bx}" y="{by}" width="{bw}" height="5" rx="1.5" fill="#5c6068"/>'
    mm += f'<rect x="30" y="12" width="90" height="56" fill="{C["accent"]}" fill-opacity=".08" stroke="{C["accent"]}"/><text x="8" y="90" font-size="9" fill="{C["dis"]}">drag to pan · scroll to zoom</text></g>'
    return panel(790, 470, "".join(o) + mm)

def p_focus():
    o = []
    nodes = [(60, 60, "keyLight", "source", "light", "PxrRectLight"), (260, 60, "rimLight", "source", "light", "PxrRectLight"),
             (460, 60, "fillLight", "source", "light", "PxrRectLight"), (60, 170, "lightGroup", "scene", "group", "Group"),
             (300, 250, "lightLinks", "look", "link", "LightLinker"), (560, 250, "ipr", "task", "ipr", "InteractiveRender")]
    sel = {1, 2}
    for i, (x, y, nm, cat, ic, t) in enumerate(nodes):
        st = ("selected",) if i in sel else ()
        if nm == "ipr": st = ("focus",)
        s, _ = node(x, y, nm, cat, ic, typ=t, w=170, state=st, ins=() if cat == "source" else ("scene",), outs=() if nm == "ipr" else ("scene",))
        o.append(s)
    o.insert(0, f'<rect x="230" y="36" width="440" height="88" fill="{C["accent"]}" fill-opacity=".06" stroke="{C["accent"]}" stroke-dasharray="4 3"/>')
    o.append(f'<g transform="translate(588,128)"><rect width="82" height="20" rx="10" fill="{C["accent"]}"/><text x="41" y="14" text-anchor="middle" font-size="11" font-weight="700" fill="{C["accentFg"]}">2 selected</text></g>')
    keys = [("` ", "Focus selected → Viewer follows"), ("F", "Frame selection"), ("⇧F", "Frame focus node"), ("D", "Toggle bypass"), ("1–9", "Jump to bookmark"), ("Tab", "Find / add node")]
    ky = 330
    for i, (k, t) in enumerate(keys):
        xx = 60 + (i % 3) * 250; yy = ky + (i // 3) * 40
        o.append(f'<rect x="{xx}" y="{yy}" width="{max(28, text_w(k, 11)+16)}" height="24" rx="5" fill="{C["s4"]}" stroke="{C["s6"]}"/><text x="{xx+max(28, text_w(k, 11)+16)/2}" y="{yy+16}" text-anchor="middle" font-size="11" font-family="{MONO}" fill="{C["fg"]}">{k}</text><text x="{xx+max(28, text_w(k, 11)+16)+10}" y="{yy+16}" font-size="11.5" fill="{C["faded"]}">{t}</text>')
    return panel(790, 470, "".join(o))

def p_find():
    o = []
    items = [("assignSkin", "look", "brush", "ShaderAssignment · root", "⏎ frame"), ("assignIris", "look", "brush", "ShaderAssignment · LOOKDEV_eyes", ""),
             ("assignTeeth", "look", "brush", "ShaderAssignment · LOOKDEV_mouth", "")]
    o.append(tab_menu(40, 40, "assign", items, w=520, recent=False).replace("↑↓ move · ⏎ add · ⇧⏎ add + connect · ⌥⏎ insert on wire · ⌘F find existing", "searches names, types and plug values · ⏎ frames it · enters Boxes for you"))
    o.append(f'<text x="40" y="300" font-size="12" fill="{C["faded"]}">⌘F mode of the same popup. It replaces the modal NodeFinderDialogue, so finding and adding are one muscle memory.</text>')
    return panel(790, 470, "".join(o))

def board():
    cells = [("Tab menu · add", p_tab(), "Fuzzy search over names, menu paths and plug names, with category chips and ranking that favours what you used recently. A ghost shows where the node will land and what it connects to. It's built on top of the existing NodeMenu definitions, so studio menus still work.", ["py"]),
             ("Drag to connect", p_drag(), "While you drag, every compatible port in view lights up and the rest of the graph fades. That is the existing <code>acceptsInput</code> query, now made visible.", ["cpp"]),
             ("Drop on empty", p_drop(), "Release on empty canvas and a Tab menu opens, filtered to nodes that accept the dragged plug type. The new node is created and connected in one step (Blender, Unreal, ComfyUI).", ["py", "cpp"]),
             ("Inside a Box: breadcrumbs, rails, minimap", p_box(), "A path bar with clickable crumbs replaces the window title as the only cue. Promoted plugs get edge rails. The minimap is an overlay with a viewport rect you can drag, toggled with M.", ["py", "cpp"]),
             ("Selection, focus and keys", p_focus(), "Marquee shows a live count. Focus moves to a flag on the node rather than a hidden frame. Existing hotkeys are kept; new ones get hint chips.", ["py"]),
             ("Find existing (⌘F)", p_find(), "The same popup in find mode, searching the whole script including inside Boxes.", ["py"])]
    html = '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:28px">' + "".join(
        f'<div class="card g" style="padding:0;overflow:hidden"><div style="padding:14px 18px 10px;display:flex;justify-content:space-between"><b style="font-size:15px">{t}</b><span>{"".join(f"<span class=\"tag t-{h}\">{ {"py":"Python","cpp":"C++"}[h] }</span>" for h in hs)}</span></div>{p}<div class="note" style="padding:12px 18px 18px">{d}</div></div>'
        for t, p, d, hs in cells) + "</div>"
    body = f'''<div class="kicker">GAFFER v2 · GRAPH EDITOR · BOARD 5</div><h1>Navigation and interaction</h1>
    <div class="lede">Gaffer's graph is fast once you know it, but almost nothing shows you what's possible. v2 makes the hidden queries visible: which ports accept this wire, where a new node will land, where you are inside a Box, and where the selection sits in the whole script.</div>
    {html}
    <div class="steal" style="margin-top:22px"><b>Steal from:</b> Houdini (Tab menu, network path bar), Nuke (Tab with recents, ` focus), Blender (drag-to-empty search, insert on wire), Unreal (context-sensitive palette from the drag), ComfyUI (search on release), Figma (minimap and live selection count).</div>'''
    return page(body)

if __name__ == "__main__":
    shoot([("07-graph-navigation", board(), 2560, 1200, True)])
