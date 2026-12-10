from kit import *

VCSS = f"""
.vw{{position:relative;overflow:hidden;background:{C["viewer"]};font-family:{FONT}}}
.vbar{{position:absolute;left:0;right:0;top:0;height:40px;background:{C["s3"]};border-bottom:1px solid {C["border"]};display:flex;align-items:center;gap:8px;padding:0 10px;z-index:5;font-size:12px}}
.grp{{display:flex;align-items:center;gap:2px;background:{C["s2"]};border:1px solid {C["border"]};border-radius:7px;padding:2px;height:30px}}
.seg{{height:24px;padding:0 10px;display:flex;align-items:center;gap:6px;border-radius:5px;color:{C["faded"]};white-space:nowrap}}
.seg.on{{background:{C["s5"]};color:{C["fg"]};box-shadow:inset 0 0 0 1px {C["s6"]}}}
.seg.acc{{background:{mix(C["s3"], C["accent"], .28)};color:{C["fg"]};box-shadow:inset 0 0 0 1px {C["accent"]}}}
.lbl{{color:{C["dis"]};font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;margin:0 2px 0 6px}}
.caret{{width:0;height:0;border-left:4px solid transparent;border-right:4px solid transparent;border-top:5px solid {C["faded"]}}}
.dotg{{width:7px;height:7px;border-radius:50%;background:{C["success"]};box-shadow:0 0 0 3px rgba(108,194,138,.18)}}
.sp{{flex:1}}
.rail{{position:absolute;left:10px;top:56px;width:40px;background:{C["s3"]};border:1px solid {C["border"]};border-radius:9px;padding:4px;z-index:5;display:flex;flex-direction:column;gap:2px;box-shadow:0 8px 24px rgba(0,0,0,.35)}}
.tool{{width:30px;height:30px;border-radius:6px;display:flex;align-items:center;justify-content:center}}
.tool.on{{background:{C["accent"]}}} .rsep{{height:1px;background:{C["s6"]};margin:3px 4px}}
.hud{{position:absolute;z-index:4;background:rgba(17,18,20,.72);border:1px solid rgba(255,255,255,.07);border-radius:7px;padding:6px 10px;font-size:12px;color:{C["fg"]};display:flex;align-items:center;gap:10px;white-space:nowrap;backdrop-filter:blur(6px)}}
.hud .k{{color:{C["faded"]}}} .mono{{font-family:'{MONO}';font-size:11.5px}}
.toolopts{{position:absolute;z-index:5;left:50%;transform:translateX(-50%);bottom:14px;background:{C["s3"]};border:1px solid {C["s6"]};border-radius:9px;height:36px;display:flex;align-items:center;gap:10px;padding:0 12px;font-size:12px;box-shadow:0 8px 24px rgba(0,0,0,.4)}}
.fld{{background:{C["s5"]};border-radius:4px;padding:3px 8px;font-family:'{MONO}';font-size:11.5px}}
.istrip{{position:absolute;left:0;right:0;bottom:0;height:42px;background:{C["s3"]};border-top:1px solid {C["border"]};display:flex;align-items:center;gap:8px;padding:0 10px;z-index:5;font-size:12px}}
.ch{{width:22px;height:22px;border-radius:4px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:11px;font-family:'{MONO}'}}
.sl{{position:relative;width:120px;height:22px}} .sl i{{position:absolute;left:0;right:0;top:10px;height:3px;background:{C["s1"]};border-radius:2px}}
.sl b{{position:absolute;top:5px;width:12px;height:12px;border-radius:50%;background:{C["fg"]};margin-left:-6px}} .sl em{{position:absolute;left:50%;top:6px;width:1px;height:10px;background:{C["s6"]}}}
"""

def tool_rail(active="move"):
    groups = [["select"], ["move", "rotate", "scale"], ["camera", "crop"], ["bulbtool", "target"], ["pipette"]]
    s = '<div class="rail">'
    for gi, g in enumerate(groups):
        if gi: s += '<div class="rsep"></div>'
        for t in g:
            on = t == active
            s += f'<div class="tool{" on" if on else ""}"><svg width="16" height="16">{icon(t, 0, 0, 16, C["accentFg"] if on else C["faded"])}</svg></div>'
    return s + "</div>"

