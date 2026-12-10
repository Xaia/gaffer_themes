"""Faithful recreation of Gaffer's current (stock) look, from _StyleSheet.py / StandardStyle.cpp / graphEditor.py defaults."""
from kit import mix, svg as ksvg, icon
import hero
CL = dict(s0="#000000", s1="#232323", s2="#343434", s3="#424242", s4="#484848", s5="#606060", s6="#7d7d7d", border="#555555",
          fg="#e0e0e0", fgFaded="#a3a3a3", fgDisabled="#7a7a7a", accent="#779cbd", accentHover="#8eaecb", accentFg="#ffffff", selectionBg="#779cbd",
          error="#ff5555", warning="#ef8118", info="#80b3fe", success="#80985e", animated="#80985e", animatedFg="#ffffff", playhead="#f0dc28",
          graphBg="#424242", viewerBg="#424242", focus="#e0e0e0")
THEME = dict(id="classic", name="Classic", pitch="", fontUI="DejaVu Sans", fontMono="DejaVu Sans Mono", fontGL="Vera.ttf",
             fontSize=10, fontSmall=10, fontHeading=10, fontMonoSize=11, tabCase="none", tabTracking="0",
             radius=dict(rounded=6, widget=4, control=2, node=4, nodule=4),
             spacing=dict(unit=4, panelGap=4, tabHeight=26, rowHeight=24, fieldHeight=20, padX=6, padY=2, sectionGap=8),
             borderStyle="tonal", c=CL,
             nodes=dict(default="#666666", sceneProcessor="#7e3c6c", sceneElementProcessor="#304669", globalsProcessor="#418147",
                        transform="#7c4f39", task="#9b2727", shader="#666666", subGraph="#393939", editScope="#306499",
                        expression="#4d734d", spreadsheet="#b08b38", backdrop="#4d4d4d"),
             nodeText="#e6e6e6",
             plugs=dict(scene="#3d5679", filter="#b0893a", shader="#999999", task="#b55959", float="#3f6078", int="#999999",
                        color="#b0893a", v3f="#782e2e", string="#999999", bool="#999999", default="#999999"))

def cnode(x, y, w, label, fill, sel=False, ins=1, outs=1, left=False, right=False, lcol=None, rcol=None, err=False, focus=False):
    f = "#779cbd" if sel else fill
    s = ""
    if focus: s += f'<rect x="{x-5}" y="{y-5}" width="{w+10}" height="{36}" rx="7" fill="none" stroke="#e0e0e0" stroke-width="1.5"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="4" fill="{f}" stroke="{mix(f, "#000000", .45)}" stroke-width="1.2"/>'
    s += f'<text x="{x+w/2}" y="{y+17}" text-anchor="middle" font-family="DejaVu Sans" font-weight="700" font-size="11" fill="#e6e6e6">{label}</text>'
    P = {}
    for i in range(ins):
        cx = x + w*(i+1)/(ins+1); s += f'<circle cx="{cx}" cy="{y}" r="4" fill="#3d5679" stroke="#1a1a1a"/>'; P[f"in{i}"] = (cx, y)
    for i in range(outs):
        cx = x + w*(i+1)/(outs+1); s += f'<circle cx="{cx}" cy="{y+26}" r="4" fill="#3d5679" stroke="#1a1a1a"/>'; P[f"out{i}"] = (cx, y+26)
    if left: s += f'<circle cx="{x}" cy="{y+13}" r="4" fill="{lcol or "#999"}" stroke="#1a1a1a"/>'; P["L"] = (x, y+13)
    if right: s += f'<circle cx="{x+w}" cy="{y+13}" r="4" fill="{rcol or "#b0893a"}" stroke="#1a1a1a"/>'; P["R"] = (x+w, y+13)
    if err: s += f'<circle cx="{x+w+12}" cy="{y+13}" r="8" fill="#d33"/><text x="{x+w+12}" y="{y+17.5}" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">!</text>'
    return s, P

