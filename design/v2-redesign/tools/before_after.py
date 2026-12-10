from kit import *
from PIL import Image
import os
R = "/workspace/gaffer-themes/v2-redesign"
os.makedirs(f"{R}/tools/ba", exist_ok=True)
old = Image.open(f"{R}/zz-classic.png" if os.path.exists(f"{R}/zz-classic.png") else f"{R}/tools/ba/old-full.png"); new = Image.open(f"{R}/02-hero-main-window.png")
crops = {"graph": (300, 718, 1520, 1298), "viewer": (0, 30, 1220, 650)}
for k, box in crops.items():
    old.crop(box).save(f"{R}/tools/ba/old-{k}.png"); new.crop(box).save(f"{R}/tools/ba/new-{k}.png")
old.save(f"{R}/tools/ba/old-full.png")

def pair(k, title, ol, nl):
    return (f'<h2 style="margin:40px 0 12px">{title}</h2><div class="row" style="gap:24px">'
            f'<div style="flex:1"><div class="note" style="margin-bottom:8px;min-height:44px"><b>BEFORE</b> · {ol}</div><img src="file://{R}/tools/ba/old-{k}.png" style="width:1220px;border-radius:8px;box-shadow:0 0 0 1px #333"></div>'
            f'<div style="flex:1"><div class="note" style="margin-bottom:8px;min-height:44px"><b style="color:{C["accent"]}">AFTER</b> · {nl}</div><img src="file://{R}/tools/ba/new-{k}.png" style="width:1220px;border-radius:8px;box-shadow:0 0 0 1px {C["accent"]}"></div></div>')

body = f'''<div class="kicker">GAFFER v2 · BEFORE / AFTER</div><h1>Stock Gaffer 1.6 vs v2 redesign</h1>
<div class="lede">Left: stock Gaffer recreated from the source defaults (GafferUI StandardStyle, ViewportGadget clear colour 0.26, the default node colours in Gaffer's startup files, and the Viewer _Toolbar layout). Right: v2. Same script, same selection (assignSkin), same camera, same panel layout. What changes isn't the colour: <b style="color:#e4e6e9">node anatomy, wire types, badges, LOD, overlays and viewer chrome.</b></div>
<div class="row" style="gap:24px;margin-top:26px">
<div style="flex:1"><div class="note" style="margin-bottom:8px;min-height:44px"><b>BEFORE</b> · full window</div><img src="file://{R}/tools/ba/old-full.png" style="width:1220px;border-radius:8px;box-shadow:0 0 0 1px #333"></div>
<div style="flex:1"><div class="note" style="margin-bottom:8px;min-height:44px"><b style="color:{C["accent"]}">AFTER</b> · full window</div><img src="file://{R}/02-hero-main-window.png" style="width:1220px;border-radius:8px;box-shadow:0 0 0 1px {C["accent"]}"></div></div>
{pair("graph", "Graph Editor at 100%",
      "Solid-fill nodes in 14 ad-hoc colours, selection recolours the whole node, every wire is the same grey, state is hidden (bypass is only a dim; error is a floating icon), no idea which node is viewed or where you are.",
      "Neutral body plus a category chip and wash, a selection ring, typed ports and wires with direction, an upstream path highlight, a badge rail (cached, expr, sheet, ctx, compute), FOCUS/EDIT flags, a bypass hatch, an inline error, a breadcrumb, a Tab bar and a minimap.")}
{pair("viewer", "Viewer, scene mode",
      "A strip of identical dropdowns, a 1px tool column, a resolution gate with no context, a crop window with no label, thin gizmo lines that vanish on bright renders, no render-state feedback.",
      "Grouped toolbar (camera, renderer, shading, edit target), a floating grouped tool rail, HUD chips (camera, render progress, selection), a dimmed gate with action safe, a labelled render region, chunky gizmos with a live Δ, a light gizmo with an exposure handle, a view cube and a tool options bar.")}
'''
shoot([("01-before-after", page(body), 2560, 1400, True)])
