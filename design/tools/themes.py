"""Theme definitions for the four Gaffer UI directions (single source of truth)."""

VIEWER_SURROUND = "#383838"  # identical, neutral (R=G=B) in every theme on purpose

THEMES = [
 dict(
  id="graphite", name="Graphite",
  pitch="Neutral pro-DCC grey with one honest azure accent - the Gaffer you know, re-engineered for colour-critical lookdev.",
  fontUI="Inter", fontMono="JetBrains Mono", fontGL="Inter-Medium.ttf",
  fontSize=12, fontSmall=11, fontHeading=13, fontMonoSize=12, tabCase="none", tabTracking="0",
  radius=dict(rounded=6, widget=4, control=3, node=5, nodule=5),
  spacing=dict(unit=4, panelGap=4, tabHeight=30, rowHeight=26, fieldHeight=22, padX=8, padY=4, sectionGap=12),
  borderStyle="tonal",
  c=dict(
   s0="#111214", s1="#17181a", s2="#1c1d20", s3="#222326", s4="#292a2e", s5="#313337", s6="#4a4d53",
   border="#2e3034", fg="#e4e6e9", fgFaded="#a2a6ad", fgDisabled="#6b6f76",
   accent="#5aa2f0", accentHover="#7ab5f4", accentFg="#0b1220", selectionBg="#24476e",
   error="#f2605a", warning="#e9a23b", info="#7fb3ff", success="#6cc28a", animated="#3f6b3a", animatedFg="#e6f2df",
   playhead="#f0c43c", graphBg="#1b1c1f", viewerBg=VIEWER_SURROUND, focus="#d9dbe0"),
  nodes=dict(default="#3d4046", sceneProcessor="#6b3f62", sceneElementProcessor="#344a68", globalsProcessor="#3f6b4a",
             transform="#6e4b36", task="#8a2f33", shader="#2f5f66", subGraph="#333438", editScope="#2f5a8a",
             expression="#405f40", spreadsheet="#76602a", backdrop="#26282c"),
  nodeText="#f2f3f5",
  plugs=dict(scene="#5d8fd0", filter="#d9a441", shader="#3fb7a8", task="#d0605a", float="#7f9db6", int="#93a9bf",
             color="#d8b04a", v3f="#c25a5a", string="#a58bd6", bool="#8fb86c", default="#8a8d93"),
 ),
 dict(
  id="tungsten", name="Tungsten",
  pitch="Warm 3200K charcoal and amber for 10-hour night sessions - low blue light everywhere except the viewer, which stays neutral.",
  fontUI="IBM Plex Sans", fontMono="IBM Plex Mono", fontGL="IBMPlexSans-Medium.ttf",
  fontSize=12, fontSmall=11, fontHeading=13, fontMonoSize=12, tabCase="none", tabTracking="0.01em",
  radius=dict(rounded=6, widget=5, control=3, node=6, nodule=5),
  spacing=dict(unit=4, panelGap=4, tabHeight=30, rowHeight=26, fieldHeight=22, padX=8, padY=4, sectionGap=12),
  borderStyle="tonal",
  c=dict(
   s0="#0f0d0b", s1="#151210", s2="#1a1613", s3="#201b17", s4="#27211c", s5="#302923", s6="#4c4238",
   border="#2e2721", fg="#ecdfca", fgFaded="#b3a58f", fgDisabled="#786b5c",
   accent="#e8a14a", accentHover="#f2b56a", accentFg="#1a1006", selectionBg="#5a3d1c",
   error="#ec6a52", warning="#e9bd4c", info="#a9c1c6", success="#a3c06c", animated="#4a5a2a", animatedFg="#eef0d8",
   playhead="#f4c35a", graphBg="#181512", viewerBg=VIEWER_SURROUND, focus="#e9dcc6"),
  nodes=dict(default="#463c33", sceneProcessor="#6a3e4c", sceneElementProcessor="#3c4a55", globalsProcessor="#4c5e3a",
             transform="#74492f", task="#8c3426", shader="#3e5c55", subGraph="#362f29", editScope="#3d5566",
             expression="#4f5d39", spreadsheet="#76592a", backdrop="#221d19"),
  nodeText="#f3e9d8",
  plugs=dict(scene="#8fb3bb", filter="#e5a54c", shader="#86bea4", task="#e0745a", float="#b0b6b4", int="#bfae94",
             color="#e3c463", v3f="#d07a6a", string="#c79cc2", bool="#adc47c", default="#9c8f80"),
 ),
 dict(
  id="glacier", name="Glacier",
  pitch="Cool slate with crisp 1px borders, a hyper-legible typeface at 13px and vivid typed wires - built to read at a glance on a 4K panel.",
  fontUI="Atkinson Hyperlegible", fontMono="Fira Code", fontGL="AtkinsonHyperlegible-Bold.ttf",
  fontSize=13, fontSmall=12, fontHeading=14, fontMonoSize=12, tabCase="none", tabTracking="0",
  radius=dict(rounded=4, widget=3, control=2, node=4, nodule=4),
  spacing=dict(unit=4, panelGap=2, tabHeight=32, rowHeight=28, fieldHeight=24, padX=8, padY=4, sectionGap=12),
  borderStyle="lined",
  c=dict(
   s0="#0a0d10", s1="#0e1215", s2="#12171b", s3="#171d22", s4="#1d242a", s5="#252e35", s6="#3f4c58",
   border="#2c3741", fg="#f3f7fa", fgFaded="#b7c3ce", fgDisabled="#7a8793",
   accent="#3fc4f2", accentHover="#6ad3f6", accentFg="#031219", selectionBg="#0f4a63",
   error="#ff6b6b", warning="#ffb547", info="#7dd8ff", success="#4fd1a0", animated="#1f5a3a", animatedFg="#e2fbe9",
   playhead="#ffd54a", graphBg="#11161a", viewerBg=VIEWER_SURROUND, focus="#e8f6fd"),
  nodes=dict(default="#34404a", sceneProcessor="#6a3d74", sceneElementProcessor="#2b4f78", globalsProcessor="#23664f",
             transform="#7a4a2a", task="#9a2f3a", shader="#1f6470", subGraph="#2a333b", editScope="#1d5a8f",
             expression="#2d6640", spreadsheet="#735c1d", backdrop="#161d23"),
  nodeText="#ffffff",
  plugs=dict(scene="#4aa8ff", filter="#ffb547", shader="#2fd3c0", task="#ff6670", float="#8fb4d0", int="#a9c6e0",
             color="#ffd54a", v3f="#ff7a7a", string="#c39bff", bool="#7bd88f", default="#9aa7b2"),
 ),
 dict(
  id="gaffer-tape", name="Gaffer Tape",
  pitch="Matte black stage with glow-tape chartreuse and gel-magenta keys - a signature look that makes selection and focus impossible to miss.",
  fontUI="Geist", fontMono="Geist Mono", fontGL="Geist-Medium.ttf",
  fontSize=12, fontSmall=11, fontHeading=13, fontMonoSize=11, tabCase="uppercase", tabTracking="0.08em",
  radius=dict(rounded=8, widget=6, control=4, node=8, nodule=5),
  spacing=dict(unit=4, panelGap=6, tabHeight=30, rowHeight=26, fieldHeight=22, padX=10, padY=4, sectionGap=14),
  borderStyle="tonal",
  c=dict(
   s0="#070708", s1="#0c0c0d", s2="#111113", s3="#161618", s4="#1c1c1f", s5="#252529", s6="#3c3c43",
   border="#232327", fg="#efefef", fgFaded="#a8a8af", fgDisabled="#6a6a72",
   accent="#c6f03a", accentHover="#d6ff5a", accentFg="#0f1300", selectionBg="#3a4a10",
   error="#ff5146", warning="#ffb020", info="#8fd3ff", success="#c6f03a", animated="#5a1f3e", animatedFg="#ffe3f0",
   playhead="#ff4f9a", graphBg="#0f0f10", viewerBg=VIEWER_SURROUND, focus="#ff4f9a"),
  nodes=dict(default="#2c2c31", sceneProcessor="#5b2a55", sceneElementProcessor="#233f63", globalsProcessor="#2f5a2a",
             transform="#6a3a1c", task="#8c1f2a", shader="#12545a", subGraph="#222226", editScope="#1f4f80",
             expression="#33552a", spreadsheet="#6b5312", backdrop="#141416"),
  nodeText="#f5f5f5",
  plugs=dict(scene="#7aa7ff", filter="#ffb020", shader="#22e0c6", task="#ff5146", float="#9aa6b8", int="#b4bccb",
             color="#ffd23c", v3f="#ff6a5a", string="#d08bff", bool="#c6f03a", default="#8a8a92"),
 ),
]

