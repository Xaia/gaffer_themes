"""Shared drawing kit for the Gaffer v3 "calm" Graph Editor / Viewer redesign (Graphite neutrals, one accent)."""
import math, os

C = dict(s0="#111214", s1="#17181a", s2="#1c1d20", s3="#222326", s4="#292a2e", s5="#313337", s6="#4a4d53",
         border="#2e3034", fg="#e4e6e9", faded="#a2a6ad", dis="#6b6f76", accent="#5aa2f0", accentFg="#0b1220",
         sel="#24476e", error="#f2605a", warning="#e9a23b", info="#a2a6ad", success="#a2a6ad",
         graph="#1b1c1f", viewer="#383838", playhead="#f0c43c",
         body="#2a2b2e", bodyHi="#303236", edge="#3b3d42", grid="#222428")
# v3: ONE chromatic accent (azure), error red, warning amber. Everything else neutral.
# Category = icon SHAPE first. Optional muted tint (30-40% sat, ~62% L) is a user pref, off in the hero.
TINT = False            # graphEditor:categoryTint
GLYPH = "#b3b8c0"       # neutral glyph colour
def _hsl(h, s_, l):
    import colorsys
    r, g, b = colorsys.hls_to_rgb(h/360, l, s_); return "#%02x%02x%02x" % (round(r*255), round(g*255), round(b*255))
CAT = dict(source=_hsl(215, .34, .64), scene=_hsl(285, .30, .64), look=_hsl(172, .32, .60), filter=_hsl(38, .36, .62),
           globals=_hsl(125, .30, .60), task=_hsl(8, .34, .64), util=_hsl(58, .32, .60), expr=_hsl(255, .32, .66),
           box=_hsl(220, .06, .62))
CAT["xform"] = CAT["scene"]; CAT["dot"] = CAT["box"]
# plug types -> wire colour, width, dash, port shape. Hue never encodes type; weight + port shape do.
WIRE = "#656a72"; WIRE_UP = "#aab0b9"
PLUG = dict(scene=(WIRE, 2.2, None, "capsule"), filter=(WIRE, 1.3, None, "diamond"), shader=(WIRE, 1.8, None, "ring"),
            task=(WIRE, 1.8, "7 5", "capsule-hollow"), float=(WIRE, 1.2, None, "dot"), color=(WIRE, 1.2, None, "dot"),
            string=(WIRE, 1.2, None, "dot"), bool=(WIRE, 1.2, None, "dot"), int=(WIRE, 1.2, None, "dot"),
            aux=("#53575e", 1.0, None, "dot"))
PORT = "#8f959e"
FONT = "Inter"; MONO = "JetBrains Mono"

def mix(a, b, t):
    a = [int(a[i:i+2], 16) for i in (1, 3, 5)]; b = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i]-a[i])*t) for i in range(3))