def top_bar(mode="scene", renderer="RenderMan"):
    def seg(items, on, acc=False):
        return '<div class="grp">' + "".join(f'<div class="seg{(" acc" if acc else " on") if i == on else ""}">{x}</div>' for i, x in enumerate(items)) + "</div>"
    if mode == "scene":
        r = ["OpenGL", "Cycles", f'<span class="dotg"></span>RenderMan']
        return (f'<div class="vbar">'
                f'<div class="grp"><div class="seg on">Scene <span class="caret"></span></div></div>'
                f'<div class="grp"><div class="seg on"><svg width="14" height="14">{icon("camera",0,0,14,C["fg"])}</svg>shotCam <span class="caret"></span></div><div class="seg">Look through</div></div>'
                f'<span class="lbl">Render</span>{seg(r, 2, True)}'
                f'<div class="grp"><div class="seg"><svg width="12" height="12">{icon("pause",0,0,12,C["fg"])}</svg></div><div class="seg"><svg width="12" height="12">{icon("stop",0,0,12,C["fg"])}</svg></div><div class="seg">XPU · 64spp <span class="caret"></span></div></div>'
                f'<div class="sp"></div>'
                f'<span class="lbl">Shading</span>{seg(["Wire", "Solid", "Lit", "Final"], 3)}'
                f'<div class="sp"></div>'
                f'<div class="grp"><div class="seg on">Overlays <span class="caret"></span></div><div class="seg">Select: All <span class="caret"></span></div><div class="seg">Expand <span class="caret"></span></div></div>'
                f'<div class="grp"><div class="seg">Inspect</div></div>'
                f'<div class="grp"><div class="seg on" style="color:{C["fg"]}"><span style="width:8px;height:8px;border-radius:2px;background:#2f5a8a"></span>Edit scope: lookdevEdits <span class="caret"></span></div></div>'
                f'</div>')
    return (f'<div class="vbar">'
            f'<div class="grp"><div class="seg on">Image <span class="caret"></span></div></div>'
            f'<div class="grp"><div class="seg on">beauty <span class="caret"></span></div><div class="seg">view: left</div></div>'
            f'<span class="lbl">Compare</span>{seg(["Off", "Wipe", "Over", "Difference", "Side by side"], 1, True)}'
            f'<div class="grp"><div class="seg on">B: Catalogue · render_v011 <span class="caret"></span></div><div class="seg">⇄ swap</div></div>'
            f'<div class="sp"></div>'
            f'<div class="grp"><div class="seg">Fit</div><div class="seg on">1:1</div><div class="seg">Region</div></div>'
            f'</div>')