# ---------------------------------------------------------------- colour maths
def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def rgb2hex(c): return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)
def mix(a, b, t):
    a, b = hex2rgb(a), hex2rgb(b); return rgb2hex([a[i] + (b[i]-a[i])*t for i in range(3)])
def lighten(h, t=0.05): return mix(h, "#ffffff", t)
def darken(h, t=0.12): return mix(h, "#000000", t)
def lum(h):
    def ch(v):
        v /= 255; return v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4
    r, g, b = (ch(v) for v in hex2rgb(h)); return 0.2126*r + 0.7152*g + 0.0722*b
def contrast(a, b):
    la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb); return (hi+0.05)/(lo+0.05)
def blend_over(fg_hex, alpha255, bg_hex): return mix(bg_hex, fg_hex, alpha255/255)
def lin3(h): return tuple(round(v/255, 4) for v in hex2rgb(h))  # display-referred 0-1 (Gaffer UI colours are used as-is)

# ------------------------------------------------- _StyleSheet._styleColors map
def style_colors(t):
    c = t["c"]; warm = t["id"] == "tungsten"
    white = (255, 246, 232) if warm else (255, 255, 255)
    rgb = hex2rgb
    s = {
     "backgroundDarkest": rgb(c["s0"]), "backgroundDarker": rgb(c["s1"]),
     "backgroundDark": rgb(c["s2"]), "backgroundDarkTransparent": rgb(c["s2"]) + (100,),
     "backgroundDarkHighlight": rgb(lighten(c["s2"], .05)),
     "backgroundLowlight": rgb(darken(c["s3"], .12)), "backgroundMidLowlight": rgb(darken(c["s3"], .06)),
     "background": rgb(c["s3"]), "backgroundAlt": rgb(darken(c["s3"], .08)), "backgroundHighlight": rgb(lighten(c["s3"], .05)),
     "backgroundRaisedLowlight": rgb(darken(c["s4"], .12)), "backgroundRaised": rgb(c["s4"]),
     "backgroundRaisedAlt": rgb(darken(c["s4"], .07)), "backgroundRaisedHighlight": rgb(lighten(c["s4"], .05)),
     "valueEditorBackgroundReadOnly": rgb(mix(c["s5"], c["s3"], .5)),
     "backgroundLightLowlight": rgb(darken(c["s5"], .12)), "backgroundLight": rgb(c["s5"]),
     "backgroundLightHighlight": rgb(lighten(c["s5"], .05)), "backgroundLighter": rgb(c["s6"]),
     "brightColor": rgb(c["accent"]), "brightColorTransparent": rgb(c["accent"]) + (100,),
     "foreground": rgb(c["fg"]), "foregroundFaded": rgb(c["fgFaded"]),
     "errorColor": rgb(c["error"]), "animatedColor": rgb(c["animated"]),
     "foregroundError": rgb(c["error"]), "foregroundWarning": rgb(c["warning"]),
     "foregroundInfo": rgb(c["info"]), "foregroundDebug": rgb(c["fgFaded"]),
     "tintLighterSubtle": white + (10,), "tintLighter": white + (20,), "tintLighterStrong": white + (40,),
     "tintLighterStronger": white + (100,),
     "tintDarkerSubtle": (0, 0, 0, 10), "tintDarker": (0, 0, 0, 20), "tintDarkerStrong": (0, 0, 0, 40),
     "tintDarkerStronger": (0, 0, 0, 70),
     "backgroundLightHighlightAdjoined": rgb(lighten(c["s5"], .03)),
     "backgroundDarkHighlightAdjoined": rgb(lighten(c["s4"], .04)),
     "inspectorSourceUpstream": white + (20,),
     "inspectorSourceEditScope": rgb(t["nodes"]["editScope"]) + (60,),
     "inspectorSourceDownstream": rgb(c["warning"]) + (104,),
    }
    # NEW keys this redesign introduces (need small _StyleSheet.py template edits, pure Python)
    new = {
     "brightColorForeground": rgb(c["accentFg"]), "brightColorHover": rgb(c["accentHover"]),
     "selectionBackground": rgb(c["selectionBg"]), "foregroundDisabled": rgb(c["fgDisabled"]),
     "borderColor": rgb(c["border"]), "playheadColor": rgb(c["playhead"]),
     "warningColor": rgb(c["warning"]), "animatedForeground": rgb(c["animatedFg"]),
    }
    return s, new