# ------------------------------------------------------------------ icons (16x16, stroke-based, white)
ICON = {
 "file": '<path d="M4 1.5h5.5L13 5v9.5H4z M9.5 1.5V5H13" fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>',
 "light": '<circle cx="8" cy="6.5" r="4" fill="none" stroke="{c}" stroke-width="1.5"/><path d="M6 12.5h4M6.6 14.6h2.8" stroke="{c}" stroke-width="1.5"/>',
 "camera": '<rect x="1.5" y="4.5" width="9" height="7.5" rx="1.5" fill="none" stroke="{c}" stroke-width="1.5"/><path d="M10.5 7l4-2v6.5l-4-2z" fill="{c}"/>',
 "group": '<rect x="2" y="2" width="8" height="8" rx="1.5" fill="none" stroke="{c}" stroke-width="1.5"/><rect x="6" y="6" width="8" height="8" rx="1.5" fill="{c}" fill-opacity=".35" stroke="{c}" stroke-width="1.5"/>',
 "brush": '<path d="M13.5 2.5l-6 6" stroke="{c}" stroke-width="2" stroke-linecap="round"/><path d="M7 9c-2 0-3 1.2-3 2.6 0 1-.8 1.6-2 1.9 2.6 1.3 6 .8 6.4-2.2z" fill="{c}"/>',
 "funnel": '<path d="M2 3h12l-4.6 5.4V13l-2.8 1.5V8.4z" fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>',
 "sliders": '<path d="M3 2v12M8 2v12M13 2v12" stroke="{c}" stroke-width="1.3"/><rect x="1.5" y="8" width="3" height="3" rx=".8" fill="{c}"/><rect x="6.5" y="4" width="3" height="3" rx=".8" fill="{c}"/><rect x="11.5" y="10" width="3" height="3" rx=".8" fill="{c}"/>',
 "monitor": '<rect x="1.5" y="2.5" width="13" height="9" rx="1.5" fill="none" stroke="{c}" stroke-width="1.5"/><path d="M5.5 14.5h5M8 11.5v3" stroke="{c}" stroke-width="1.5"/>',
 "render": '<path d="M4 2.5l9 5.5-9 5.5z" fill="{c}"/>',
 "ipr": '<circle cx="8" cy="8" r="6" fill="none" stroke="{c}" stroke-width="1.5"/><path d="M6.5 5.2l4.3 2.8-4.3 2.8z" fill="{c}"/>',
 "fx": '<text x="8" y="12.5" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-weight="700" font-size="13" fill="{c}">ƒ</text>',
 "grid": '<rect x="2" y="2.5" width="12" height="11" rx="1.2" fill="none" stroke="{c}" stroke-width="1.4"/><path d="M2 6.2h12M2 9.8h12M6 2.5v11" stroke="{c}" stroke-width="1.2"/>',
 "box": '<path d="M8 1.5l6 3v7l-6 3-6-3v-7z M2 4.5l6 3 6-3 M8 7.5v7" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/>',
 "shader": '<circle cx="8" cy="8" r="6" fill="none" stroke="{c}" stroke-width="1.5"/><path d="M4.3 6.2a4.2 4.2 0 0 1 4.4-2.6" stroke="{c}" stroke-width="1.6" fill="none"/>',
 "xform": '<path d="M8 1.5v13M1.5 8h13" stroke="{c}" stroke-width="1.4"/><path d="M8 1l2 2.6H6zM8 15l2-2.6H6zM1 8l2.6-2v4zM15 8l-2.6-2v4z" fill="{c}"/>',
 "attr": '<path d="M2.5 4h11M2.5 8h11M2.5 12h7" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>',
 "ctx": '<text x="8" y="12" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="10.5" fill="{c}">{}</text>',
 "prune": '<path d="M3 3l10 10M13 3L3 13" stroke="{c}" stroke-width="1.6"/>',
 "eye": '<path d="M1 8q7-7 14 0-7 7-14 0z" fill="none" stroke="{c}" stroke-width="1.4"/><circle cx="8" cy="8" r="2.3" fill="{c}"/>',
 "pencil": '<path d="M3 13l1-3.5 7-7 2.5 2.5-7 7z" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/>',
 "lock": '<rect x="3.5" y="7" width="9" height="7" rx="1.4" fill="{c}"/><path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" stroke="{c}" stroke-width="1.5" fill="none"/>',
 "link": '<path d="M6.5 9.5l3-3M5 7.5L3.6 8.9a2.3 2.3 0 0 0 3.3 3.3L8.3 10.8M11 8.5l1.4-1.4a2.3 2.3 0 0 0-3.3-3.3L7.7 5.2" stroke="{c}" stroke-width="1.5" fill="none" stroke-linecap="round"/>',
 "search": '<circle cx="7" cy="7" r="4.5" fill="none" stroke="{c}" stroke-width="1.6"/><path d="M10.4 10.4l4 4" stroke="{c}" stroke-width="1.8"/>',
 "dot": '<circle cx="8" cy="8" r="3.5" fill="{c}"/>',
 "pass": '<path d="M2 8h12" stroke="{c}" stroke-width="1.5" stroke-dasharray="2.5 2"/>',
 "home": '<path d="M2 8l6-5.5L14 8M4 7v6.5h8V7" fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>',
 "play": '<path d="M4 2.5l9 5.5-9 5.5z" fill="{c}"/>', "pause": '<path d="M4 3h3v10H4zM9 3h3v10H9z" fill="{c}"/>',
 "stop": '<rect x="3.5" y="3.5" width="9" height="9" rx="1" fill="{c}"/>',
 "select": '<path d="M4 2v12l3.4-3.4 2.4 4.4 2-1-2.4-4.4H14z" fill="{c}"/>',
 "move": '<path d="M8 1l2.4 3H9v3h3V5.6L15 8l-3 2.4V9H9v3h1.4L8 15l-2.4-3H7V9H4v1.4L1 8l3-2.4V7h3V4H5.6z" fill="{c}"/>',
 "rotate": '<path d="M13 8a5 5 0 1 1-5-5" stroke="{c}" stroke-width="1.7" fill="none"/><path d="M8 .5L11 3 8 5.5z" fill="{c}"/>',
 "scale": '<rect x="2" y="6" width="8" height="8" stroke="{c}" stroke-width="1.5" fill="none"/><path d="M8 2h6v6M14 2L9 7" stroke="{c}" stroke-width="1.5" fill="none"/>',
 "crop": '<path d="M4 1v11h11M1 4h11v11" stroke="{c}" stroke-width="1.5" fill="none"/>',
 "bulbtool": '<circle cx="8" cy="6.5" r="3.8" stroke="{c}" stroke-width="1.5" fill="none"/><path d="M6 12.5h4M6.6 14.6h2.8" stroke="{c}" stroke-width="1.4"/>',
 "target": '<circle cx="8" cy="8" r="5.5" stroke="{c}" stroke-width="1.4" fill="none"/><circle cx="8" cy="8" r="1.8" fill="{c}"/>',
 "pipette": '<path d="M10 2.5l3.5 3.5-1.6 1.6-3.5-3.5z" fill="{c}"/><path d="M8.8 5.3L3 11.1V13h1.9l5.8-5.8" stroke="{c}" stroke-width="1.4" fill="none"/>',
 "layers": '<path d="M8 2l6 3-6 3-6-3z" fill="{c}"/><path d="M2 8l6 3 6-3M2 11l6 3 6-3" stroke="{c}" stroke-width="1.3" fill="none"/>',
 "chev": '<path d="M5 3l5 5-5 5" stroke="{c}" stroke-width="1.7" fill="none"/>',
 "plus": '<path d="M8 3v10M3 8h10" stroke="{c}" stroke-width="1.8"/>',
 "bolt": '<path d="M9.5 1L3.5 9h4l-1 6 6-8h-4z" fill="{c}"/>',
 "clock": '<circle cx="8" cy="8" r="6" stroke="{c}" stroke-width="1.4" fill="none"/><path d="M8 4.5V8l2.5 1.5" stroke="{c}" stroke-width="1.4" fill="none"/>',
}
def icon(name, x, y, s=16, c="#ffffff"):
    return f'<g transform="translate({x},{y}) scale({s/16})">' + ICON[name].replace("{c}", c) + "</g>"