def scene_svg(w, h, gate=True, gizmo=True, crop=True, lightlink=False, rendered=True, region=None):
    o = ['<defs><radialGradient id="vb" cx="38%" cy="30%" r="72%"><stop offset="0" stop-color="#e3cbb8"/><stop offset=".45" stop-color="#9c7b67"/><stop offset="1" stop-color="#261c17"/></radialGradient>'
         '<radialGradient id="vb2" cx="40%" cy="30%" r="75%"><stop offset="0" stop-color="#b9c6cf"/><stop offset="1" stop-color="#28323a"/></radialGradient>'
         '<radialGradient id="vsh" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="vfl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2d2a27"/><stop offset="1" stop-color="#4a443e"/></linearGradient>'
         '<pattern id="llh" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="#000" stroke-opacity=".45" stroke-width="3"/></pattern></defs>']
    o.append(f'<rect width="{w}" height="{h}" fill="{C["viewer"]}"/>')
    # grid
    cx, hor = w*0.5, h*0.40
    def proj(X, Z):
        cz = Z + 14.0; f = 560; return (cx + X*f/cz, hor + 4.0*f/cz)
    for i in range(-12, 13):
        a, b = proj(i, -7), proj(i, 14); o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#444" stroke-width="{1.5 if i == 0 else 1}"/>')
    for j in range(-7, 15):
        a, b = proj(-12, j), proj(12, j); o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#444" stroke-width="{1.5 if j == 0 else 1}"/>')
    # film gate (2.39) with dimmed outside
    gw = w*0.78; gh = gw/2.39
    if gh > h*0.78: gh = h*0.78; gw = gh*2.39
    gx, gy = (w-gw)/2, (h-gh)/2 + 8
    # rendered content inside gate
    if rendered:
        o.append(f'<clipPath id="gate"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}"/></clipPath><g clip-path="url(#gate)">'
                 f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="#1f1d1b"/>'
                 f'<rect x="{gx}" y="{gy+gh*0.64}" width="{gw}" height="{gh*0.36}" fill="url(#vfl)"/>'
                 f'<ellipse cx="{gx+gw*0.5}" cy="{gy+gh*0.84}" rx="{gw*0.17}" ry="{gh*0.05}" fill="url(#vsh)"/>'
                 f'<circle cx="{gx+gw*0.5}" cy="{gy+gh*0.50}" r="{gh*0.33}" fill="url(#vb)"/>'
                 f'<circle cx="{gx+gw*0.44}" cy="{gy+gh*0.38}" r="{gh*0.035}" fill="#fff" opacity=".6"/>'
                 f'<circle cx="{gx+gw*0.78}" cy="{gy+gh*0.70}" r="{gh*0.14}" fill="url(#vb2)"/>'
                 f'<path d="M{gx+gw*0.12},{gy+gh*0.86} l{gh*0.18},-{gh*0.08} l{gh*0.18},{gh*0.08} l-{gh*0.18},{gh*0.08}z" fill="#6d6d6d"/>'
                 f'<path d="M{gx+gw*0.12},{gy+gh*0.86} v-{gh*0.2} l{gh*0.18},-{gh*0.08} v{gh*0.2}z" fill="#585858"/>'
                 f'<path d="M{gx+gw*0.12+gh*0.18},{gy+gh*0.78} v-{gh*0.2} l{gh*0.18},{gh*0.08} v{gh*0.2}z" fill="#4a4a4a"/>'
                 '</g>')
        # bucket progress (unrendered tiles, right part)
        for i in range(6):
            for j in range(3):
                if (i + j) % 3 == 0:
                    tx, ty = gx + gw*0.62 + i*gw*0.063, gy + gh*0.02 + j*gh*0.15
                    o.append(f'<rect x="{tx}" y="{ty}" width="{gw*0.06}" height="{gh*0.14}" fill="#141414" opacity=".85"/>')
        o.append(f'<rect x="{gx+gw*0.62+gw*0.063*1}" y="{gy+gh*0.02+gh*0.15*2}" width="{gw*0.06}" height="{gh*0.14}" fill="none" stroke="#fff" stroke-opacity=".7"/>')
    if gate:
        o.append(f'<path d="M0,0 H{w} V{h} H0 Z M{gx},{gy} V{gy+gh} H{gx+gw} V{gy} Z" fill="#000" fill-opacity=".45" fill-rule="evenodd"/>')
        o.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="none" stroke="#d8d8d8" stroke-opacity=".7"/>')
        o.append(f'<rect x="{gx+gw*0.05}" y="{gy+gh*0.05}" width="{gw*0.9}" height="{gh*0.9}" fill="none" stroke="#d8d8d8" stroke-opacity=".22" stroke-dasharray="6 6"/>')
        o.append(f'<text x="{gx+gw-6}" y="{gy-7}" text-anchor="end" font-size="11" fill="#9a9a9a" font-family="{MONO}">action safe 90%</text>')
    G = dict(gx=gx, gy=gy, gw=gw, gh=gh)
    sx, sy, sr = gx+gw*0.5, gy+gh*0.50, gh*0.33
    if lightlink:
        # unlinked object hatched + dimmed, linked outlined green
        o.append(f'<circle cx="{gx+gw*0.78}" cy="{gy+gh*0.70}" r="{gh*0.14}" fill="url(#llh)"/><circle cx="{gx+gw*0.78}" cy="{gy+gh*0.70}" r="{gh*0.14+1}" fill="none" stroke="#9aa0a6" stroke-dasharray="4 3"/>')
        o.append(f'<circle cx="{sx}" cy="{sy}" r="{sr+2}" fill="none" stroke="{C["success"]}" stroke-width="2.4"/>')
        o.append(f'<path d="M{gx+gw*0.12},{gy+gh*0.86} l{gh*0.18},-{gh*0.08} l{gh*0.18},{gh*0.08} l-{gh*0.18},{gh*0.08}z M{gx+gw*0.12},{gy+gh*0.86} v-{gh*0.2} l{gh*0.18},-{gh*0.08} l{gh*0.18},{gh*0.08} v{gh*0.2}" fill="none" stroke="{C["success"]}" stroke-width="2"/>')
        # light rays from key light to linked objects
        lx, ly = gx+gw*0.2, gy+gh*0.16
        for (tx, ty) in [(sx-sr*0.6, sy-sr*0.6), (gx+gw*0.12+gh*0.18, gy+gh*0.7)]:
            o.append(f'<line x1="{lx}" y1="{ly}" x2="{tx}" y2="{ty}" stroke="{C["success"]}" stroke-opacity=".55" stroke-dasharray="2 5"/>')
        o.append(f'<line x1="{lx}" y1="{ly}" x2="{gx+gw*0.78}" y2="{gy+gh*0.70}" stroke="{C["error"]}" stroke-opacity=".6" stroke-dasharray="2 5"/>')
        o.append(f'<g transform="translate({lx},{ly}) rotate(-25)"><rect x="-38" y="-20" width="76" height="40" fill="{C["success"]}" fill-opacity=".08" stroke="{C["success"]}" stroke-width="2"/></g>')
    elif gizmo:
        o.append(f'<circle cx="{sx}" cy="{sy}" r="{sr+1.5}" fill="none" stroke="{C["accent"]}" stroke-width="2"/>')
        o.append(translate_gizmo(sx, sy, 120))
        o.append(f'<g transform="translate({sx+130},{sy-104})"><rect width="178" height="26" rx="6" fill="rgba(17,18,20,.85)" stroke="rgba(255,255,255,.1)"/>'
                 f'<text x="10" y="17" font-size="11.5" font-family="{MONO}" fill="{C["fg"]}"><tspan fill="#e06666">Δx +12.40</tspan>  y 0.00  z 0.00</text></g>')
    if crop:
        rx, ry, rw, rh = region or (gx+gw*0.30, gy+gh*0.14, gw*0.40, gh*0.74)
        o.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="none" stroke="{C["warning"]}" stroke-width="1.6" stroke-dasharray="8 5"/>')
        for (hx, hy) in [(rx, ry), (rx+rw, ry), (rx, ry+rh), (rx+rw, ry+rh), (rx+rw/2, ry), (rx+rw/2, ry+rh), (rx, ry+rh/2), (rx+rw, ry+rh/2)]:
            o.append(f'<rect x="{hx-4}" y="{hy-4}" width="8" height="8" rx="1.5" fill="{C["warning"]}"/>')
        o.append(f'<g transform="translate({rx},{ry-28})"><rect width="196" height="22" rx="5" fill="{C["warning"]}"/><text x="8" y="15" font-size="11" font-weight="600" fill="#1d1203">RENDER REGION · 0.30–0.70 × 0.14–0.88</text></g>')
    # light gizmo (rect light) at top-left inside gate
    if not lightlink:
        lx, ly = gx+gw*0.2, gy+gh*0.16
        o.append(f'<g transform="translate({lx},{ly}) rotate(-25)" stroke="#f0d78a" fill="none" stroke-width="1.8"><rect x="-38" y="-20" width="76" height="40" fill="#f0d78a" fill-opacity=".08"/>'
                 f'<line x1="0" y1="0" x2="0" y2="56" stroke-dasharray="4 3"/><path d="M-6,48 L0,60 L6,48" fill="#f0d78a" stroke="none"/></g>'
                 f'<circle cx="{lx+28}" cy="{ly+44}" r="5" fill="#f0d78a"/><text x="{lx+38}" y="{ly+48}" font-size="11" fill="#f0d78a" font-family="{MONO}">exposure 3.50</text>'
                 f'<text x="{lx-40}" y="{ly-30}" font-size="11.5" fill="#f0d78a">keyLight</text>')
    return "".join(o), G

