import math
from themes import *

W, H = 2560, 1440
MENU_H, TL_H = 32, 48

def root_vars(t):
    c, r, sp = t["c"], t["radius"], t["spacing"]
    v = {f"--{k}": val for k, val in c.items()}
    v.update({f"--node-{k}": val for k, val in t["nodes"].items()})
    v.update({f"--plug-{k}": val for k, val in t["plugs"].items()})
    v.update({"--nodeText": t["nodeText"], "--font": f'"{t["fontUI"]}", sans-serif', "--mono": f'"{t["fontMono"]}", monospace',
              "--fs": f'{t["fontSize"]}px', "--fsS": f'{t["fontSmall"]}px', "--fsH": f'{t["fontHeading"]}px', "--fsM": f'{t["fontMonoSize"]}px',
              "--rR": f'{r["rounded"]}px', "--rW": f'{r["widget"]}px', "--rC": f'{r["control"]}px',
              "--gap": f'{sp["panelGap"]}px', "--tabH": f'{sp["tabHeight"]}px', "--rowH": f'{sp["rowHeight"]}px',
              "--fieldH": f'{sp["fieldHeight"]}px', "--padX": f'{sp["padX"]}px',
              "--tabCase": t["tabCase"], "--tabTrack": t["tabTracking"],
              "--tabFont": f'"{t["fontMono"]}", monospace' if t["tabCase"] == "uppercase" else f'"{t["fontUI"]}", sans-serif',
              "--tabFs": f'{t["fontSmall"]}px' if t["tabCase"] == "uppercase" else f'{t["fontSize"]}px',
              "--line": c["border"] if t["borderStyle"] == "lined" else "transparent",
              "--s3hl": lighten(c["s3"], .05), "--s5hl": lighten(c["s5"], .06), "--s4hl": lighten(c["s4"], .05),
              "--accentSoft": mix(c["s3"], c["accent"], .22), "--hover": lighten(c["s4"], .06),
              "--errorSoft": mix(c["s5"], c["error"], .22), "--readonly": mix(c["s5"], c["s3"], .5)})
    return ":root{" + ";".join(f"{k}:{val}" for k, val in v.items()) + "}"

CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:2560px;height:1440px;overflow:hidden;background:var(--s1);color:var(--fg);font-family:var(--font);font-size:var(--fs);-webkit-font-smoothing:antialiased}
.abs{position:absolute}
.mono{font-family:var(--mono);font-size:var(--fsM)}
.faded{color:var(--fgFaded)}
/* menubar */
#menubar{left:0;top:0;width:2560px;height:32px;background:var(--s0);display:flex;align-items:center;padding:0 10px;gap:2px;border-bottom:1px solid var(--line)}
#menubar .item{padding:0 12px;height:24px;line-height:24px;border-radius:var(--rC);color:var(--fg)}
#menubar .item.open{background:var(--accent);color:var(--accentFg)}
#menubar .title{margin-left:auto;color:var(--fgFaded);font-size:var(--fsS)}
#menubar .title b{color:var(--fg);font-weight:500}
.logo{width:18px;height:18px;margin-right:8px}
/* panes */
.pane{background:var(--s3);border-radius:var(--rR);overflow:hidden;border:1px solid var(--line)}
.tabbar{height:var(--tabH);background:var(--s2);display:flex;align-items:flex-end;padding:0 6px;gap:2px;position:relative}
.tab{height:calc(var(--tabH) - 4px);padding:0 14px;display:flex;align-items:center;color:var(--fgFaded);font-family:var(--tabFont);font-size:var(--tabFs);text-transform:var(--tabCase);letter-spacing:var(--tabTrack);border-radius:var(--rW) var(--rW) 0 0;white-space:nowrap;position:relative}
.tab.sel{background:var(--s3);color:var(--fg)}
.pane.focus .tab.sel::after{content:"";position:absolute;left:0;right:0;top:0;height:2px;background:var(--accent);border-radius:2px}
.tab.hov{background:var(--hover);color:var(--fg)}
.tabbar .layoutbtn{position:absolute;right:8px;top:6px;width:20px;height:18px;opacity:.7}
/* fields */
.field{height:var(--fieldH);background:var(--s5);border-radius:var(--rC);display:flex;align-items:center;padding:0 7px;color:var(--fg);border:1px solid var(--line);font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden}
.field.num{justify-content:flex-end;font-family:var(--mono);font-size:var(--fsM)}
.field.focus{border:1px solid var(--accent);box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 25%,transparent)}
.field.err{border:1px solid var(--error);background:var(--errorSoft)}
.field.anim{background:var(--animated);color:var(--animatedFg)}
.field.ro{background:var(--readonly);color:var(--fgFaded)}
.btn{height:var(--fieldH);background:var(--s5hl);border-radius:var(--rC);display:flex;align-items:center;justify-content:center;padding:0 8px;border:1px solid var(--line);color:var(--fg)}
.btn.hov{background:var(--s6)}
.slider{position:relative;height:var(--fieldH);flex:1;margin-right:8px}
.slider .track{position:absolute;left:0;right:0;top:50%;height:4px;margin-top:-2px;background:var(--s1);border-radius:2px}
.slider .fill{position:absolute;left:0;top:50%;height:4px;margin-top:-2px;background:var(--accent);border-radius:2px;opacity:.85}
.slider .handle{position:absolute;top:50%;width:12px;height:12px;margin:-6px 0 0 -6px;border-radius:50%;background:var(--fg);box-shadow:0 0 0 2px var(--s3)}
.check{width:16px;height:16px;border-radius:var(--rC);background:var(--s5);border:1px solid var(--line);display:flex;align-items:center;justify-content:center}
.check.on{background:var(--accent);border-color:var(--accent)}
.toggle{width:30px;height:16px;border-radius:8px;background:var(--accent);position:relative}
.toggle::after{content:"";position:absolute;right:2px;top:2px;width:12px;height:12px;border-radius:50%;background:var(--accentFg)}
.toggle.off{background:var(--s6)} .toggle.off::after{left:2px;right:auto;background:var(--fgFaded)}
.drop{justify-content:space-between}
.caret{width:0;height:0;border-left:4px solid transparent;border-right:4px solid transparent;border-top:5px solid var(--fgFaded);margin-left:8px}
/* node editor */
.ne-row{display:flex;align-items:center;gap:8px;height:var(--rowH);padding:0 14px}
.ne-label{width:150px;flex:none;color:var(--fgFaded);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ne-label.changed{color:var(--fg)}
.ne-label.changed::before{content:"";display:inline-block;width:5px;height:5px;border-radius:50%;background:var(--accent);margin:0 6px 2px 0}
.section{display:flex;align-items:center;gap:8px;height:30px;padding:0 10px;margin:8px 8px 4px;background:var(--s4);border-radius:var(--rW);color:var(--fg);font-weight:600;font-size:var(--fsH)}
.section.collapsed{color:var(--fgFaded);font-weight:500;margin-top:4px}
.chev{width:0;height:0;border-left:4px solid transparent;border-right:4px solid transparent;border-top:5px solid currentColor}
.collapsed .chev{border-top:4px solid transparent;border-bottom:4px solid transparent;border-left:5px solid currentColor;border-right:0}
.subtabs{display:flex;gap:4px;padding:8px 10px 0;border-bottom:1px solid var(--border);margin:0 0 4px}
.subtab{padding:6px 12px;color:var(--fgFaded);border-radius:var(--rW) var(--rW) 0 0;font-family:var(--tabFont);font-size:var(--tabFs);text-transform:var(--tabCase);letter-spacing:var(--tabTrack)}
.subtab.sel{color:var(--fg);background:var(--s4);box-shadow:inset 0 -2px 0 var(--accent)}
.errmsg{color:var(--error);font-size:var(--fsS);padding-left:172px;height:18px;display:flex;align-items:center;gap:6px}
/* hierarchy */
.hrow{height:var(--rowH);display:flex;align-items:center;padding-left:10px;white-space:nowrap}
.hrow:nth-child(even){background:color-mix(in srgb,var(--s4) 55%,var(--s3))}
.hrow.sel{background:var(--selectionBg);box-shadow:inset 3px 0 0 var(--accent)}
.hrow.hov{background:var(--hover)}
.hrow .tw{width:14px;display:inline-flex;justify-content:center;color:var(--fgFaded);margin-right:4px}
.hdr{height:26px;display:flex;align-items:center;background:var(--s4);color:var(--fgFaded);font-size:var(--fsS);border-bottom:1px solid var(--border)}
/* menu */
.menu{background:var(--s5);border:1px solid var(--s6);border-radius:var(--rW);padding:5px;box-shadow:0 12px 32px rgba(0,0,0,.55);z-index:20}
.mi{height:26px;display:flex;align-items:center;padding:0 10px 0 26px;border-radius:var(--rC);white-space:nowrap}
.mi .sc{margin-left:auto;color:var(--fgFaded);font-family:var(--mono);font-size:var(--fsS);padding-left:24px}
.mi.hl{background:var(--accent);color:var(--accentFg)} .mi.hl .sc{color:var(--accentFg);opacity:.75}
.mi.dis{color:var(--fgDisabled)}
.msep{height:1px;background:var(--s6);margin:4px 6px}
/* timeline */
#timeline{left:0;width:2560px;height:48px;background:var(--s2);display:flex;align-items:center;gap:8px;padding:0 12px;border-top:1px solid var(--line)}
.tb{width:28px;height:24px;border-radius:var(--rC);display:flex;align-items:center;justify-content:center;background:var(--s4)}
.tb.on{background:var(--accent)}
.vtool{width:30px;height:30px;border-radius:var(--rW);display:flex;align-items:center;justify-content:center;margin:4px auto}
.vtool.on{background:var(--accent)}
.toolbar{height:36px;display:flex;align-items:center;gap:6px;padding:0 8px;background:var(--s3);border-bottom:1px solid var(--border)}
.pill{height:22px;padding:0 9px;display:flex;align-items:center;border-radius:var(--rC);background:var(--s4);color:var(--fg);white-space:nowrap;border:1px solid var(--line)}
.pill.on{background:var(--accentSoft);color:var(--fg);box-shadow:inset 0 0 0 1px var(--accent)}
.pill .k{color:var(--fgFaded);margin-right:5px}
"""

def icon(kind, col, s=16):
    p = {
     "select": f'<path d="M4 2 L4 14 L7.5 10.5 L10 15 L12 14 L9.5 9.5 L14 9.5 Z" fill="{col}"/>',
     "move": f'<path d="M8 1 L10.5 4 H9 V7 H12 V5.5 L15 8 L12 10.5 V9 H9 V12 H10.5 L8 15 L5.5 12 H7 V9 H4 V10.5 L1 8 L4 5.5 V7 H7 V4 H5.5 Z" fill="{col}"/>',
     "rotate": f'<path d="M13 8 A5 5 0 1 1 8 3" stroke="{col}" stroke-width="1.8" fill="none"/><path d="M8 0.5 L11 3 L8 5.5 Z" fill="{col}"/>',
     "scale": f'<rect x="2" y="6" width="8" height="8" stroke="{col}" stroke-width="1.6" fill="none"/><path d="M8 2 H14 V8" stroke="{col}" stroke-width="1.6" fill="none"/><path d="M14 2 L9 7" stroke="{col}" stroke-width="1.6"/>',
     "camera": f'<rect x="1.5" y="4.5" width="9" height="7" rx="1.5" stroke="{col}" stroke-width="1.6" fill="none"/><path d="M10.5 7 L14.5 5 V11 L10.5 9 Z" fill="{col}"/>',
     "crop": f'<path d="M4 1 V12 H15 M1 4 H12 V15" stroke="{col}" stroke-width="1.6" fill="none"/>',
     "light": f'<circle cx="8" cy="7" r="3.5" stroke="{col}" stroke-width="1.6" fill="none"/><path d="M6 12.5 H10 M6.5 14.5 H9.5" stroke="{col}" stroke-width="1.5"/>',
     "folder": f'<path d="M1.5 4 H6 L7.5 5.5 H14.5 V13 H1.5 Z" stroke="{col}" stroke-width="1.5" fill="none"/>',
     "eye": f'<path d="M1 8 Q8 1 15 8 Q8 15 1 8 Z" stroke="{col}" stroke-width="1.4" fill="none"/><circle cx="8" cy="8" r="2.2" fill="{col}"/>',
     "menu": f'<path d="M2 4 H14 M2 8 H14 M2 12 H14" stroke="{col}" stroke-width="1.6"/>',
     "play": f'<path d="M4 2 L13 8 L4 14 Z" fill="{col}"/>',
     "back": f'<path d="M12 2 L3 8 L12 14 Z" fill="{col}"/>',
     "start": f'<path d="M3 2 V14" stroke="{col}" stroke-width="2"/><path d="M14 2 L5 8 L14 14 Z" fill="{col}"/>',
     "end": f'<path d="M13 2 V14" stroke="{col}" stroke-width="2"/><path d="M2 2 L11 8 L2 14 Z" fill="{col}"/>',
     "info": f'<circle cx="8" cy="8" r="6.5" stroke="{col}" stroke-width="1.4" fill="none"/><path d="M8 7 V12 M8 4.2 V5.4" stroke="{col}" stroke-width="1.8"/>',
     "lock": f'<rect x="3" y="7" width="10" height="7" rx="1.5" fill="{col}"/><path d="M5 7 V5 A3 3 0 0 1 11 5 V7" stroke="{col}" stroke-width="1.6" fill="none"/>',
     "search": f'<circle cx="7" cy="7" r="4.5" stroke="{col}" stroke-width="1.6" fill="none"/><path d="M10.5 10.5 L14.5 14.5" stroke="{col}" stroke-width="1.8"/>',
     "check": f'<path d="M3 8.5 L6.5 12 L13 4.5" stroke="{col}" stroke-width="2.2" fill="none"/>',
     "warn": f'<path d="M8 1.5 L15 14 H1 Z" fill="{col}"/><path d="M8 6 V10 M8 11.6 V12.8" stroke="#000" stroke-width="1.6"/>',
    }[kind]
    return f'<svg width="{s}" height="{s}" viewBox="0 0 16 16">{p}</svg>'

# ------------------------------------------------------------------ graph editor
def graph_svg(t, w, h):
    c, N, P = t["c"], t["nodes"], t["plugs"]
    fs = t["fontSize"] + 1
    NH = 30
    nodes = {
     "SceneReader": (660, 70, 150, "default"),
     "PxrRectLight": (920, 70, 150, "default"),
     "Camera": (1170, 70, 120, "default"),
     "Expression": (1430, 70, 130, "expression"),
     "Group": (920, 160, 140, "sceneProcessor"),
     "PxrSurface": (590, 268, 150, "shader"),
     "ShaderAssignment": (920, 268, 200, "sceneProcessor"),
     "PathFilter": (1230, 200, 140, "default"),
     "StandardOptions": (920, 370, 180, "globalsProcessor"),
     "RenderManOptions": (920, 450, 190, "globalsProcessor"),
     "Outputs": (920, 530, 140, "globalsProcessor"),
     "Render": (920, 612, 140, "task"),
     "InteractiveRender": (1200, 612, 190, "task"),
     "Spreadsheet": (1430, 160, 140, "spreadsheet"),
    }
    def top(n, dx=0): x, y, ww, _ = nodes[n]; return (x+dx, y)
    def bot(n, dx=0): x, y, ww, _ = nodes[n]; return (x+dx, y+NH)
    def left(n): x, y, ww, _ = nodes[n]; return (x-ww/2, y+NH/2)
    def right(n): x, y, ww, _ = nodes[n]; return (x+ww/2, y+NH/2)
    out = []
    out.append(f'<rect width="{w}" height="{h}" fill="{c["graphBg"]}"/>')
    # backdrop
    out.append(f'<rect x="490" y="226" width="580" height="90" rx="{t["radius"]["node"]}" fill="{N["backdrop"]}" stroke="{lighten(N["backdrop"], .08)}"/>')
    out.append(f'<text x="504" y="245" font-size="{t["fontSmall"]}" fill="{c["fgFaded"]}" font-weight="600" letter-spacing="0.06em">LOOKDEV  ·  creature skin</text>')
    def curve(a, b, ta, tb, col, width=1.6, dash=None, glow=False):
        d = max(28, abs(b[1]-a[1])*0.5, abs(b[0]-a[0])*0.35)
        c1 = (a[0]+ta[0]*d, a[1]+ta[1]*d); c2 = (b[0]-tb[0]*d, b[1]-tb[1]*d)
        path = f'M{a[0]},{a[1]} C{c1[0]},{c1[1]} {c2[0]},{c2[1]} {b[0]},{b[1]}'
        s = ""
        if glow: s += f'<path d="{path}" stroke="{c["accent"]}" stroke-opacity=".28" stroke-width="{width+6}" fill="none" stroke-linecap="round"/>'
        s += f'<path d="{path}" stroke="{col}" stroke-width="{width}" fill="none" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>'
        out.append(s)
    D, R = (0, 1), (1, 0)
    sc = P["scene"]
    curve(bot("SceneReader"), top("Group", -40), D, D, sc)
    curve(bot("PxrRectLight"), top("Group"), D, D, sc)
    curve(bot("Camera"), top("Group", 40), D, D, sc)
    curve(bot("Group"), top("ShaderAssignment"), D, D, sc)
    curve(right("PxrSurface"), left("ShaderAssignment"), R, R, P["shader"], 1.8)
    curve(bot("PathFilter"), right("ShaderAssignment"), D, (-1, 0), P["filter"], 1.8)
    curve(bot("ShaderAssignment"), top("StandardOptions"), D, D, sc)
    curve(bot("StandardOptions"), top("RenderManOptions"), D, D, sc)
    curve(bot("RenderManOptions"), top("Outputs"), D, D, sc)
    curve(bot("Outputs"), top("Render"), D, D, sc)
    curve(bot("Outputs"), top("InteractiveRender"), D, D, c["accent"], 2.6, glow=True)  # selected wire
    # auxiliary (expression / spreadsheet) connections: dashed
    aux = standard_style(t)["AuxiliaryConnectionColor"]
    curve(left("Expression"), right("PxrRectLight"), (-1, 0), (-1, 0), aux, 1.4, dash="5 5")
    curve(left("Spreadsheet"), (1300, 200+15), (-1, 0), (-1, 0), aux, 1.4, dash="5 5")
    # nodes
    rn = t["radius"]["node"]
    for name, (x, y, ww, kind) in nodes.items():
        fill = N[kind]; x0 = x-ww/2
        if name == "ShaderAssignment":  # selected: accent ring (proposal)
            out.append(f'<rect x="{x0-4}" y="{y-4}" width="{ww+8}" height="{NH+8}" rx="{rn+3}" fill="none" stroke="{c["accent"]}" stroke-width="2.5"/>')
            fill = lighten(fill, .10)
        if name == "PxrRectLight":  # focus node
            out.append(f'<rect x="{x0-6}" y="{y-6}" width="{ww+12}" height="{NH+12}" rx="{rn+5}" fill="none" stroke="{c["focus"]}" stroke-width="1.3" stroke-dasharray="7 4" opacity=".9"/>')
        stroke = lighten(fill, .22) if name == "PathFilter" else darken(fill, .35)
        sw = 1.6 if name == "PathFilter" else 1
        out.append(f'<rect x="{x0}" y="{y}" width="{ww}" height="{NH}" rx="{rn}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        out.append(f'<rect x="{x0+1}" y="{y+1}" width="{ww-2}" height="1" fill="#ffffff" opacity=".07"/>')
        out.append(f'<text x="{x}" y="{y+NH/2+fs*0.36}" text-anchor="middle" font-size="{fs}" font-weight="500" fill="{t["nodeText"]}">{name}</text>')
    def nod(p, col): out.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="{t["radius"]["nodule"]}" fill="{col}" stroke="{darken(col, .45)}" stroke-width="1.2"/>')
    for n in ["SceneReader", "PxrRectLight", "Camera", "Group", "ShaderAssignment", "StandardOptions", "RenderManOptions", "Outputs"]:
        nod(bot(n), sc)
    for dx in (-40, 0, 40): nod(top("Group", dx), sc)
    nod(top("Group", 80), mix(sc, c["graphBg"], .55))
    for n in ["ShaderAssignment", "StandardOptions", "RenderManOptions", "Outputs", "Render", "InteractiveRender"]:
        nod(top(n), sc)
    nod(left("ShaderAssignment"), P["shader"]); nod(right("PxrSurface"), P["shader"])
    nod(right("ShaderAssignment"), P["filter"]); nod(bot("PathFilter"), P["filter"])
    nod(top("Render", -60), P["task"]); nod(bot("Render"), P["task"])
    nod(top("InteractiveRender", -85), mix(P["task"], c["graphBg"], .5))
    # error badge on Outputs
    x, y, ww, _ = nodes["Outputs"]
    out.append(f'<circle cx="{x+ww/2}" cy="{y}" r="9" fill="{c["error"]}" stroke="{c["graphBg"]}" stroke-width="2"/><text x="{x+ww/2}" y="{y+4.5}" text-anchor="middle" font-size="13" font-weight="800" fill="#1a0000">!</text>')
    # tooltip for error
    out.append(f'<g transform="translate({x+ww/2+16},{y-14})"><rect width="300" height="28" rx="{t["radius"]["widget"]}" fill="{c["fg"]}"/><text x="10" y="18" font-size="{t["fontSmall"]}" fill="{c["s0"]}">Outputs.beauty: unknown driver "it_preview"</text></g>')
    # breadcrumb / overlay
    out.append(f'<g transform="translate(14,14)"><rect width="170" height="24" rx="{t["radius"]["control"]}" fill="{c["s4"]}" opacity=".92"/><text x="10" y="16.5" font-size="{t["fontSmall"]}" fill="{c["fgFaded"]}">lookdev_creature  ›  <tspan fill="{c["fg"]}">root</tspan></text></g>')
    return f'<svg width="{w}" height="{h}" style="font-family:{t["fontUI"]}">' + "".join(out) + "</svg>"

# ------------------------------------------------------------------ viewer
def viewer_svg(t, w, h):
    c = t["c"]
    out = [f'<rect width="{w}" height="{h}" fill="{c["viewerBg"]}"/>']
    out.append('<defs><radialGradient id="ball" cx="38%" cy="32%" r="70%"><stop offset="0" stop-color="#d9c2b0"/><stop offset=".45" stop-color="#9a7a68"/><stop offset="1" stop-color="#2a201b"/></radialGradient>'
               '<radialGradient id="ball2" cx="40%" cy="30%" r="75%"><stop offset="0" stop-color="#c8c8c8"/><stop offset="1" stop-color="#3a3a3a"/></radialGradient>'
               '<linearGradient id="cubeT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a8a8a"/><stop offset="1" stop-color="#6c6c6c"/></linearGradient>'
               '<radialGradient id="shadow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient></defs>')
    # perspective grid
    cx, hor = w*0.5, h*0.36
    def proj(X, Z):
        cz = Z + 14.0; f = 520
        return (cx + X*f/cz, hor + 4.2*f/cz)
    for i in range(-10, 11):
        a, b = proj(i, -6), proj(i, 12)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#4a4a4a" stroke-width="{1.4 if i == 0 else 1}"/>')
    for j in range(-6, 13):
        a, b = proj(-10, j), proj(10, j)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#4a4a4a" stroke-width="{1.4 if j == 0 else 1}"/>')
    # interactive render crop region (rendered pixels)
    rx, ry, rw, rh = w*0.30, h*0.16, w*0.42, h*0.66
    out.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="#2b2b2b"/>')
    # rendered content: sphere + floor gradient inside crop
    out.append(f'<clipPath id="crop"><rect x="{rx}" y="{ry}" width="{rw}" height="{rh}"/></clipPath><g clip-path="url(#crop)">'
               f'<rect x="{rx}" y="{ry+rh*0.62}" width="{rw}" height="{rh*0.38}" fill="#3a3632"/>'
               f'<ellipse cx="{rx+rw*0.5}" cy="{ry+rh*0.80}" rx="{rw*0.26}" ry="{rh*0.06}" fill="url(#shadow)"/>'
               f'<circle cx="{rx+rw*0.5}" cy="{ry+rh*0.48}" r="{rh*0.30}" fill="url(#ball)"/>'
               f'<circle cx="{rx+rw*0.42}" cy="{ry+rh*0.37}" r="{rh*0.035}" fill="#fff" opacity=".55"/>'
               # bucket being rendered
               f'<rect x="{rx+rw*0.62}" y="{ry+rh*0.70}" width="64" height="64" fill="none" stroke="#ffffff" stroke-opacity=".35"/></g>')
    out.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="none" stroke="{c["fgFaded"]}" stroke-dasharray="6 4" stroke-width="1"/>')
    # selected object outline + bbox corners (body)
    scx, scy, sr = rx+rw*0.5, ry+rh*0.48, rh*0.30
    out.append(f'<circle cx="{scx}" cy="{scy}" r="{sr+1.5}" fill="none" stroke="{c["accent"]}" stroke-width="2"/>')
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = scx+sx*(sr+12), scy+sy*(sr+12)
            out.append(f'<path d="M{x0},{y0-sy*16} L{x0},{y0} L{x0-sx*16},{y0}" stroke="{c["accent"]}" stroke-width="2" fill="none"/>')
    # cube outside crop (GL preview)
    bx, by = w*0.16, h*0.50
    out.append(f'<path d="M{bx},{by} l70,-26 l70,26 l-70,26 Z" fill="url(#cubeT)"/><path d="M{bx},{by} l70,26 v78 l-70,-26 Z" fill="#585858"/><path d="M{bx+140},{by} l-70,26 v78 l70,-26 Z" fill="#474747"/>')
    # rect light gizmo (GL)
    lx, ly = w*0.80, h*0.22
    out.append(f'<g stroke="{c["fg"]}" stroke-width="1.5" fill="none" opacity=".85"><path d="M{lx},{ly} l110,-20 l10,90 l-110,20 Z"/><path d="M{lx+60},{ly+35} l-70,60" stroke-dasharray="4 4"/><path d="M{lx-10},{ly+95} l14,-4 l-6,12 Z" fill="{c["fg"]}"/></g>')
    out.append(f'<text x="{lx+10}" y="{ly-30}" font-size="{t["fontSmall"]}" fill="{c["fg"]}" opacity=".8">keyLight</text>')
    # gnomon
    gx, gy = 46, h-46
    out.append(f'<line x1="{gx}" y1="{gy}" x2="{gx+30}" y2="{gy+8}" stroke="#d24a4a" stroke-width="2.5"/><line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy-32}" stroke="#4fae4f" stroke-width="2.5"/><line x1="{gx}" y1="{gy}" x2="{gx-18}" y2="{gy+16}" stroke="#4a7bd2" stroke-width="2.5"/>')
    out.append(f'<text x="{gx+34}" y="{gy+14}" font-size="11" fill="#d24a4a">x</text><text x="{gx-4}" y="{gy-36}" font-size="11" fill="#4fae4f">y</text><text x="{gx-30}" y="{gy+28}" font-size="11" fill="#4a7bd2">z</text>')
    return f'<svg width="{w}" height="{h}" style="font-family:{t["fontUI"]};position:absolute;left:0;top:0">' + "".join(out) + "</svg>"

def extra_css(t):
    if t["id"] == "gaffer-tape":
        return ".pane.focus .tab.sel::after{top:auto;bottom:0;height:3px;border-radius:0}.subtab.sel{box-shadow:inset 0 -3px 0 var(--accent)}"
    if t["id"] == "glacier":
        return ".tab.sel{box-shadow:inset 1px 0 0 var(--border),inset -1px 0 0 var(--border)}"
    return ""

def tabs(names, sel=0, hov=None):
    s = '<div class="tabbar">'
    for i, n in enumerate(names):
        s += f'<div class="tab{" sel" if i == sel else ""}{" hov" if i == hov else ""}">{n}</div>'
    return s + '<div class="layoutbtn">' + icon("menu", "currentColor", 16) + '</div></div>'

def slider(frac):
    return f'<div class="slider"><div class="track"></div><div class="fill" style="width:{frac*100:.1f}%"></div><div class="handle" style="left:{frac*100:.1f}%"></div></div>'

def build_html(t):
    c = t["c"]
    gap = t["spacing"]["panelGap"]
    mainTop, mainH = MENU_H + gap, H - MENU_H - TL_H - 2*gap
    leftW = 1784 - gap
    rightX, rightW = 1784 + gap, W - 1784 - 2*gap
    viewH = 650; graphY = mainTop + viewH + gap; graphH = mainH - viewH - gap
    neH = 760; hiY = mainTop + neH + gap; hiH = mainH - neH - gap
    tabH = t["spacing"]["tabHeight"]
    vt = 44
    vw, vh = leftW - vt - 2, viewH - tabH - 36 - 2
    gw, gh = leftW - 2, graphH - tabH - 2
    fg, ff = c["fg"], c["fgFaded"]

    viewer = f'''
    <div class="pane abs" style="left:{gap}px;top:{mainTop}px;width:{leftW-gap}px;height:{viewH}px">
      {tabs(["Viewer", "UV Inspector", "Local Jobs"])}
      <div class="toolbar">
        <div class="pill"><span class="k">Camera</span>persp<span class="caret"></span></div>
        <div class="pill"><span class="k">Display</span>Solid<span class="caret"></span></div>
        <div class="pill on"><span class="k">Renderer</span>RenderMan<span class="caret"></span></div>
        <div class="pill">Expansion<span class="caret"></span></div>
        <div class="pill">Selection Mask<span class="caret"></span></div>
        <div style="margin-left:auto"></div>
        <div class="pill">Grid</div><div class="pill">Gnomon</div>
        <div class="pill"><span class="k">Inspect</span>beauty<span class="caret"></span></div>
        <div class="pill mono">1 : 1</div>
      </div>
      <div class="abs" style="left:0;top:{tabH+36}px;width:{vt}px;bottom:0;background:var(--s3);border-right:1px solid var(--border);padding-top:6px">
        <div class="vtool on">{icon("select", c["accentFg"])}</div><div class="vtool">{icon("move", ff)}</div>
        <div class="vtool">{icon("rotate", ff)}</div><div class="vtool">{icon("scale", ff)}</div>
        <div class="vtool">{icon("camera", ff)}</div><div class="vtool">{icon("crop", ff)}</div><div class="vtool">{icon("light", ff)}</div>
      </div>
      <div class="abs" style="left:{vt}px;top:{tabH+36}px;width:{vw}px;height:{vh}px;overflow:hidden">
        {viewer_svg(t, vw, vh)}
        <div class="abs pill" style="right:14px;bottom:14px;background:var(--s2);gap:8px"><span style="width:8px;height:8px;border-radius:50%;background:var(--success)"></span>RenderMan XPU · rendering <span class="mono" style="color:var(--fg)">34%</span> · 00:12</div>
        <div class="abs" style="left:14px;top:12px;color:{ff};font-size:var(--fsS)">/group/assets/character/body</div>
      </div>
    </div>'''

    graph = f'''
    <div class="pane abs focus" style="left:{gap}px;top:{graphY}px;width:{leftW-gap}px;height:{graphH}px">
      {tabs(["Graph Editor", "Light Editor", "Render Pass Editor", "Attribute Editor", "Animation Editor", "Primitive Inspector", "Light Linking Editor"], 0, 1)}
      <div style="position:relative;width:{gw}px;height:{gh}px;overflow:hidden">{graph_svg(t, gw, gh)}</div>
    </div>'''

    def row(label, widget, changed=False):
        return f'<div class="ne-row"><div class="ne-label{" changed" if changed else ""}">{label}</div>{widget}</div>'
    num = lambda v, cls="": f'<div class="field num {cls}" style="width:84px;flex:none">{v}</div>'
    ne = f'''
    <div class="pane abs" style="left:{rightX}px;top:{mainTop}px;width:{rightW}px;height:{neH}px">
      {tabs(["Node Editor", "Scene Inspector", "Set Editor"])}
      <div style="display:flex;align-items:center;gap:8px;padding:10px 12px;background:var(--s4);border-bottom:1px solid var(--border)">
        <div style="width:10px;height:22px;border-radius:2px;background:var(--node-default)"></div>
        <div class="field" style="flex:1;height:26px;font-size:var(--fsH);font-weight:600">keyLight</div>
        <div class="faded" style="font-size:var(--fsS)">RenderManLight · PxrRectLight</div>
        <div class="btn" style="width:26px;padding:0">{icon("lock", ff, 14)}</div>
        <div class="btn" style="width:26px;padding:0">{icon("info", ff, 14)}</div>
      </div>
      <div style="padding-top:6px">
        {row("Name", '<div class="field" style="flex:1">keyLight</div>')}
        {row("Sets", '<div class="field focus" style="flex:1">lights key<span style="display:inline-block;width:1px;height:14px;background:var(--fg);margin-left:1px"></span></div>')}
      </div>
      <div class="subtabs"><div class="subtab sel">Parameters</div><div class="subtab">Transform</div><div class="subtab">Visualisation</div><div class="subtab">Node</div></div>
      <div class="section"><span class="chev"></span>Light</div>
      {row("Intensity", num("1.000") + slider(0.10))}
      {row("Exposure", num("3.500", "anim") + slider(0.62), True)}
      {row("Color", f'<div style="width:40px;height:var(--fieldH);border-radius:var(--rC);background:#ffebd6;border:1px solid var(--s6);flex:none"></div>' + num("1.000") + num("0.920") + num("0.840"), True)}
      {row("Enable Temperature", f'<div class="check on">{icon("check", c["accentFg"], 12)}</div>', True)}
      {row("Temperature", num("6500") + slider(0.55))}
      {row("Light Group", '<div class="field drop" style="width:180px;flex:none">key<span class="caret"></span></div>')}
      {row("Light Color Map", f'<div class="field err" style="flex:1">/assets/hdri/softbox_v03.tex</div><div class="btn hov" style="width:30px;padding:0">{icon("folder", fg, 14)}</div>')}
      <div class="errmsg">{icon("warn", c["error"], 12)}File not found on disk</div>
      <div class="section"><span class="chev"></span>Refine</div>
      {row("Diffuse", num("1.000") + slider(1.0))}
      {row("Specular", num("0.750") + slider(0.75), True)}
      {row("Visible to Camera", '<div class="toggle"></div>')}
      {row("Mute", '<div class="toggle off"></div>')}
      {row("Notes", '<div class="field ro" style="flex:1">key from frame-left, 45° up (read-only, promoted)</div>')}
      <div class="section collapsed"><span class="chev"></span>Shaping</div>
      <div class="section collapsed"><span class="chev"></span>Light Filters</div>
      <div class="section collapsed"><span class="chev"></span>Advanced</div>
    </div>'''

    rows = [
     (0, "▾", "/", ""), (1, "▾", "group", ""), (2, "▾", "assets", ""), (3, "▾", "character", ""),
     (4, "", "body", "sel"), (4, "", "eyes", ""), (4, "", "teeth", "hov"), (4, "", "fur_guides", ""),
     (3, "▸", "props", ""), (2, "▾", "lights", ""), (3, "", "keyLight", ""), (3, "", "rimLight", ""),
     (3, "", "fillLight", ""), (3, "", "domeLight", ""), (2, "▾", "cameras", ""), (3, "", "shotCam", ""),
     (2, "▸", "set", ""),
    ]
    hr = "".join(
        f'<div class="hrow {cls}"><span style="width:{lvl*16}px;flex:none"></span><span class="tw">{tw}</span>'
        f'<span style="flex:1;{"color:var(--fg);font-weight:600" if cls == "sel" else ""}">{name}</span>'
        f'<span style="width:60px;display:flex;justify-content:center;opacity:{1 if name not in ("fur_guides",) else .35}">{icon("eye", ff, 14)}</span>'
        f'<span style="width:110px;color:var(--fgFaded);font-size:var(--fsS)">{"lights" if lvl == 3 and "Light" in name else ("cameras" if name == "shotCam" else "")}</span></div>'
        for lvl, tw, name, cls in rows)
    hi = f'''
    <div class="pane abs" style="left:{rightX}px;top:{hiY}px;width:{rightW}px;height:{hiH}px">
      {tabs(["Hierarchy View", "Image Inspector", "Python Editor"])}
      <div class="toolbar"><div class="field" style="flex:1;gap:6px;color:var(--fgFaded)">{icon("search", ff, 13)} Filter (e.g. */body*)</div><div class="pill">Set Filter<span class="caret"></span></div><div class="pill on">Selection ↔ Expand</div></div>
      <div class="hdr"><span style="flex:1;padding-left:12px">Name</span><span style="width:60px;text-align:center">Visible</span><span style="width:110px">Sets</span></div>
      <div>{hr}</div>
    </div>'''

    # timeline
    ticks = ""
    tlx0, tlw = 470, 1700
    for f in range(1, 101):
        x = tlx0 + (f-1)/99*tlw
        hgt = 12 if f % 10 == 0 or f == 1 else 6
        ticks += f'<div class="abs" style="left:{x:.1f}px;bottom:14px;width:1px;height:{hgt}px;background:var(--fgFaded);opacity:{.8 if hgt == 12 else .35}"></div>'
        if f % 10 == 0 or f == 1:
            ticks += f'<div class="abs mono" style="left:{x-15:.1f}px;width:30px;text-align:center;top:2px;font-size:10px;color:var(--fgFaded)">{f}</div>'
    for f in (12, 24, 36, 61, 80):
        x = tlx0 + (f-1)/99*tlw
        ticks += f'<div class="abs" style="left:{x-4:.1f}px;bottom:12px;width:8px;height:8px;transform:rotate(45deg);background:var(--success);opacity:.9"></div>'
    px = tlx0 + 41/99*tlw
    ticks += f'<div class="abs" style="left:{px-1:.1f}px;top:0;width:3px;bottom:6px;background:var(--playhead)"></div><div class="abs mono" style="left:{px+6:.1f}px;top:1px;font-size:11px;color:var(--playhead);font-weight:700">42</div>'
    tl = f'''
    <div id="timeline" class="abs" style="top:{H-TL_H}px">
      <div class="faded" style="font-size:var(--fsS)">Start</div><div class="field num" style="width:56px">1</div>
      <div style="width:8px"></div>
      <div class="tb">{icon("start", ff, 12)}</div><div class="tb">{icon("back", ff, 12)}</div><div class="tb on">{icon("play", c["accentFg"], 12)}</div><div class="tb">{icon("end", ff, 12)}</div>
      <div style="width:8px"></div>
      <div class="faded" style="font-size:var(--fsS)">Frame</div><div class="field num focus" style="width:64px">42</div>
      <div class="abs" style="left:{tlx0-10}px;width:{tlw+20}px;top:6px;height:36px;background:var(--s1);border-radius:var(--rC)"></div>
      <div class="abs" style="left:0;top:4px;width:2560px;height:40px">{ticks}</div>
      <div style="margin-left:auto"></div>
      <div class="faded" style="font-size:var(--fsS)">End</div><div class="field num" style="width:56px">100</div>
      <div class="pill mono">24 fps</div>
    </div>'''

    menu_items = [("Undo", "Ctrl+Z", ""), ("Redo", "Ctrl+Shift+Z", ""), None, ("Cut", "Ctrl+X", ""), ("Copy", "Ctrl+C", ""),
                  ("Paste", "Ctrl+V", ""), ("Delete", "Backspace", ""), None, ("Find…", "Ctrl+F", ""), ("Arrange", "Ctrl+L", ""),
                  None, ("Select All", "Ctrl+A", ""), ("Select None", "Ctrl+Shift+A", ""), ("Select Connected  ▸", "", "hl"),
                  ("Select Upstream", "", "dis"), None, ("Bookmarks  ▸", "", "")]
    mh = "".join('<div class="msep"></div>' if m is None else f'<div class="mi {m[2]}">{m[0]}<span class="sc">{m[1]}</span></div>' for m in menu_items)
    menu = f'<div class="menu abs" style="left:118px;top:31px;width:300px">{mh}</div>'
    logo = f'<svg class="logo" viewBox="0 0 18 18"><circle cx="9" cy="9" r="7.5" fill="none" stroke="{c["accent"]}" stroke-width="2"/><circle cx="9" cy="9" r="3" fill="{c["accent"]}"/></svg>'
    menubar = f'''<div id="menubar" class="abs">{logo}<div class="item">Gaffer</div><div class="item open">Edit</div><div class="item">File</div><div class="item">Layout</div><div class="item">Help</div>
      <div class="title"><b>lookdev_creature_v012.gfr</b>  —  /projects/creatures/scripts   ·   Gaffer 1.6 · theme: {t["name"]}</div></div>'''
    # NB: Gaffer's real order is Gaffer, File, Edit, Layout, Help - fix order
    menubar = menubar.replace('<div class="item open">Edit</div><div class="item">File</div>', '<div class="item">File</div><div class="item open">Edit</div>')
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{root_vars(t)}{CSS}{extra_css(t)}</style></head><body>{menubar}{viewer}{graph}{ne}{hi}{tl}{menu}</body></html>'