# ------------------------------------------------------------------ badges
MONO_BG = "#35373c"; MONO_FG = "#b9bec6"
BADGE = {  # name -> (bg, glyph icon, glyph colour, tooltip)   v3: monochrome, red only for error
 "error": (C["error"], None, "#1a0503", "Error"), "bypass": (MONO_BG, None, MONO_FG, "Disabled / bypassed"),
 "expr": (MONO_BG, "fx", MONO_FG, "Driven by Expression"), "sheet": (MONO_BG, "grid", MONO_FG, "Driven by Spreadsheet"),
 "anim": (MONO_BG, None, MONO_FG, "Animated"), "ctx": (MONO_BG, "ctx", MONO_FG, "Reads/sets Context variables"),
 "compute": (None, None, None, "Computing"), "cached": (MONO_BG, "bolt", MONO_FG, "Result cached"),
 "view": (C["accent"], "eye", C["accentFg"], "Being viewed (focus)"), "edit": (MONO_BG, "pencil", C["accent"], "Being edited (pinned Node Editor)"),
 "ref": (MONO_BG, "link", MONO_FG, "Referenced"), "lock": (MONO_BG, "lock", MONO_FG, "Read-only"),
}
def badge(kind, x, y, r=8, extra=""):
    """Circle badge centred at x,y."""
    if kind == "compute":
        return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{C["s2"]}" stroke="{C["s6"]}"/>'
                f'<path d="M{x},{y-r+2.5} A{r-2.5},{r-2.5} 0 1 1 {x-(r-2.5)},{y}" stroke="{C["accent"]}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    if isinstance(kind, int) or (isinstance(kind, str) and kind.isdigit()):
        return (f'<rect x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}" rx="3" fill="{MONO_BG}" stroke="{C["s6"]}"/>'
                f'<text x="{x}" y="{y+4}" text-anchor="middle" font-size="11" font-weight="700" fill="{MONO_FG}">{kind}</text>')
    bg, gl, gc, _ = BADGE[kind]
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{bg}"/>'
    if kind == "error": s += f'<rect x="{x-1.2}" y="{y-5}" width="2.4" height="6" rx="1" fill="{gc}"/><circle cx="{x}" cy="{y+3.6}" r="1.4" fill="{gc}"/>'
    elif kind == "bypass": s += f'<circle cx="{x}" cy="{y}" r="{r-3.2}" stroke="{gc}" stroke-width="1.6" fill="none"/><path d="M{x-3.4},{y+3.4}L{x+3.4},{y-3.4}" stroke="{gc}" stroke-width="1.6"/>'
    elif kind == "anim": s += f'<rect x="{x-2.8}" y="{y-2.8}" width="5.6" height="5.6" transform="rotate(45 {x} {y})" fill="none" stroke="{gc}" stroke-width="1.5"/>'
    else: s += icon(gl, x-r*0.66, y-r*0.66, r*1.32, gc)
    return s