def translate_gizmo(x, y, L=110):
    X, Y, Z = "#e05a5a", "#6cc06c", "#5b8fe0"
    s = ""
    for (dx, dy, c, lab) in [(L, 18, X, "x"), (0, -L, Y, "y"), (-L*0.62, L*0.5, Z, "z")]:
        s += f'<line x1="{x}" y1="{y}" x2="{x+dx}" y2="{y+dy}" stroke="#000" stroke-opacity=".45" stroke-width="7" stroke-linecap="round"/>'
        s += f'<line x1="{x}" y1="{y}" x2="{x+dx}" y2="{y+dy}" stroke="{c}" stroke-width="{4.5 if lab=="x" else 3.2}" stroke-linecap="round"/>'
        ang = math.degrees(math.atan2(dy, dx))
        s += f'<path d="M0,-8 L18,0 L0,8 Z" fill="{c}" stroke="#000" stroke-opacity=".4" transform="translate({x+dx},{y+dy}) rotate({ang})"/>'
    # plane handles
    s += f'<path d="M{x+30},{y+5} L{x+30},{y-25} L{x},{y-30}" fill="none" stroke="{Z}" stroke-width="2"/><rect x="{x+4}" y="{y-26}" width="22" height="24" fill="{Z}" fill-opacity=".25"/>'
    s += f'<rect x="{x-9}" y="{y-9}" width="18" height="18" rx="3" fill="#ffffff" fill-opacity=".9" stroke="#000" stroke-opacity=".5"/>'
    s += f'<text x="{x+L+24}" y="{y+24}" font-size="12" font-weight="700" fill="{X}">X</text>'
    return s

