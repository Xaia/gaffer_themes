from themes import *
import mockup
from mockup import icon, slider

NODE_EX = {"default": "SceneReader · Light · PathFilter", "sceneProcessor": "Group · ShaderAssignment", "sceneElementProcessor": "SceneElementProcessor (legacy)",
           "globalsProcessor": "StandardOptions · Outputs", "transform": "Transform · Constraint", "task": "Render · TaskNode",
           "shader": "PxrSurface · OSLShader", "subGraph": "Box · Reference", "editScope": "EditScope", "expression": "Expression",
           "spreadsheet": "Spreadsheet", "backdrop": "Backdrop"}
PLUG_EX = {"scene": "ScenePlug", "filter": "FilterPlug", "shader": "Shader out (closure)", "task": "TaskPlug", "float": "FloatPlug",
           "int": "IntPlug", "color": "Color3fPlug / Color4fPlug", "v3f": "V3fPlug", "string": "StringPlug", "bool": "BoolPlug", "default": "other / ConnectionColor"}

SHEET_CSS = r"""
html,body{width:2560px;height:auto;overflow:visible}
body{padding:56px 64px 64px}
h1{font-size:44px;font-weight:700;letter-spacing:-.01em}
h2{font-size:15px;font-weight:700;color:var(--fgFaded);letter-spacing:.12em;text-transform:uppercase;margin:0 0 16px}
.pitch{font-size:19px;color:var(--fgFaded);margin-top:8px;max-width:1500px}
.grid{display:grid;gap:28px}
.card{background:var(--s3);border-radius:var(--rR);padding:24px;border:1px solid var(--line)}
.sw{display:flex;flex-direction:column;border-radius:var(--rW);overflow:hidden;border:1px solid var(--s6)}
.sw .chip{height:64px;display:flex;align-items:flex-end;padding:8px;font-family:var(--mono);font-size:12px}
.sw .meta{padding:8px 10px;background:var(--s2);font-size:12px;line-height:1.45}
.sw .meta b{font-family:var(--mono);font-weight:600;color:var(--fg)}
.sw .meta .k{font-family:var(--mono);color:var(--fgFaded);font-size:11px}
.sw .meta .r{color:var(--fgFaded)}
table{border-collapse:collapse;width:100%;font-size:13px}
td,th{padding:7px 10px;border-bottom:1px solid var(--border);text-align:left;vertical-align:middle}
th{color:var(--fgFaded);font-weight:600;font-size:12px;letter-spacing:.04em}
td.mono{font-family:var(--mono);font-size:12px}
.pass{color:var(--success);font-weight:700}.fail{color:var(--error);font-weight:700}
.statecol{display:flex;flex-direction:column;gap:6px;align-items:flex-start}
.cap{font-size:11px;color:var(--fgFaded);font-family:var(--mono)}
"""

def swatch(hexv, role, key=""):
    tc = "#000" if lum(hexv) > 0.3 else "#fff"
    return (f'<div class="sw"><div class="chip" style="background:{hexv};color:{tc}">{hexv}</div>'
            f'<div class="meta"><b>{role}</b><br><span class="r">{key}</span></div></div>')