def theme_variables(t):
    r, sp = t["radius"], t["spacing"]
    return {
     "roundedCornerRadius": f'{r["rounded"]}px', "widgetCornerRadius": f'{r["widget"]}px',
     "controlCornerRadius": f'{r["control"]}px', "toolOverlayInset": "44px",
     "monospaceFontFamily": f'"{t["fontMono"]}", "Menlo", "Consolas", "Liberation Mono", monospace',
     # new
     "fontFamily": f'"{t["fontUI"]}"',
     "fontSize": f'{t["fontSize"]}px', "fontSizeSmall": f'{t["fontSmall"]}px', "fontSizeHeading": f'{t["fontHeading"]}px',
     "monospaceFontSize": f'{t["fontMonoSize"]}px',
     "tabTextTransform": t["tabCase"], "panelGap": f'{sp["panelGap"]}px',
    }

def standard_style(t):
    c = t["c"]
    return {
     "BackgroundColor": c["graphBg"], "SunkenColor": c["s1"], "RaisedColor": t["nodes"]["default"],
     "ForegroundColor": t["nodeText"], "HighlightColor": c["accent"], "ConnectionColor": t["plugs"]["default"],
     "AuxiliaryConnectionColor": mix(t["plugs"]["default"], c["graphBg"], .35), "AnimationCurveColor": c["fg"],
    }