def port(cx, cy, t, orient="h", hollow=False, stroke=None):
    """Port glyph. orient: 'h' = on top/bottom edge (capsule is wide), 'v' = on left/right edge. Shape encodes plug type."""
    shape = PLUG[t][3]; stk = stroke or C["graph"]; fc = PORT
    if shape in ("capsule", "capsule-hollow"):
        w, h = (16, 6) if orient == "h" else (6, 16)
        if shape == "capsule-hollow": return f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="3" fill="{C["graph"]}" stroke="{fc}" stroke-width="1.4"/>'
        return f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="3" fill="{fc}" stroke="{stk}" stroke-width="1.5"/>'
    if shape == "diamond": return f'<rect x="{cx-4}" y="{cy-4}" width="8" height="8" transform="rotate(45 {cx} {cy})" fill="{fc}" stroke="{stk}" stroke-width="1.5"/>'
    if shape == "ring": return f'<circle cx="{cx}" cy="{cy}" r="4.6" fill="{C["graph"]}" stroke="{fc}" stroke-width="2"/>'
    return f'<circle cx="{cx}" cy="{cy}" r="3" fill="{fc}" stroke="{stk}" stroke-width="1.5"/>'

# ------------------------------------------------------------------ nodes
def text_w(s, size=12.5): return len(s) * size * 0.56