def view_cube(x, y, s=84):
    f = (f'<g transform="translate({x},{y})">'
         f'<path d="M{s*0.5},0 L{s},{s*0.25} L{s*0.5},{s*0.5} L0,{s*0.25}Z" fill="#5d6168"/>'
         f'<path d="M0,{s*0.25} L{s*0.5},{s*0.5} V{s} L0,{s*0.75}Z" fill="#43474d"/>'
         f'<path d="M{s},{s*0.25} L{s*0.5},{s*0.5} V{s} L{s},{s*0.75}Z" fill="#363a40"/>'
         f'<text x="{s*0.5}" y="{s*0.3}" text-anchor="middle" font-size="10" font-weight="700" fill="#e4e6e9">TOP</text>'
         f'<text x="{s*0.24}" y="{s*0.68}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#d0d3d8">FRONT</text>'
         f'<text x="{s*0.77}" y="{s*0.68}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b9bdc2">RIGHT</text>'
         f'<path d="M{s*0.5},{s*0.5} l0,{s*0.5}" stroke="{C["accent"]}" stroke-width="2"/>'
         f'<g transform="translate({-26},{s-10})">{icon("home",0,0,16,C["faded"])}</g>'
         f'<text x="{s+8}" y="{s-2}" font-size="10" fill="{C["faded"]}" font-family="{MONO}">persp</text></g>')
    return f

def gnomon(x, y):
    return (f'<g transform="translate({x},{y})"><line x1="0" y1="0" x2="28" y2="8" stroke="#e05a5a" stroke-width="2.5"/><line x1="0" y1="0" x2="0" y2="-30" stroke="#6cc06c" stroke-width="2.5"/>'
            f'<line x1="0" y1="0" x2="-17" y2="15" stroke="#5b8fe0" stroke-width="2.5"/><text x="31" y="13" font-size="10" fill="#e05a5a">X</text><text x="-3" y="-34" font-size="10" fill="#6cc06c">Y</text><text x="-28" y="26" font-size="10" fill="#5b8fe0">Z</text></g>')

