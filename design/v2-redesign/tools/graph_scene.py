from kit import *

def scene(lod="mid", highlight=True, overlays=True, w=1782, h=676, perf=False, dx=None):
    """The hero lookdev graph. Returns svg inner content (no <svg> wrapper)."""
    far = lod == "far"
    o = []; nodes = {}
    def N(key, *a, **k):
        k.setdefault("lod", lod)
        if perf and key in PERF: k["perf"] = PERF[key]
        s, P = node(*a, **k); nodes[key] = (s, P); return P
    PERF = {"asset": ("212 ms", .9), "world": ("4 ms", .05), "assign": ("38 ms", .25), "eyes": ("61 ms", .35), "opts": ("1 ms", .02), "outs": ("2 ms", .03)}
    cx = 840
    # backdrops first
    if not far or True:
        o.append(backdrop(362, 12, 990, 108, "ASSETS", "published v012 · /assets/creature"))
        o.append(backdrop(420, 262, 820, 84, "LOOKDEV", "creature skin · PxrSurface", col=CAT["look"]))
    yS, yG, yP, yA, yE, yO, yU, yR = 64, 140, 214, 290, 372, 448, 524, 604
    asset = N("asset", 380, yS, "creatureAsset", "source", "file", typ="SceneReader", w=180, ins=())
    key = N("key", 600, yS, "keyLight", "source", "light", typ="PxrRectLight", w=170, ins=(), state=("editing",), badges=("expr",), bookmark=None)
    rim = N("rim", 810, yS, "rimLight", "source", "light", typ="PxrRectLight", w=170, ins=())
    cam = N("cam", 1150, yS, "shotCam", "source", "camera", typ="Camera", w=160, ins=())
    world = N("world", cx-85, yG, "world", "scene", "group", typ="Group", w=170, array=("scene", 4, 5))
    prune = N("prune", cx-85, yP, "pruneProxy", "scene", "prune", typ="Prune", w=170, state=("disabled",), badges=("bypass",), right="filter")
    surf = N("surf", 470, yA+4, "skinSurface", "look", "shader", typ="PxrSurface", w=170, ins=(), outs=(), right="shader")
    filt = N("filt", 1040, yA-48, "bodyFilter", "filter", "funnel", typ="PathFilter", w=170, ins=(), outs=("filter",))
    assign = N("assign", cx-100, yA, "assignSkin", "look", "brush", typ="ShaderAssignment", w=200, left="shader", right="filter",
               state=("selected",), badges=("cached",))
    opts = N("opts", cx-95, yO, "renderSettings", "globals", "sliders", typ="StandardOptions", w=190, badges=("sheet", "ctx"))
    outs = N("outs", cx-80, yU, "Outputs", "globals", "monitor", w=160, state=("error",), badges=("error",),
             err=None if far else None)
    rend = N("rend", cx-80, yR, "Render", "task", "render", w=160, ins=("scene",), outs=("task",))
    ipr = N("ipr", cx+170, yR, "ipr", "task", "ipr", typ="InteractiveRender", w=190, ins=("scene",), outs=(), state=("focus",), badges=("compute",))
    expr = N("expr", 380, yG+8, "exposureExpr", "expr", "fx", typ="Expression", w=180, ins=(), outs=())
    sheet = N("sheet", 1180, yO, "shotSettings", "util", "grid", typ="Spreadsheet", w=180, ins=(), outs=())
    # box node
    if not far:
        bs, bP = boxnode(cx-95, yE, "LOOKDEV_eyes", inner=9, w=190)
    else:
        bs, bP = node(cx-95, yE, "LOOKDEV_eyes", "box", "box", w=190, lod="far")
    # wires (drawn before nodes)
    st = (lambda k: "up" if highlight else "normal")
    dn = "normal"
    W = []
    dotp = (1230, 124)
    W.append(wire(asset["out0"], world["in0"], "scene", state=st(0)))
    W.append(wire(key["out0"], world["in1"], "scene", state=st(0)))
    W.append(wire(rim["out0"], world["in2"], "scene", state=st(0)))
    W.append(wire(cam["out0"], dotp, "scene", state=st(0), arrow=False))
    W.append(wire(dotp, world["in3"], "scene", state=st(0)))
    W.append(wire(world["out0"], prune["in0"], "scene", state=st(0)))
    W.append(wire(prune["out0"], assign["in0"], "scene", state=st(0)))
    W.append(wire(surf["R"], assign["L"], "shader", (1, 0), (1, 0), state=st(0)))
    W.append(wire(filt["out0"], assign["R"], "filter", (0, 1), (-1, 0), state=st(0)))
    W.append(wire(assign["out0"], bP["in0"], "scene", state=dn))
    W.append(wire(bP["out0"], opts["in0"], "scene", state=dn))
    W.append(wire(opts["out0"], outs["in0"], "scene", state=dn))
    W.append(wire(outs["out0"], rend["in0"], "scene", state=dn))
    W.append(wire(outs["out0"], ipr["in0"], "scene", state=dn))
    W.append(wire(expr["R"] if "R" in expr else (expr["box"][0]+180, expr["box"][1]+20), (key["box"][0], key["box"][1]+20), "aux", (1, 0), (1, 0), state="dim" if highlight else "normal", arrow=False))
    W.append(wire((sheet["box"][0], sheet["box"][1]+20), (opts["box"][0]+opts["box"][2], opts["box"][1]+20), "aux", (-1, 0), (-1, 0), state="dim" if highlight else "normal", arrow=False))
    o += W
    if not far: o.append(dotnode(*dotp, "scene"))
    for k, (s, P) in nodes.items(): o.append(s)
    o.append(bs)
    if not far:
        b = outs["box"]
        o.append(f'<g transform="translate({b[0]+b[2]+14},{b[1]+6})"><rect width="282" height="24" rx="5" fill="#3a1d1c" stroke="{C["error"]}" stroke-opacity=".6"/>'
                 f'<text x="10" y="16" font-size="11" fill="#ffd9d6">beauty: unknown display driver "it_preview"</text></g>')
    if dx is None: dx = max(0, (w - 1782) / 2 + 62)
    o = [f'<g transform="translate({dx},0)">'] + o + ['</g>']
    if overlays and not far:
        # breadcrumb / path bar
        o.append(f'<g transform="translate(14,12)"><rect width="330" height="28" rx="7" fill="{C["s3"]}" stroke="{C["s6"]}" opacity=".97"/>'
                 + icon("home", 10, 6, 15, C["faded"]) +
                 f'<text x="34" y="18.5" font-size="12" fill="{C["faded"]}">lookdev_creature_v012 <tspan fill="{C["s6"]}">  ›  </tspan><tspan fill="{C["fg"]}" font-weight="600">root</tspan></text>'
                 f'<text x="318" y="18.5" text-anchor="end" font-size="11" fill="{C["faded"]}" font-family="{MONO}">100%</text></g>')
        # floating graph toolbar top-right
        tx = w - 360
        o.append(f'<g transform="translate({tx},12)"><rect width="346" height="28" rx="7" fill="{C["s3"]}" stroke="{C["s6"]}"/>'
                 + icon("search", 10, 6, 15, C["faded"]) + f'<text x="32" y="18.5" font-size="12" fill="{C["faded"]}">Tab · find / add node</text>'
                 f'<line x1="172" y1="6" x2="172" y2="22" stroke="{C["s6"]}"/>'
                 f'<rect x="180" y="4" width="92" height="20" rx="5" fill="{mix(C["s3"], C["accent"], .25)}" stroke="{C["accent"]}"/><text x="226" y="18" text-anchor="middle" font-size="11" fill="{C["fg"]}">Path: ↑ up</text>'
                 + icon("clock", 284, 6, 15, C["faded"]) + icon("layers", 312, 6, 15, C["faded"]) + "</g>")
        # minimap
        mw, mh = 220, 120; mx, my = w - mw - 14, h - mh - 14
        mm = f'<g transform="translate({mx},{my})"><rect width="{mw}" height="{mh}" rx="8" fill="{C["s2"]}" fill-opacity=".92" stroke="{C["s6"]}"/>'
        sx, sy = mw / 2000, mh / 1100
        for k, (s, P) in nodes.items():
            x0, y0, ww, hh = P["box"]
            mm += f'<rect x="{20+x0*sx*0.9:.1f}" y="{12+y0*sy*0.9:.1f}" width="{ww*sx*0.9:.1f}" height="{max(3, hh*sy*0.9):.1f}" rx="1" fill="#5c6068"/>'
        for xx, yy in [(1500, 300), (1600, 420), (1520, 520), (1700, 700), (300, 800), (420, 900)]:
            mm += f'<rect x="{20+xx*sx*0.9:.1f}" y="{12+yy*sy*0.9:.1f}" width="14" height="3" rx="1" fill="#4a4d53"/>'
        mm += f'<rect x="{20-dx*sx*0.9:.1f}" y="{12}" width="{w*sx*0.9:.1f}" height="{h*sy*0.9:.1f}" fill="{C["accent"]}" fill-opacity=".08" stroke="{C["accent"]}" stroke-width="1.2"/>'
        mm += f'<rect x="{20+ (assign["box"][0])*sx*0.9:.1f}" y="{12+assign["box"][1]*sy*0.9:.1f}" width="{200*sx*0.9:.1f}" height="3" fill="{C["accent"]}"/>'
        mm += f'<circle cx="{20+(outs["box"][0]+160)*sx*0.9:.1f}" cy="{12+outs["box"][1]*sy*0.9:.1f}" r="2.5" fill="{C["error"]}"/></g>'
        o.append(mm)
    return "".join(o), nodes
