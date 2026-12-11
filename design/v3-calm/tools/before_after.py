from kit import *
from PIL import Image
import huecount
R = "/workspace/gaffer-themes/v3-calm"; V2 = "/workspace/gaffer-themes/v2-redesign"
SRC = {"stock": f"{V2}/tools/ba/old-full.png", "v2": f"{V2}/02-hero-main-window.png", "v3": f"{R}/02-hero-main-window.png"}
crops = {"graph": (300, 718, 1340, 1298), "viewer": (0, 30, 1220, 650)}
for name, p in SRC.items():
    im = Image.open(p)
    for k, box in crops.items(): im.crop(box).save(f"{R}/tools/ba/{name}-{k}.png")
HUE = {"red": "#e05050", "orange": "#e08a30", "yellow": "#e0c840", "lime": "#a8d040", "green": "#50b060", "spring": "#40c090", "cyan": "#40c0d0", "azure": "#4a90e0", "blue": "#5060e0", "violet": "#8a60d8", "magenta": "#d050c0", "rose": "#e05090"}
res = {k: huecount.count(p, minpx=150) for k, p in SRC.items()}
res1500 = {k: huecount.count(p, minpx=1500) for k, p in SRC.items()}
LAB = {"stock": "Stock Gaffer 1.6", "v2": "v2 redesign", "v3": "v3 calm"}
def hue_card(k):
    pr, n, tot = res[k]
    chips = "".join(f'<span style="display:inline-flex;align-items:center;gap:6px;margin:3px 8px 3px 0;font-size:12px;color:{C["faded"]}"><i style="width:12px;height:12px;border-radius:3px;background:{HUE[h]};display:inline-block"></i>{h}</span>' for h, _ in pr)
    return (f'<div class="card" style="flex:1"><div style="display:flex;align-items:baseline;gap:12px"><b style="font-size:44px">{len(pr)}</b><span class="note">distinct hues outside the viewport · {res1500[k][0].__len__()} if you ignore slivers under 1,500 px</span></div>'
            f'<div style="margin-top:8px">{chips}</div><div class="note" style="margin-top:6px">{100*n/tot:.1f}% of the window chrome is chromatic</div></div>')
def col(k, ttl, note, w=786):
    return (f'<div style="flex:1"><div style="display:flex;align-items:baseline;gap:10px;margin-bottom:8px"><b style="font-size:20px;{"color:"+C["accent"] if k=="v3" else ""}">{ttl}</b><span class="note">{note}</span></div>'
            f'{{}}</div>')
def row(title, kind, notes, w=786):
    cells = ""
    for k in ("stock", "v2", "v3"):
        src = SRC[k] if kind == "full" else f"{R}/tools/ba/{k}-{kind}.png"
        cells += (f'<div style="flex:1"><div style="display:flex;align-items:baseline;gap:10px;margin-bottom:8px"><b style="font-size:19px;{"color:"+C["accent"] if k=="v3" else ""}">{LAB[k]}</b><span class="note">{notes[k]}</span></div>'
                  f'<img src="file://{src}" style="width:{w}px;border-radius:8px;box-shadow:0 0 0 1px {C["accent"] if k=="v3" else "#333"}"></div>')
    return f'<h2 style="margin:38px 0 12px">{title}</h2><div class="row" style="gap:22px">{cells}</div>'
body = f'''<div class="kicker">GAFFER v3 · CALM · BEFORE / AFTER</div><h1>Stock Gaffer · v2 · v3</h1>
<div class="lede">Same script, same selection (assignSkin), same camera, same panel layout. v2 fixed the structure but spent hue on almost everything. v3 keeps v2's anatomy, badges, LOD, breadcrumbs and viewer chrome and <b style="color:#e4e6e9">gives colour a job</b>: azure means selected, viewed or edited; red means error; amber means warning. Everything else is grey.</div>
{row("Full window", "full", dict(stock="14 node colours, blue selection", v2="structure, but a rainbow", v3="same structure, grey"))}
{row("Graph Editor", "graph", dict(stock="filled nodes, grey wires", v2="chips, 6 wire hues, coloured badges, tinted backdrops", v3="neutral nodes, glyphs, grey wires, mono badges"))}
{row("Viewer", "viewer", dict(stock="thin toolbar, 1px tool column", v2="HUD, amber region, yellow light gizmo, blue/green/amber chips", v3="mono HUD, white region, neutral gizmos, axes only"))}
<h2 style="margin:38px 0 12px">Hue count · everything outside the 3D viewport content</h2>
<div class="row" style="gap:22px">{"".join(f'<div style="flex:1"><b style="font-size:19px">{LAB[k]}</b><div style="margin-top:8px"></div>{hue_card(k)}</div>' for k in ("stock", "v2", "v3"))}</div>
<div class="note" style="margin-top:12px">Measured on the 2560×1440 hero frames: pixels with saturation ≥ 28% and value ≥ 28%, binned into twelve 30° hue families, excluding the viewport scene area (rendered image, gizmos, grid). A family counts when ≥ 150 px land in it. Greys, including the slightly cool Graphite neutrals, are not counted. By palette design: v2 defines ≈ 14 hue families (10 category colours, 7 plug colours, 4 status colours); v3 defines 3 (azure, red, amber) plus an optional, off-by-default set of 9 muted category tints.</div>'''
shoot([("01-before-after", page(body), 2560, 1400, True)])