def scene_viewer(w, h, toolopts=True, **kw):
    body_h = h - 40
    sv, G = scene_svg(w, body_h, **kw)
    sv += view_cube(w - 120, 70) + gnomon(w - 160, body_h - 40)
    html = f'<div class="vw" style="width:{w}px;height:{h}px">{top_bar("scene")}'
    html += f'<div style="position:absolute;left:0;top:40px">{svg(w, body_h, sv)}</div>'
    html += tool_rail("move")
    html += (f'<div class="hud" style="left:64px;top:52px"><span><b>shotCam</b></span><span class="k mono">35mm · f/2.8</span><span class="k mono">2048×858</span><span class="mono">frame <b>1042</b></span></div>')
    html += (f'<div class="hud" style="right:220px;top:52px;gap:12px"><span class="dotg"></span><span>RenderMan XPU</span>'
             f'<span style="width:120px;height:5px;border-radius:3px;background:#2e3034;position:relative;display:inline-block"><span style="position:absolute;left:0;top:0;bottom:0;width:34%;background:{C["accent"]};border-radius:3px"></span></span>'
             f'<span class="mono">34%</span><span class="k mono">22/64 spp · 0:12</span></div>')
    html += (f'<div class="hud" style="left:64px;bottom:{64 if toolopts else 14}px"><svg width="13" height="13">{icon("select",0,0,13,C["accent"])}</svg>'
             f'<span class="mono"><span class="k">/world/</span>creature/<b>body</b></span><span class="k">· 1 selected · mesh 182k faces</span></div>')
    if toolopts:
        html += (f'<div class="toolopts"><svg width="14" height="14">{icon("move",0,0,14,C["accent"])}</svg><b>Translate</b>'
                 f'<span class="k" style="color:{C["faded"]}">Orientation</span><span class="fld">Local ▾</span>'
                 f'<span style="color:{C["faded"]}">Snap</span><span class="fld">0.5 cm</span><span style="color:{C["faded"]}">Target</span><span class="fld" style="background:#2f5a8a">lookdevEdits</span>'
                 f'<span style="color:{C["faded"]}">W/E/R · hold Ctrl to snap</span></div>')
    return html + "</div>", G