def node(x, y, name, cat, icon_name, typ=None, w=None, ins=("scene",), outs=("scene",), left=None, right=None,
         array=None, state=(), badges=(), lod="mid", rows=None, err=None, perf=None, bookmark=None):
    """Draw a v2 node. (x,y)=top-left. Returns (svg, ports dict).
    ins/outs: plug types on top/bottom edge. left/right: side plug type. array=(type, connected, total_slots)
    state: selected, hover, disabled, error, focus, editing, inactive, dragsrc
    lod: far | mid | near"""
    two = typ is not None and typ != name and lod != "far"
    h = 40 if two else 34
    if rows and lod == "near": h += 8 + 22 * len(rows)
    if w is None: w = max(150, 44 + text_w(name) + 16 + 20 * len([b for b in badges]))
    if lod == "far": h = 26
    col = CAT[cat]; out = []; P = {}
    sel, hov, dis, foc = "selected" in state, "hover" in state, "disabled" in state, "focus" in state
    inactive = "inactive" in state
    op = ' opacity="0.42"' if inactive else ""
    out.append(f"<g{op}>")
    rr = 8 if lod != "far" else 5
    if sel:
        out.append(f'<rect x="{x-4}" y="{y-4}" width="{w+8}" height="{h+8}" rx="{rr+4}" fill="none" stroke="{C["accent"]}" stroke-width="2"/>')
        out.append(f'<rect x="{x-4}" y="{y-4}" width="{w+8}" height="{h+8}" rx="{rr+4}" fill="{C["accent"]}" fill-opacity=".07"/>')
    if "error" in state:
        out.append(f'<rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" rx="{rr+2}" fill="none" stroke="{C["error"]}" stroke-width="1.6"/>')
    body = C["bodyHi"] if hov else C["body"]
    if lod == "far": body = mix(C["body"], "#ffffff", .09) if not TINT else mix(C["body"], col, .35)
    # drop shadow
    out.append(f'<rect x="{x}" y="{y+2}" width="{w}" height="{h}" rx="{rr}" fill="#000" opacity=".35"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}" fill="{body}" stroke="{mix(C["edge"], "#ffffff", .18) if hov else C["edge"]}" stroke-width="1"/>')
    if lod != "far":
        out.append(f'<clipPath id="cl{int(x)}_{int(y)}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}"/></clipPath>')
        if dis:  # neutral hatch
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#hatch)" clip-path="url(#cl{int(x)}_{int(y)})"/>')
        hh = 40 if two else 34
        cy = y + hh/2
        gcol = (col if TINT else GLYPH) if not dis else C["dis"]
        out.append(icon(icon_name, x+10, cy-7, 14, gcol))
        if TINT == "tick": out.append(f'<rect x="{x}" y="{y+8}" width="2" height="{h-16}" fill="{col}"/>')
        tc = C["fg"] if not dis else C["dis"]
        if two:
            out.append(f'<text x="{x+36}" y="{cy-2}" font-size="12.5" font-weight="600" fill="{tc}"{" text-decoration=\"line-through\"" if dis else ""}>{name}</text>')
            out.append(f'<text x="{x+36}" y="{cy+11}" font-size="10" fill="{C["faded"]}">{typ}</text>')
        else:
            out.append(f'<text x="{x+36}" y="{cy+4.5}" font-size="12.5" font-weight="600" fill="{tc}"{" text-decoration=\"line-through\"" if dis else ""}>{name}</text>')
        # badges right-aligned inside
        bx = x + w - 14
        for b in badges:
            out.append(badge(b, bx, cy, 8)); bx -= 20
        if rows and lod == "near":
            ry = y + hh + 4
            out.append(f'<line x1="{x+1}" y1="{ry-2}" x2="{x+w-1}" y2="{ry-2}" stroke="{C["edge"]}"/>')
            for (lab, val, pt) in rows:
                out.append(port(x, ry+11, pt))
                out.append(f'<text x="{x+14}" y="{ry+15}" font-size="11" fill="{C["faded"]}">{lab}</text>')
                out.append(f'<rect x="{x+w*0.48}" y="{ry+3}" width="{w*0.52-10}" height="16" rx="3" fill="{C["s5"]}"/>')
                out.append(f'<text x="{x+w-16}" y="{ry+15}" text-anchor="end" font-size="10.5" font-family="{MONO}" fill="{C["fg"]}">{val}</text>')
                P["row:"+lab] = (x, ry+11); ry += 22
    else:
        out.append(f'<text x="{x+w/2}" y="{y+17.5}" text-anchor="middle" font-size="13" font-weight="700" fill="{C["fg"]}">{name}</text>')
        if "error" in state: out.append(f'<circle cx="{x+w}" cy="{y}" r="6" fill="{C["error"]}"/>')
    # focus / editing flags (outside, top-left)
    if foc and lod != "far":
        out.append(f'<rect x="{x}" y="{y-21}" width="64" height="17" rx="4" fill="{C["accent"]}"/>' + icon("eye", x+5, y-19, 13, C["accentFg"]) +
                   f'<text x="{x+22}" y="{y-8.5}" font-size="10" font-weight="700" fill="{C["accentFg"]}" letter-spacing=".04em">FOCUS</text>')
    if "editing" in state and lod != "far":
        ox = x + (70 if foc else 0)
        out.append(f'<rect x="{ox+.5}" y="{y-20.5}" width="57" height="16" rx="4" fill="{C["s2"]}" stroke="{C["accent"]}"/>' + icon("pencil", ox+5, y-19, 13, C["accent"]) +
                   f'<text x="{ox+22}" y="{y-8.5}" font-size="10" font-weight="700" fill="{C["accent"]}" letter-spacing=".04em">EDIT</text>')
    if bookmark and lod != "far":
        out.append(badge(str(bookmark), x - 2, y + 2, 8))
    # ports (shape = plug type)
    pw, ph = 16, 6
    if lod != "far":
        n = len(ins)
        if array:
            t, conn, tot = array
            slot = 18; total_w = slot * tot; sx = x + w/2 - total_w/2
            out.append(f'<rect x="{sx-3}" y="{y-5}" width="{total_w+6}" height="10" rx="5" fill="{C["s1"]}" stroke="{C["edge"]}"/>')
            for i in range(tot):
                cx = sx + slot*i + slot/2
                if i < conn: out.append(f'<rect x="{cx-6}" y="{y-3}" width="12" height="6" rx="3" fill="{PORT}"/>')
                else: out.append(f'<rect x="{cx-6}" y="{y-3}" width="12" height="6" rx="3" fill="none" stroke="{PORT}" stroke-dasharray="2 1.5" opacity=".7"/>')
                P[f"in{i}"] = (cx, y)
        else:
            for i, t in enumerate(ins):
                cx = x + w * (i + 1) / (n + 1)
                out.append(port(cx, y, t, "h")); P[f"in{i}"] = (cx, y)
        for i, t in enumerate(outs):
            cx = x + w * (i + 1) / (len(outs) + 1)
            out.append(port(cx, y + h, t, "h")); P[f"out{i}"] = (cx, y + h)
        hh = 40 if two else 34
        if left:
            out.append(port(x, y+hh/2, left, "v")); P["L"] = (x, y + hh/2)
        if right:
            out.append(port(x+w, y+hh/2, right, "v")); P["R"] = (x + w, y + hh/2)
    else:
        P["in0"] = (x + w/2, y); P["out0"] = (x + w/2, y + h); P["L"] = (x, y + h/2); P["R"] = (x + w, y + h/2)
        for i in range(1, 4): P[f"in{i}"] = (x + w/2, y)
    if dis and ins and outs and lod != "far" and "in0" in P and "out0" in P:  # pass-through line
        a, b = P["in0"], P["out0"]
        out.append(f'<path d="M{a[0]},{a[1]+3} L{b[0]},{b[1]-3}" stroke="{WIRE_UP}" stroke-width="1.6" stroke-dasharray="3 3"/>')
    if err and lod != "far":
        ew = max(220, text_w(err, 11) + 40)
        out.append(f'<g transform="translate({x},{y+h+9})"><rect width="{ew}" height="22" rx="5" fill="#3a1d1c" stroke="{C["error"]}" stroke-opacity=".6"/>'
                   f'<circle cx="12" cy="11" r="5.5" fill="{C["error"]}"/><rect x="11.2" y="7.6" width="1.6" height="4" fill="#1a0503"/><circle cx="12" cy="13.6" r=".9" fill="#1a0503"/>'
                   f'<text x="24" y="15" font-size="11" fill="#ffd9d6">{err}</text></g>')
    if perf and lod != "far":
        ms, frac = perf
        out.append(f'<rect x="{x+8}" y="{y+h-4}" width="{(w-16)*frac}" height="2" rx="1" fill="{C["warning"] if frac > .6 else C["faded"]}"/>')
        out.append(f'<text x="{x+w+8}" y="{y+h-3}" font-size="10" font-family="{MONO}" fill="{C["warning"] if frac > .6 else C["faded"]}">{ms}</text>')
    out.append("</g>")
    P["box"] = (x, y, w, h)
    return "".join(out), P