def build_html(t):
    c, N, P = t["c"], t["nodes"], t["plugs"]
    sc, new = style_colors(t)
    surf = [("s0", "Deepest · menubar", "backgroundDarkest"), ("s1", "Window", "backgroundDarker"), ("s2", "Sunken · tab bars", "backgroundDark"),
            ("s3", "Panel surface", "background"), ("s4", "Raised · tree, sections", "backgroundRaised"), ("s5", "Fields · menus", "backgroundLight"),
            ("s6", "Strong edge · scroll", "backgroundLighter"), ("border", "Hairline border", "borderColor (new)")]
    text = [("fg", "Text", "foreground"), ("fgFaded", "Secondary text · labels", "foregroundFaded"), ("fgDisabled", "Disabled", "foregroundDisabled (new)"),
            ("accent", "Accent · selection", "brightColor + HighlightColor"), ("accentHover", "Accent hover", "brightColorHover (new)"),
            ("accentFg", "Text on accent", "brightColorForeground (new)"), ("selectionBg", "Row selection fill", "selectionBackground (new)"),
            ("focus", "Focus node frame", "renderNodeFocusRegion (C++)")]
    status = [("error", "Error", "errorColor / foregroundError"), ("warning", "Warning", "foregroundWarning"), ("info", "Info", "foregroundInfo"),
              ("success", "Success · keys", "Timeline keys (Python)"), ("animated", "Animated plug bg", "animatedColor"),
              ("animatedFg", "Animated plug text", "animatedForeground (new)"), ("playhead", "Timeline playhead", "Timeline.py (Python)"),
              ("graphBg", "Graph canvas", "ViewportGadget clear (C++)"), ("viewerBg", "Viewer surround · neutral", "ViewportGadget clear (C++)")]
    def swrow(items, cols=8):
        return f'<div class="grid" style="grid-template-columns:repeat({cols},1fr);gap:14px">' + "".join(swatch(c[k], r, g) for k, r, g in items) + "</div>"

    # contrast table
    pairs = [("Body text on panel", c["fg"], c["s3"], 4.5), ("Body text on window", c["fg"], c["s1"], 4.5),
             ("Body text in field", c["fg"], c["s5"], 4.5), ("Secondary text on panel", c["fgFaded"], c["s3"], 4.5),
             ("Secondary text in field", c["fgFaded"], c["s5"], 4.5), ("Text on accent (menu hl)", c["accentFg"], c["accent"], 4.5),
             ("Text on row selection", c["fg"], c["selectionBg"], 4.5), ("Accent on panel (UI 3:1)", c["accent"], c["s3"], 3.0),
             ("Error text on panel", c["error"], c["s3"], 4.5), ("Warning text on panel", c["warning"], c["s3"], 4.5),
             ("Animated field text", c["animatedFg"], c["animated"], 4.5), ("Node label (worst node)", t["nodeText"],
              min(N.values(), key=lambda h: contrast(t["nodeText"], h)), 4.5)]
    ct = "<table><tr><th>PAIR</th><th>FG</th><th>BG</th><th>RATIO</th><th>AA</th></tr>" + "".join(
        f'<tr><td>{n}</td><td class="mono"><span style="display:inline-block;width:12px;height:12px;background:{a};border-radius:2px;margin-right:6px;vertical-align:-1px"></span>{a}</td>'
        f'<td class="mono"><span style="display:inline-block;width:12px;height:12px;background:{b};border-radius:2px;margin-right:6px;vertical-align:-1px;border:1px solid var(--s6)"></span>{b}</td>'
        f'<td class="mono">{contrast(a, b):.1f}:1</td><td class="{"pass" if contrast(a, b) >= m else "fail"}">{"PASS" if contrast(a, b) >= m else "FAIL"} ≥{m}</td></tr>'
        for n, a, b, m in pairs) + "</table>"

    typ = f'''
      <div style="display:flex;flex-direction:column;gap:14px">
        <div><div class="cap">UI · {t["fontUI"]} {t["fontSize"]}px / 400 — body, labels, plug values</div><div style="font-size:{t["fontSize"]}px">Intensity  Exposure  Light Color Map  /group/assets/character/body</div></div>
        <div><div class="cap">UI small · {t["fontSmall"]}px — captions, column headers, shortcuts</div><div style="font-size:{t["fontSmall"]}px;color:var(--fgFaded)">Visible · Sets · Ctrl+Shift+Z · RenderManLight · PxrRectLight</div></div>
        <div><div class="cap">Heading · {t["fontHeading"]}px / 600 — node editor sections & header</div><div style="font-size:{t["fontHeading"]}px;font-weight:600">Light   Refine   keyLight</div></div>
        <div><div class="cap">Tabs · {"%s %spx UPPERCASE +%s" % (t["fontMono"], t["fontSmall"], t["tabTracking"]) if t["tabCase"]=="uppercase" else "%s %spx" % (t["fontUI"], t["fontSize"])}</div><div style="font-family:var(--tabFont);font-size:var(--tabFs);text-transform:var(--tabCase);letter-spacing:var(--tabTrack)">Graph Editor   Node Editor   Hierarchy View</div></div>
        <div><div class="cap">Mono · {t["fontMono"]} {t["fontMonoSize"]}px — numeric fields, Python Editor, paths</div><div class="mono">1.000  0.920  6500  frame 42  print(root["Render"])</div></div>
        <div><div class="cap">Graph (OpenGL) · {t["fontGL"]} via StandardStyle.setFont( LabelText/BodyText )</div><div style="font-size:{t["fontSize"]+1}px;font-weight:500">ShaderAssignment   StandardOptions</div></div>
      </div>'''

    r, sp = t["radius"], t["spacing"]
    shape = '<div style="display:flex;gap:18px;align-items:flex-end;flex-wrap:wrap">' + "".join(
        f'<div class="statecol"><div style="width:96px;height:56px;background:var(--s5);border:1px solid var(--s6);border-radius:{v}px"></div><div class="cap">{k} {v}px</div></div>'
        for k, v in [("rounded (panes)", r["rounded"]), ("widget (tabs, menus)", r["widget"]), ("control (fields)", r["control"]), ("node", r["node"])]) + "</div>"
    spacing = '<div style="display:flex;gap:14px;align-items:flex-end;margin-top:20px">' + "".join(
        f'<div class="statecol"><div style="width:{v}px;height:{v}px;background:var(--accent);opacity:.8;border-radius:2px"></div><div class="cap">{v}px</div></div>' for v in (4, 8, 12, 16, 24, 32)) + "</div>"
    sizes = "<table style='margin-top:16px'>" + "".join(f"<tr><td>{k}</td><td class='mono'>{v}</td></tr>" for k, v in [
        ("Spacing unit", f'{sp["unit"]}px grid'), ("Panel gap (splitter)", f'{sp["panelGap"]}px'), ("Tab height", f'{sp["tabHeight"]}px'),
        ("Plug row height", f'{sp["rowHeight"]}px'), ("Field height", f'{sp["fieldHeight"]}px'), ("Field padding", f'{sp["padY"]}px {sp["padX"]-1}px'),
        ("Section gap", f'{sp["sectionGap"]}px'), ("Label column", "150px"), ("Borders", "1px " + ("visible hairlines ($borderColor)" if t["borderStyle"] == "lined" else "tonal (no lines; 1px emboss from *Highlight/*Lowlight)")),
        ("Focus ring", "1px accent border (halo = mockup only; QSS has no box-shadow)")]) + "</table>"

    def st(label, html): return f'<div class="statecol">{html}<div class="cap">{label}</div></div>'
    F = lambda cls, txt="1.000", w=110: f'<div class="field num {cls}" style="width:{w}px">{txt}</div>'
    widgets = '<div style="display:flex;gap:22px;flex-wrap:wrap;align-items:flex-start">' + "".join([
        st("field", F("")), st("hover", '<div class="field num" style="width:110px;background:var(--s5hl)">1.000</div>'),
        st("focus", F("focus")), st("error", F("err")), st("animated", F("anim")), st("read-only", F("ro")),
        st("disabled", f'<div class="field num" style="width:110px;color:var(--fgDisabled);opacity:.7">1.000</div>'),
        st("button / hover", '<div style="display:flex;gap:6px"><div class="btn">Browse</div><div class="btn hov">Browse</div></div>'),
        st("pressed", '<div class="btn" style="background:var(--accent);color:var(--accentFg);border-color:var(--accent)">Browse</div>'),
        st("bool", f'<div style="display:flex;gap:8px"><div class="check"></div><div class="check on">{icon("check", c["accentFg"], 12)}</div><div class="toggle off"></div><div class="toggle"></div></div>'),
        st("slider", f'<div style="width:220px;display:flex">{slider(0.6)}</div>'),
        st("menu item hl", '<div class="mi hl" style="width:200px;padding-left:12px">Select Connected<span class="sc">Ctrl+L</span></div>'),
        st("tree row: hover / selected", '<div style="width:240px"><div class="hrow hov">teeth</div><div class="hrow sel" style="font-weight:600">body</div></div>'),
        st("tabs: normal / hover / selected (focused pane)", '<div class="pane focus" style="width:420px;border-radius:var(--rW)"><div class="tabbar"><div class="tab">Light Editor</div><div class="tab hov">Set Editor</div><div class="tab sel">Graph Editor</div></div><div style="height:10px;background:var(--s3)"></div></div>'),
        ]) + "</div>"

    # node graph styles
    def node_svg(fill, label, ring=None, focus=None, stroke=None, err=False, w=190):
        rn = r["node"]; s = f'<svg width="{w+30}" height="56" style="font-family:{t["fontUI"]}">'
        x0, y0 = 14, 13
        if ring: s += f'<rect x="{x0-4}" y="{y0-4}" width="{w+8}" height="38" rx="{rn+3}" fill="none" stroke="{ring}" stroke-width="2.5"/>'
        if focus: s += f'<rect x="{x0-6}" y="{y0-6}" width="{w+12}" height="42" rx="{rn+5}" fill="none" stroke="{focus}" stroke-width="1.3" stroke-dasharray="7 4"/>'
        s += f'<rect x="{x0}" y="{y0}" width="{w}" height="30" rx="{rn}" fill="{fill}" stroke="{stroke or darken(fill, .35)}" stroke-width="{1.6 if stroke else 1}"/>'
        s += f'<text x="{x0+w/2}" y="{y0+19.5}" text-anchor="middle" font-size="{t["fontSize"]+1}" font-weight="500" fill="{t["nodeText"] if not label.startswith("~") else mix(t["nodeText"], "#424242", .5)}">{label.lstrip("~")}</text>'
        if err: s += f'<circle cx="{x0+w}" cy="{y0}" r="9" fill="{c["error"]}" stroke="{c["graphBg"]}" stroke-width="2"/><text x="{x0+w}" y="{y0+4.5}" text-anchor="middle" font-size="13" font-weight="800" fill="#1a0000">!</text>'
        return s + "</svg>"
    nodes_html = '<div class="grid" style="grid-template-columns:repeat(4,1fr);gap:10px 18px">' + "".join(
        f'<div style="display:flex;align-items:center;gap:6px">{node_svg(N[k], k)}<div style="font-size:12px;line-height:1.4"><span class="mono" style="color:var(--fg)">{N[k]}</span><br><span class="faded">{NODE_EX[k]}</span><br><span class="faded">label {contrast(t["nodeText"], N[k]):.1f}:1</span></div></div>'
        for k in N) + "</div>"
    dis = mix(N["globalsProcessor"], "#424242", .75)
    states = '<div style="display:flex;gap:26px;flex-wrap:wrap;margin-top:22px">' + "".join([
        st("normal", node_svg(N["sceneProcessor"], "ShaderAssignment")),
        st("hover (+22% border)", node_svg(N["default"], "PathFilter", stroke=lighten(N["default"], .22))),
        st("selected — proposal: accent ring, +10% fill  (C++)", node_svg(lighten(N["sceneProcessor"], .10), "ShaderAssignment", ring=c["accent"])),
        st("selected — today: fill = HighlightColor", node_svg(c["accent"], "ShaderAssignment").replace(f'fill="{t["nodeText"]}"', f'fill="{c["accentFg"]}"')),
        st("focus node", node_svg(N["default"], "PxrRectLight", focus=c["focus"])),
        st("disabled (Gaffer: lerp→0.26 ×0.75)", node_svg(dis, "~StandardOptions")),
        st("error", node_svg(N["globalsProcessor"], "Outputs", err=True)),
        ]) + "</div>"
    # wires
    wires = ""
    for i, (k, v) in enumerate(P.items()):
        wires += (f'<div style="display:flex;align-items:center;gap:12px;height:34px"><svg width="200" height="30"><path d="M8,15 C70,15 120,15 192,15" stroke="{v}" stroke-width="2" fill="none"/>'
                  f'<circle cx="8" cy="15" r="5" fill="{v}" stroke="{darken(v, .45)}"/><circle cx="192" cy="15" r="5" fill="{v}" stroke="{darken(v, .45)}"/></svg>'
                  f'<span class="mono" style="width:80px">{v}</span><span style="width:70px;font-weight:600">{k}</span><span class="faded">{PLUG_EX[k]}</span></div>')
    aux = standard_style(t)["AuxiliaryConnectionColor"]
    wire_states = (f'<div style="display:flex;flex-direction:column;gap:12px">'
       f'<div style="display:flex;align-items:center;gap:12px"><svg width="200" height="30"><path d="M8,15 L192,15" stroke="{c["accent"]}" stroke-opacity=".28" stroke-width="8.6" stroke-linecap="round"/><path d="M8,15 L192,15" stroke="{c["accent"]}" stroke-width="2.6"/></svg><span>selected wire — HighlightColor; 2.6px + 28% halo (width/halo = C++)</span></div>'
       f'<div style="display:flex;align-items:center;gap:12px"><svg width="200" height="30"><path d="M8,15 L192,15" stroke="{lighten(P["scene"], .25)}" stroke-width="2.2"/></svg><span>hovered wire — +25% lighten (C++, currently = HighlightColor)</span></div>'
       f'<div style="display:flex;align-items:center;gap:12px"><svg width="200" height="30"><path d="M8,15 L192,15" stroke="{mix(P["scene"], "#424242", .5)}" stroke-width="1.6"/></svg><span>disabled-node wire — Gaffer desaturate 50%</span></div>'
       f'<div style="display:flex;align-items:center;gap:12px"><svg width="200" height="30"><path d="M8,15 L192,15" stroke="{aux}" stroke-width="1.4" stroke-dasharray="5 5"/></svg><span>auxiliary (Expression/Spreadsheet) — AuxiliaryConnectionColor {aux}</span></div>'
       f'<div style="display:flex;align-items:center;gap:12px"><svg width="200" height="30"><path d="M8,15 L192,15" stroke="{P["default"]}" stroke-width="1.6"/></svg><span>untyped — ConnectionColor {P["default"]}; width 1.5px max today</span></div></div>')

    body = f'''
    <div style="display:flex;align-items:flex-end;justify-content:space-between">
      <div><div class="cap" style="font-size:13px;letter-spacing:.14em">GAFFER UI THEME · TOKEN SHEET</div><h1>{t["name"]}</h1><div class="pitch">{t["pitch"]}</div></div>
      <div class="cap" style="text-align:right;font-size:13px">{t["fontUI"]} + {t["fontMono"]}<br>tokens: {t["id"]}.json · map: gaffer-themes-tokens.md</div>
    </div>
    <div class="grid" style="grid-template-columns:1fr;margin-top:36px">
      <div class="card"><h2>Surfaces</h2>{swrow(surf)}</div>
      <div class="card"><h2>Text & accent</h2>{swrow(text)}</div>
      <div class="card"><h2>Status & canvases</h2>{swrow(status, 9)}</div>
    </div>
    <div class="grid" style="grid-template-columns:1.25fr 1fr 1fr;margin-top:28px">
      <div class="card"><h2>Typography</h2>{typ}</div>
      <div class="card"><h2>Shape & spacing</h2>{shape}{spacing}{sizes}</div>
      <div class="card"><h2>Contrast (WCAG 2.x)</h2>{ct}</div>
    </div>
    <div class="card" style="margin-top:28px"><h2>Widget states</h2>{widgets}</div>
    <div class="card" style="margin-top:28px;background:{c["graphBg"]}"><h2>Nodes · nodeGadget:color</h2>{nodes_html}{states}</div>
    <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:28px">
      <div class="card" style="background:{c["graphBg"]}"><h2>Wires & nodules · nodule:color + connectionGadget:color</h2>{wires}</div>
      <div class="card" style="background:{c["graphBg"]}"><h2>Wire states</h2>{wire_states}</div>
    </div>'''
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{mockup.root_vars(t)}{mockup.CSS}{SHEET_CSS}{mockup.extra_css(t)}</style></head><body>{body}</body></html>'