def cwire(a, b, col="#999999", horiz=False):
    d = max(25, abs(b[1]-a[1])*0.5) if not horiz else max(25, abs(b[0]-a[0])*0.5)
    if horiz: return f'<path d="M{a[0]},{a[1]} C{a[0]+d},{a[1]} {b[0]-d},{b[1]} {b[0]},{b[1]}" stroke="{col}" stroke-width="1.5" fill="none"/>'
    return f'<path d="M{a[0]},{a[1]} C{a[0]},{a[1]+d} {b[0]},{b[1]-d} {b[0]},{b[1]}" stroke="{col}" stroke-width="1.5" fill="none"/>'

def graph(w, h):
    cx = w/2 - 40
    o = [f'<rect x="{cx-430}" y="12" width="1000" height="88" rx="4" fill="#4d4d4d" stroke="#3a3a3a"/><text x="{cx-420}" y="30" font-family="DejaVu Sans" font-weight="700" font-size="12" fill="#cfcfcf">ASSETS</text>',
         f'<rect x="{cx-360}" y="262" width="800" height="72" rx="4" fill="#4d4d4d" stroke="#3a3a3a"/><text x="{cx-350}" y="280" font-family="DejaVu Sans" font-weight="700" font-size="12" fill="#cfcfcf">LOOKDEV</text>']
    n = {}
    def N(k, *a, **kw): s, P = cnode(*a, **kw); n[k] = (s, P); return P
    a = N("a", cx-400, 54, 130, "creatureAsset", "#666666")
    k = N("k", cx-220, 54, 110, "keyLight", "#666666")
    r = N("r", cx-60, 54, 110, "rimLight", "#666666")
    c = N("c", cx+300, 54, 110, "shotCam", "#666666")
    g = N("g", cx-60, 140, 110, "world", "#7e3c6c", ins=4)
    p = N("p", cx-60, 214, 110, "pruneProxy", mix("#7e3c6c", "#424242", .75))
    sf = N("sf", cx-330, 292, 120, "skinSurface", "#666666", ins=0, outs=0, right=True, rcol="#999")
    f = N("f", cx+200, 236, 110, "bodyFilter", "#666666", ins=0)
    s = N("s", cx-75, 292, 140, "assignSkin", "#7e3c6c", sel=True, left=True, right=True)
    b = N("b", cx-70, 372, 130, "LOOKDEV_eyes", "#393939")
    o2 = N("o", cx-75, 448, 140, "renderSettings", "#418147")
    u = N("u", cx-60, 524, 110, "Outputs", "#418147", err=True)
    R = N("R", cx-60, 604, 110, "Render", "#9b2727", outs=0)
    i = N("i", cx+160, 604, 110, "ipr", "#9b2727", outs=0, focus=True)
    e = N("e", cx-400, 148, 120, "exposureExpr", "#4d734d", ins=0, outs=0)
    sh = N("sh", cx+300, 448, 120, "shotSettings", "#b08b38", ins=0, outs=0)
    W = [cwire(a["out0"], g["in0"]), cwire(k["out0"], g["in1"]), cwire(r["out0"], g["in2"]), cwire(c["out0"], g["in3"]),
         cwire(g["out0"], p["in0"]), cwire(p["out0"], s["in0"]), cwire(sf["R"], s["L"], horiz=True), cwire(f["out0"], s["R"], "#999999"),
         cwire(s["out0"], b["in0"]), cwire(b["out0"], o2["in0"]), cwire(o2["out0"], u["in0"]), cwire(u["out0"], R["in0"]), cwire(u["out0"], i["in0"]),
         f'<path d="M{cx-280},{161} L{cx-220},{80}" stroke="#4d734d" stroke-width="1" stroke-dasharray="2 2"/>',
         f'<path d="M{cx+300},{461} L{cx+65},{461}" stroke="#4d734d" stroke-width="1" stroke-dasharray="2 2"/>']
    o += W + [v[0] for v in n.values()]
    return "".join(o), n