def defs():
    s = '<defs>'
    s += ('<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#000" opacity=".25"/><line x1="0" y1="0" x2="0" y2="8" stroke="#ffffff" stroke-opacity=".16" stroke-width="2"/></pattern>'
          f'<pattern id="gdots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{C["grid"]}"/></pattern>'
          f'<pattern id="gdots2" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1.1" fill="#2a2c31"/></pattern>'
          '<marker id="arr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1,1 L9,5 L1,9" fill="none" stroke="context-stroke" stroke-width="2"/></marker>'
          '</defs>')
    return s

# ------------------------------------------------------------------ wires
def wire(a, b, t="scene", ta=(0, 1), tb=(0, 1), state="normal", arrow=True, label=None):
    col, wd, dash, _ = PLUG[t]
    if state == "dim": col = mix(col, C["graph"], .62)
    if state == "up": col = WIRE_UP if t != "aux" else col; wd += .5
    if state == "selected": col = C["accent"]; wd = 2.8
    if state == "hover": col = mix(col, "#ffffff", .45); wd += .8
    dy, dx = abs(b[1]-a[1]), abs(b[0]-a[0])
    d = max(24, min(90, dy*0.5 if ta[1] else dx*0.5))
    c1 = (a[0]+ta[0]*d, a[1]+ta[1]*d); c2 = (b[0]-tb[0]*d, b[1]-tb[1]*d)
    p = f"M{a[0]:.1f},{a[1]:.1f} C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {b[0]:.1f},{b[1]:.1f}"
    s = ""
    if state in ("selected", "up"):
        s += f'<path d="{p}" stroke="{C["accent"] if state=="selected" else col}" stroke-opacity="{.25 if state=="selected" else .10}" stroke-width="{wd+7}" fill="none" stroke-linecap="round"/>'
    s += f'<path d="{p}" stroke="{col}" stroke-width="{wd}" fill="none" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
    if arrow and state != "dim":
        # midpoint chevron oriented along curve
        tt = .5; mt = 1 - tt
        mx = mt**3*a[0] + 3*mt*mt*tt*c1[0] + 3*mt*tt*tt*c2[0] + tt**3*b[0]
        my = mt**3*a[1] + 3*mt*mt*tt*c1[1] + 3*mt*tt*tt*c2[1] + tt**3*b[1]
        dxp = 3*mt*mt*(c1[0]-a[0]) + 6*mt*tt*(c2[0]-c1[0]) + 3*tt*tt*(b[0]-c2[0])
        dyp = 3*mt*mt*(c1[1]-a[1]) + 6*mt*tt*(c2[1]-c1[1]) + 3*tt*tt*(b[1]-c2[1])
        ang = math.degrees(math.atan2(dyp, dxp))
        if math.hypot(b[0]-a[0], b[1]-a[1]) > 60:
            s += f'<path d="M-4,-4 L1.5,0 L-4,4" transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f})" stroke="{col}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    if label:
        s += f'<text x="{(a[0]+b[0])/2+8}" y="{(a[1]+b[1])/2}" font-size="10.5" fill="{C["faded"]}">{label}</text>'
    return s