def image_viewer(w, h):
    body_h = h - 40 - 42
    o = ['<defs><radialGradient id="ia" cx="38%" cy="30%" r="72%"><stop offset="0" stop-color="#f0d2bc"/><stop offset=".45" stop-color="#a7806a"/><stop offset="1" stop-color="#241a15"/></radialGradient>'
         '<radialGradient id="ib" cx="38%" cy="30%" r="72%"><stop offset="0" stop-color="#d2d9e3"/><stop offset=".45" stop-color="#7d7f86"/><stop offset="1" stop-color="#181a1e"/></radialGradient>'
         '<linearGradient id="ifl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2d2a27"/><stop offset="1" stop-color="#4a443e"/></linearGradient>'
         '<linearGradient id="iflb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#25282c"/><stop offset="1" stop-color="#3b3f45"/></linearGradient></defs>']
    o.append(f'<rect width="{w}" height="{body_h}" fill="#2b2b2b"/>')
    # checker outside data window subtle
    iw = min(w*0.68, body_h*0.86*2.39); ih = iw/2.39
    ix, iy = (w-iw)/2, (body_h-ih)/2
    def img(grad, fl, clip):
        return (f'<g clip-path="url(#{clip})"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#1b1a19"/><rect x="{ix}" y="{iy+ih*0.64}" width="{iw}" height="{ih*0.36}" fill="url(#{fl})"/>'
                f'<circle cx="{ix+iw*0.5}" cy="{iy+ih*0.5}" r="{ih*0.33}" fill="url(#{grad})"/><circle cx="{ix+iw*0.44}" cy="{iy+ih*0.38}" r="{ih*0.035}" fill="#fff" opacity=".65"/></g>')
    wx = ix + iw*0.56
    o.append(f'<clipPath id="ca"><rect x="{ix}" y="{iy}" width="{wx-ix}" height="{ih}"/></clipPath><clipPath id="cb"><rect x="{wx}" y="{iy}" width="{ix+iw-wx}" height="{ih}"/></clipPath>')
    o.append(img("ia", "ifl", "ca") + img("ib", "iflb", "cb"))
    o.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="none" stroke="#bbb" stroke-opacity=".5"/>')
    o.append(f'<text x="{ix}" y="{iy-8}" font-size="11" fill="#bdbdbd" font-family="{MONO}">display window 2048×858   data window 0,0 – 2048,858</text>')
    # wipe
    o.append(f'<line x1="{wx}" y1="{iy-30}" x2="{wx}" y2="{iy+ih+30}" stroke="#fff" stroke-width="2"/><circle cx="{wx}" cy="{iy+ih/2}" r="16" fill="rgba(17,18,20,.8)" stroke="#fff" stroke-width="2"/>'
             f'<path d="M{wx-7},{iy+ih/2} l-4,-4 v8z M{wx+7},{iy+ih/2} l4,-4 v8z" fill="#fff"/><circle cx="{wx}" cy="{iy-30}" r="6" fill="#fff"/><text x="{wx+12}" y="{iy-26}" font-size="10.5" fill="#ddd">rotate wipe</text>')
    o.append(f'<g transform="translate({ix+14},{iy+14})"><rect width="196" height="26" rx="6" fill="rgba(17,18,20,.8)"/><rect x="6" y="5" width="16" height="16" rx="4" fill="{C["accent"]}"/><text x="14" y="17" text-anchor="middle" font-size="11" font-weight="800" fill="{C["accentFg"]}">A</text><text x="30" y="17.5" font-size="11.5" fill="#eee">ipr · live · frame 1042</text></g>')
    o.append(f'<g transform="translate({ix+iw-14-226},{iy+14})"><rect width="226" height="26" rx="6" fill="rgba(17,18,20,.8)"/><rect x="6" y="5" width="16" height="16" rx="4" fill="#d8b04a"/><text x="14" y="17" text-anchor="middle" font-size="11" font-weight="800" fill="#1a1503">B</text><text x="30" y="17.5" font-size="11.5" fill="#eee">render_v011 · yesterday 18:40</text></g>')
    # pixel inspector crosshair & card
    px, py = ix+iw*0.47, iy+ih*0.42
    o.append(f'<g stroke="#fff" stroke-width="1.5"><line x1="{px-14}" y1="{py}" x2="{px-4}" y2="{py}"/><line x1="{px+4}" y1="{py}" x2="{px+14}" y2="{py}"/><line x1="{px}" y1="{py-14}" x2="{px}" y2="{py-4}"/><line x1="{px}" y1="{py+4}" x2="{px}" y2="{py+14}"/></g>')
    o.append(f'<rect x="{px-3}" y="{py-3}" width="6" height="6" fill="none" stroke="{C["accent"]}" stroke-width="1.5"/>')
    # pinned samples
    for i, (qx, qy) in enumerate([(ix+iw*0.72, iy+ih*0.30), (ix+iw*0.22, iy+ih*0.80)]):
        o.append(f'<circle cx="{qx}" cy="{qy}" r="9" fill="rgba(17,18,20,.8)" stroke="#fff"/><text x="{qx}" y="{qy+4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">{i+1}</text>')
    # clipped highlight warning zebra on highlight
    o.append(f'<circle cx="{ix+iw*0.44}" cy="{iy+ih*0.38}" r="{ih*0.035}" fill="url(#hatch)"/>')
    sv = svg(w, body_h, "".join(o))
    card = (f'<div class="hud" style="left:{px+22}px;top:{py+40+12}px;flex-direction:column;align-items:stretch;gap:6px;padding:10px 12px;width:300px">'
            f'<div style="display:flex;justify-content:space-between"><span class="mono">x 963  y 361</span><span class="k mono">beauty · linear</span></div>'
            f'<div style="display:grid;grid-template-columns:16px 1fr 1fr 1fr;gap:4px 10px;align-items:center" class="mono">'
            f'<span></span><span class="k">A</span><span class="k">B</span><span class="k">Δ</span>'
            f'<span style="color:#e06666">R</span><span>0.8124</span><span>0.6402</span><span style="color:{C["warning"]}">+0.172</span>'
            f'<span style="color:#6cc06c">G</span><span>0.5310</span><span>0.5288</span><span>+0.002</span>'
            f'<span style="color:#6f9fe8">B</span><span>0.4016</span><span>0.5571</span><span style="color:{C["info"]}">−0.156</span>'
            f'<span class="k">A</span><span>1.0000</span><span>1.0000</span><span>0</span></div>'
            f'<div style="display:flex;gap:8px;align-items:center"><span style="width:44px;height:18px;border-radius:3px;background:#e7c3a9"></span><span style="width:44px;height:18px;border-radius:3px;background:#cfc4c9"></span>'
            f'<span class="k mono">Y 0.594 · HSV 22° .51 .81</span></div>'
            f'<div class="k" style="font-size:11px">Click to pin · Shift-drag for area average</div></div>')
    strip = (f'<div class="istrip">'
             f'<span class="lbl">Ch</span><div class="grp"><div class="seg on">RGBA ▾</div></div>'
             f'<div class="ch" style="background:#5a2626;color:#ff9b9b">R</div><div class="ch" style="background:#264a2a;color:#9fe0a6">G</div><div class="ch" style="background:#25395e;color:#a8c4ff">B</div><div class="ch" style="background:{C["s5"]};color:{C["faded"]}">A</div><div class="ch" style="background:{C["s5"]};color:{C["faded"]}">L</div>'
             f'<span class="lbl">Exposure</span><span class="fld">−0.50</span><div class="sl"><i></i><em></em><b style="left:44%"></b></div>'
             f'<span class="lbl">Gamma</span><span class="fld">1.00</span><div class="sl" style="width:80px"><i></i><em></em><b style="left:50%"></b></div>'
             f'<span class="lbl">Display</span><div class="grp"><div class="seg on">ACES 1.3 · sRGB ▾</div><div class="seg on">Look: shotGrade ▾</div></div>'
             f'<div class="grp"><div class="seg acc">Clip ⚠</div><div class="seg">Soft</div></div>'
             f'<div class="sp"></div><span class="k mono" style="color:{C["faded"]}">2048×858 · half · 1:1 · 42 fps</span></div>')
    html = (f'<div class="vw" style="width:{w}px;height:{h}px">{top_bar("image")}<div style="position:absolute;left:0;top:40px">{sv}</div>{card}{strip}'
            f'<div class="rail" style="top:56px">'
            + "".join(f'<div class="tool{" on" if t=="pipette" else ""}"><svg width="16" height="16">{icon(t,0,0,16,C["accentFg"] if t=="pipette" else C["faded"])}</svg></div>' for t in ["select", "crop", "pipette"]) + '</div>'
            f'<div class="hud" style="right:14px;top:94px;flex-direction:column;align-items:stretch;gap:6px;width:230px"><div class="k" style="font-size:10.5px;letter-spacing:.08em">PINNED SAMPLES</div>'
            f'<div class="mono" style="display:flex;justify-content:space-between"><span>1  1240,515</span><span>0.31 0.29 0.27</span></div><div class="mono" style="display:flex;justify-content:space-between"><span>2  612,668</span><span>0.12 0.10 0.09</span></div>'
            f'<svg width="206" height="54">' + "".join(f'<rect x="{i*4.1}" y="{54-hgt}" width="3.2" height="{hgt}" fill="{c}" opacity=".7"/>' for i, (hgt, c) in enumerate([(max(2, 50*math.exp(-((i-18)/9)**2) + 18*math.exp(-((i-38)/5)**2)), "#a2a6ad") for i in range(50)])) + '</svg>'
            f'<div class="k" style="font-size:10.5px">luminance histogram · A</div></div></div>')
    return html