def viewer(w, h):
    tb = ('<div style="height:28px;display:flex;align-items:center;gap:3px;padding:0 4px;background:#424242;font:10px DejaVu Sans;color:#e0e0e0">'
          + "".join(f'<div style="height:20px;padding:0 6px;display:flex;align-items:center;background:linear-gradient(#6a6a6a,#606060 10%,#555);border-radius:2px;border:1px solid #3a3a3a">{x} ▾</div>'
                    for x in ["Edit Scope: None", "RenderMan", "Solid", "Expansion", "Selection Mask", "shotCam"]) +
          '<div style="flex:1"></div>' + "".join(f'<div style="height:20px;padding:0 6px;display:flex;align-items:center;background:#555;border-radius:2px;border:1px solid #3a3a3a">{x}</div>' for x in ["Inspect", "Grid", "Gnomon"]) + '</div>')
    bh = h - 28
    o = [f'<rect width="{w}" height="{bh}" fill="#424242"/>']
    cxx, hor = w*0.5, bh*0.40
    def proj(X, Z):
        cz = Z + 14.0; f = 560; return (cxx + X*f/cz, hor + 4.0*f/cz)
    for ii in range(-12, 13):
        a, b = proj(ii, -7), proj(ii, 14); o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#555" stroke-width="1"/>')
    for j in range(-7, 15):
        a, b = proj(-12, j), proj(12, j); o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#555" stroke-width="1"/>')
    gw = w*0.78; gh = gw/2.39
    if gh > bh*0.78: gh = bh*0.78; gw = gh*2.39
    gx, gy = (w-gw)/2, (bh-gh)/2
    o.append(f'<defs><radialGradient id="cb" cx="38%" cy="30%" r="72%"><stop offset="0" stop-color="#e3cbb8"/><stop offset=".45" stop-color="#9c7b67"/><stop offset="1" stop-color="#261c17"/></radialGradient></defs>')
    o.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="#262626"/><rect x="{gx}" y="{gy+gh*0.64}" width="{gw}" height="{gh*0.36}" fill="#3a3632"/>')
    o.append(f'<circle cx="{gx+gw*0.5}" cy="{gy+gh*0.5}" r="{gh*0.33}" fill="url(#cb)"/><circle cx="{gx+gw*0.78}" cy="{gy+gh*0.7}" r="{gh*0.14}" fill="#7d858c"/>')
    o.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="none" stroke="#9a9a9a"/>')
    o.append(f'<rect x="{gx+gw*0.3}" y="{gy+gh*0.14}" width="{gw*0.4}" height="{gh*0.74}" fill="none" stroke="#bbb" stroke-dasharray="3 3"/>')
    sx, sy = gx+gw*0.5, gy+gh*0.5
    o.append(f'<line x1="{sx}" y1="{sy}" x2="{sx+90}" y2="{sy+14}" stroke="#ba2b2b" stroke-width="2"/><line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy-90}" stroke="#339133" stroke-width="2"/><line x1="{sx}" y1="{sy}" x2="{sx-55}" y2="{sy+45}" stroke="#335cbd" stroke-width="2"/>')
    o.append(f'<g transform="translate(40,{bh-40})"><line x1="0" y1="0" x2="26" y2="7" stroke="#ba2b2b" stroke-width="2"/><line x1="0" y1="0" x2="0" y2="-28" stroke="#339133" stroke-width="2"/><line x1="0" y1="0" x2="-16" y2="14" stroke="#335cbd" stroke-width="2"/></g>')
    col = ('<div style="position:absolute;left:0;top:28px;width:30px;padding-top:4px">' + "".join(
        f'<div style="width:24px;height:24px;margin:3px;border-radius:3px;background:{"#779cbd" if t=="move" else "transparent"};display:flex;align-items:center;justify-content:center"><svg width="14" height="14">{icon(t,0,0,14,"#e0e0e0")}</svg></div>'
        for t in ["select", "move", "rotate", "scale", "camera", "crop", "bulbtool"]) + '</div>')
    return (f'<div style="position:relative;width:{w}px;height:{h}px;background:#424242">{tb}<div style="position:absolute;left:0;top:28px">{ksvg(w, bh, "".join(o))}</div>{col}</div>', None)

def window():
    return hero.window(graph_inner_fn=graph, viewer_fn=viewer, theme=THEME, title="stock look (recreated from source defaults)", graph_bg="#424242")

if __name__ == "__main__":
    from kit import shoot
    shoot([("zz-classic", window(), 2560, 1440, False)])