def dotnode(x, y, t="scene", label=None, sel=False):
    col = PORT
    s = f'<circle cx="{x}" cy="{y}" r="7" fill="{C["graph"]}" stroke="{C["accent"] if sel else col}" stroke-width="{2.4 if sel else 2}"/><circle cx="{x}" cy="{y}" r="3" fill="{col}"/>'
    if label: s += f'<text x="{x+12}" y="{y+4}" font-size="10.5" fill="{C["faded"]}">{label}</text>'
    return s

def backdrop(x, y, w, h, title, desc="", col=None, collapsed=False, count=0):
    """v3: neutral, one lightness step above the canvas. No hue. (col ignored unless TINT == 'tick')"""
    L1, L2, L3 = mix(C["graph"], "#ffffff", .035), mix(C["graph"], "#ffffff", .075), mix(C["graph"], "#ffffff", .13)
    if collapsed:
        return (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="8" fill="{L2}" stroke="{L3}" stroke-dasharray="5 3"/>'
                f'<text x="{x+16}" y="{y+21.5}" font-size="12.5" font-weight="700" fill="{C["fg"]}">{title}</text>'
                f'<text x="{x+w-12}" y="{y+21.5}" text-anchor="end" font-size="11" fill="{C["faded"]}">{count} nodes  ▸</text>')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{L1}" stroke="{L2}"/>'
            f'<path d="M{x+10},{y} h{w-20} a10,10 0 0 1 10,10 v22 h-{w} v-22 a10,10 0 0 1 10,-10z" fill="{L2}"/>'
            f'<text x="{x+16}" y="{y+21}" font-size="13" font-weight="700" fill="{C["fg"]}" letter-spacing=".02em">{title}</text>'
            f'<text x="{x+16+len(title)*9.6+14}" y="{y+21}" font-size="11" fill="{C["faded"]}">{desc}</text>'
            f'<text x="{x+w-14}" y="{y+21}" text-anchor="end" font-size="12" fill="{C["faded"]}">▾</text>'
            f'<path d="M{x+w-14},{y+h-4} l8,-8 M{x+w-9},{y+h-4} l3,-3" stroke="{C["faded"]}" stroke-width="1.2" opacity=".6"/>')

def boxnode(x, y, name, inner=7, w=190, sel=False, peek=False):
    """Box (SubGraph) node: stacked-card look + enter chevron + child count."""
    s = ""
    for o in (8, 4):
        s += f'<rect x="{x+o}" y="{y-o}" width="{w}" height="40" rx="8" fill="{mix(C["body"], "#000000", .25)}" stroke="{C["edge"]}"/>'
    n, P = node(x, y, name, "box", "box", typ=f"Box · {inner} nodes", w=w, state=("selected",) if sel else ())
    s += n
    s += f'<rect x="{x+w-30}" y="{y+9}" width="22" height="22" rx="5" fill="{C["s5"]}" stroke="{C["s6"]}"/>' + icon("chev", x+w-26, y+13, 14, C["fg"])
    if peek:
        px, py, pw, ph = x + w + 18, y - 60, 230, 150
        s += (f'<g><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{C["s2"]}" stroke="{C["s6"]}"/>'
              f'<text x="{px+10}" y="{py+18}" font-size="10.5" fill="{C["faded"]}">PEEK · {name}</text>')
        pts = [(px+40, py+40), (px+120, py+40), (px+80, py+72), (px+80, py+100), (px+170, py+72), (px+80, py+128)]
        cols = [C["s6"]] * 6
        for (a, b2) in [(0, 2), (1, 2), (2, 3), (4, 3), (3, 5)]:
            s += f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b2][0]}" y2="{pts[b2][1]}" stroke="{WIRE_UP}" stroke-width="1.2"/>'
        for (p, c) in zip(pts, cols):
            s += f'<rect x="{p[0]-26}" y="{p[1]-7}" width="52" height="14" rx="4" fill="{C["s5"]}"/>'
        s += "</g>"
    return s, P

# ------------------------------------------------------------------ page helpers
BOARD_CSS = f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:{C["s1"]};color:{C["fg"]};font-family:{FONT};padding:56px 64px 64px;width:2560px}}
h1{{font-size:40px;font-weight:700;letter-spacing:-.01em}} .kicker{{font-family:'{MONO}';font-size:13px;letter-spacing:.16em;color:{C["faded"]};margin-bottom:6px}}
.lede{{font-size:18px;color:{C["faded"]};margin-top:8px;max-width:1700px;line-height:1.45}}
.card{{background:{C["s3"]};border:1px solid {C["border"]};border-radius:10px;padding:22px;position:relative}}
.card.g{{background:{C["graph"]}}}
h2{{font-size:14px;font-weight:700;color:{C["faded"]};letter-spacing:.12em;text-transform:uppercase;margin-bottom:14px}}
.note{{font-size:13.5px;color:{C["faded"]};line-height:1.5}} .note b{{color:{C["fg"]}}}
.tag{{display:inline-block;font-family:'{MONO}';font-size:11px;padding:2px 7px;border-radius:4px;margin-right:4px}}
.t-meta,.t-py,.t-cpp{{background:{C["s4"]};color:{C["fg"]};border:1px solid {C["s6"]}}} .t-meta{{border-style:dotted}} .t-py{{border-style:dashed}}
.row{{display:flex;gap:28px}} .col{{display:flex;flex-direction:column;gap:28px}}
.steal{{font-size:12.5px;color:{C["faded"]};margin-top:10px;border-top:1px solid {C["border"]};padding-top:10px}} .steal b{{color:{C["fg"]}}}
"""
def page(body, extra_css=""):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{BOARD_CSS}{extra_css}</style></head><body>{body}</body></html>'

def svg(w, h, inner, bg=None, dots=False, style=""):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    if dots: b += f'<rect width="{w}" height="{h}" fill="url(#gdots2)"/>'
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="font-family:{FONT};display:block;{style}">{defs()}{b}{inner}</svg>'

def callout(x, y, tx, ty, text, anchor="start", col=None):
    col = col or "#9aa0a8"
    return (f'<line x1="{x}" y1="{y}" x2="{tx}" y2="{ty}" stroke="{col}" stroke-width="1" stroke-dasharray="3 2"/><circle cx="{x}" cy="{y}" r="2.5" fill="{col}"/>'
            f'<text x="{tx + (6 if anchor=="start" else -6)}" y="{ty+4}" text-anchor="{anchor}" font-size="12" fill="{col}" font-family="{MONO}">{text}</text>')

def dim(x1, y1, x2, y2, label, off=0, vertical=False):
    col = "#c9ced6"
    if vertical:
        return (f'<line x1="{x1}" y1="{y1}" x2="{x1}" y2="{y2}" stroke="{col}"/><line x1="{x1-4}" y1="{y1}" x2="{x1+4}" y2="{y1}" stroke="{col}"/><line x1="{x1-4}" y1="{y2}" x2="{x1+4}" y2="{y2}" stroke="{col}"/>'
                f'<text x="{x1-7}" y="{(y1+y2)/2+4}" text-anchor="end" font-size="11" fill="{col}" font-family="{MONO}">{label}</text>')
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}"/><line x1="{x1}" y1="{y1-4}" x2="{x1}" y2="{y1+4}" stroke="{col}"/><line x1="{x2}" y1="{y2-4}" x2="{x2}" y2="{y2+4}" stroke="{col}"/>'
            f'<text x="{(x1+x2)/2}" y="{y1-6}" text-anchor="middle" font-size="11" fill="{col}" font-family="{MONO}">{label}</text>')

OUT = "/workspace/gaffer-themes/v3-calm"
def shoot(pairs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        for name, html, w, h, full in pairs:
            hp = f"{OUT}/html/{name}.html"; open(hp, "w").write(html)
            pg.set_viewport_size({"width": w, "height": h}); pg.goto("file://" + hp); pg.wait_for_timeout(250)
            pg.evaluate("document.fonts.ready"); pg.screenshot(path=f"{OUT}/{name}.png", full_page=full)
        b.close()
