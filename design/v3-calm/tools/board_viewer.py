from kit import *
import viewer
from viewer import VCSS

def mk(n, x, y):
    return (f'<div style="position:absolute;left:{x-13}px;top:{y-13}px;width:26px;height:26px;border-radius:50%;background:#e4e6e9;color:#111;'
            f'font:800 13px Inter;display:flex;align-items:center;justify-content:center;z-index:20;box-shadow:0 0 0 3px rgba(0,0,0,.5)">{n}</div>')

def legend(items):
    return "".join(f'<div style="display:flex;gap:12px;margin:0 0 14px"><div style="flex:none;width:24px;height:24px;border-radius:50%;background:#e4e6e9;color:#111;font:800 12px Inter;display:flex;align-items:center;justify-content:center">{n}</div>'
                   f'<div><b style="font-size:13.5px">{t}</b> {"".join(f"<span class=\"tag t-{h}\">{ {"py":"Python","cpp":"C++","meta":"metadata"}[h] }</span>" for h in hs)}<div class="note" style="margin-top:3px">{d}</div></div></div>'
                   for n, t, d, hs in items)

def tb_anatomy(mode):
    groups = {"scene": [("Mode", 96), ("Camera", 228), ("Renderer", 330), ("Render ctl", 200), ("", 0), ("Shading", 300), ("", 0), ("Overlays · selection · expansion", 330), ("Inspect", 80), ("Edit target", 250)],
              }
    return ""

def scene_board():
    W, H = 1720, 960
    html, G = viewer.scene_viewer(W, H)
    gx, gy, gw, gh = G["gx"], G["gy"] + 40, G["gw"], G["gh"]
    sx, sy = gx + gw*0.5, gy + gh*0.5
    marks = [(1, 1143, 20), (2, 30, 40), (3, 390, 66), (4, W-400, 66), (5, W-78, 130), (6, gx+6, gy+16), (7, gx+gw*0.30+210, gy+gh*0.14-17),
             (8, sx+150, sy-130), (9, gx+gw*0.2-56, gy+gh*0.16-50), (10, 80, H-78), (11, W/2-345, H-32), (12, W-190, H-60)]
    wrap = f'<div style="position:relative;width:{W}px;height:{H}px;border-radius:10px;overflow:hidden;box-shadow:0 0 0 1px {C["border"]}">{html}{"".join(mk(*m) for m in marks)}</div>'
    items = [(1, "Grouped toolbar", "Neutral segments in reading order. The active renderer is a raised grey segment, not a colour; only the live-render dot is azure. Every widget is still a plug on SceneView, placed with <code>toolbarLayout:section/index/divider</code>.", ["meta", "py"]),
             (2, "Floating tool rail", "Grouped clusters; the active tool is the only filled azure button in the whole viewer chrome.", ["py"]),
             (3, "Camera HUD", "Camera, lens, resolution and frame always visible on translucent chips. Click the camera to switch.", ["cpp", "py"]),
             (4, "Render progress", "The one live indicator: an azure progress bar while computing, then it goes grey when done. Renderer, spp and time come from the InteractiveRender message stream.", ["py"]),
             (5, "View cube", "Click a face to snap the view, drag to orbit, home to frame all. The gnomon (12) stays for orientation.", ["cpp"]),
             (6, "Gate with dimmed outside", "Film gate at the render aspect, outside darkened 45%, action-safe dashed. It extends today's CameraOverlay.", ["cpp"]),
             (7, "Render region badge", "Crop region is a white dashed frame with 8 handles and a light coordinate badge, so you always know an IPR is cropped. No amber.", ["cpp"]),
             (8, "Gizmo + live delta", "Muted standard axis colours (X #c5625c, Y #6fa66f, Z #5f88c6) with dark under-strokes so they read on any render. The live Δ readout appears while dragging.", ["cpp"]),
             (9, "Light gizmo", "Rect light drawn at its true size in neutral light grey, with a direction arrow and a draggable exposure handle (LightTool).", ["cpp"]),
             (10, "Selection path", "Full location of the primary selection plus stats. Click a path segment to select its ancestor.", ["py"]),
             (11, "Tool options bar", "Per-tool settings (orientation, snapping, edit target) in a contextual bar (Blender). The edit-scope target is a neutral field, not a blue swatch.", ["py"]),
             (12, "Gnomon", "Existing GnomonGadget, restyled with stronger axis colours and labels.", ["cpp"])]
    body = f'''<div class="kicker">GAFFER v3 · CALM · VIEWER · BOARD 6</div><h1>Viewer, scene mode</h1>
    <div class="lede">Gaffer's viewer chrome today is a thin strip of same-looking dropdowns and a tool column, with almost no state on screen. v3 keeps the v2 "glass cockpit" layout and removes the colour: <b style="color:#e4e6e9">HUD chips are monochrome, the render region is a neutral white dashed frame, light gizmos are neutral, and only the axes (muted XYZ red/green/blue), the active tool and the selection outline carry a hue.</b> The picture is the colourful thing.</div>
    <div class="row" style="margin-top:28px;gap:26px;align-items:flex-start"><div>{wrap}</div><div class="card" style="flex:1">{legend(items)}
    <div class="steal"><b>Steal from:</b> Solaris/Karma (renderer switch and render HUD), Blender (tool options bar, muted axis colours), Maya (view cube), Katana (monitor), Linear (colour only for state).</div></div></div>'''
    return page(body, VCSS)

def image_board():
    W, H = 1720, 960
    html = viewer.image_viewer(W, H)
    marks = [(1, 480, 56), (2, 770, 56), (3, 503, 261), (4, 905, 204), (5, 860, 415), (6, 1190, 480), (7, 1440, 104), (8, 40, H-21)]
    wrap = f'<div style="position:relative;width:{W}px;height:{H}px;border-radius:10px;overflow:hidden;box-shadow:0 0 0 1px {C["border"]}">{html}{"".join(mk(*m) for m in marks)}</div>'
    items = [(1, "Compare mode segment", "Off · Wipe · Over · Difference · Side by side, mapped onto ImageView <code>compare.mode</code>. Difference shows |A−B| with a heat ramp.", ["py"]),
             (2, "B source", "B picks any Catalogue image or a node output (<code>compare.image</code> / <code>catalogueOutput</code>). ⇄ swaps A and B.", ["py"]),
             (3, "A / B tags", "A and B labels sit on the image, with a source and timestamp, so you never wonder which side is which.", ["cpp"]),
             (4, "Wipe handle", "Drag the line to move it, drag the knob to rotate it (<code>compare.wipe</code>). The centre knob keeps an 32px hit area.", ["cpp"]),
             (5, "Pixel crosshair", "Hover-follows by default; click pins a numbered sample (ColorInspectorTool already supports pinned inspectors).", ["cpp"]),
             (6, "Pixel inspector card", "Floating card, offset from the cursor, with A / B / Δ for RGBA, swatches and HSV/Y. Shift-drag averages an area.", ["py"]),
             (7, "Pinned samples + histogram", "Pins persist per Viewer and show A values. Luminance histogram of A.", ["py"]),
             (8, "Image strip", "Nuke-style strip: channel soloing (R/G/B/A/L chips map to <code>soloChannel</code>), exposure and gamma with scrub sliders, display/view/look (OCIO), a clip warning with zebra, and resolution, proxy, zoom and fps on the right.", ["py"])]
    # compare modes thumbnails
    def thumb(mode):
        o = f'<rect width="230" height="110" rx="6" fill="#2b2b2b"/>'
        A = '<circle cx="115" cy="55" r="34" fill="#c99a80"/>'; B = '<circle cx="115" cy="55" r="34" fill="#9aa1ab"/>'
        if mode == "Wipe": o += f'<clipPath id="tw"><rect width="128" height="110"/></clipPath>{B}<g clip-path="url(#tw)">{A}</g><line x1="128" y1="0" x2="128" y2="110" stroke="#fff" stroke-width="2"/>'
        elif mode == "Over": o += B + f'<g opacity=".5">{A}</g>'
        elif mode == "Difference": o += '<circle cx="115" cy="55" r="34" fill="#111"/><path d="M90,40 a34,34 0 0 1 40,-14" stroke="#ff6b3d" stroke-width="7" fill="none"/><circle cx="104" cy="44" r="5" fill="#ffd23d"/>'
        else: o += '<circle cx="60" cy="55" r="30" fill="#c99a80"/><circle cx="172" cy="55" r="30" fill="#9aa1ab"/><line x1="115" y1="0" x2="115" y2="110" stroke="#555"/>'
        return f'<div><svg width="230" height="110">{o}</svg><div class="note" style="text-align:center;margin-top:4px">{mode}</div></div>'
    th = '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:8px 0 18px">' + "".join(thumb(m) for m in ["Wipe", "Over", "Difference", "Side by side"]) + "</div>"
    body = f'''<div class="kicker">GAFFER v2 · VIEWER · BOARD 7</div><h1>Viewer, image mode: A/B wipe and pixel inspector</h1>
    <div class="lede">The image viewer should feel like Nuke's: compare is one click away, and pixel values are under the cursor, not in a separate panel. Every control here maps onto an existing ImageView plug, so this is mostly a Python layout job.</div>
    <div class="row" style="margin-top:28px;gap:26px;align-items:flex-start"><div>{wrap}</div><div class="card" style="flex:1"><h2>Compare modes</h2>{th}{legend(items)}
    <div class="steal"><b>Steal from:</b> Nuke (viewer strip, wipe, A/B input buffers), RV (pinned samples), DJV and mrViewer (Difference mode), Resolve (floating scopes).</div></div></div>'''
    return page(body, VCSS)

def overlays_board():
    def cell(t, inner, d, hs, w=780, h=380):
        tags = "".join(f'<span class="tag t-{x}">{ {"py":"Python","cpp":"C++","meta":"metadata"}[x] }</span>' for x in hs)
        return (f'<div class="card g" style="padding:0;overflow:hidden"><div style="padding:14px 18px 10px;display:flex;justify-content:space-between"><b style="font-size:15px">{t}</b><span>{tags}</span></div>'
                f'<div style="position:relative;width:{w}px;height:{h}px;background:{C["viewer"]};margin:0 auto;overflow:hidden">{inner}</div><div class="note" style="padding:12px 18px 18px">{d}</div></div>')
    # 1 gizmos trio
    rot = (f'<g transform="translate(400,190)"><circle r="78" fill="none" stroke="#000" stroke-opacity=".4" stroke-width="7"/><ellipse rx="78" ry="26" fill="none" stroke="#e05a5a" stroke-width="3.2"/>'
           f'<ellipse rx="26" ry="78" fill="none" stroke="#6cc06c" stroke-width="3.2"/><circle r="78" fill="none" stroke="#5b8fe0" stroke-width="3.2"/><circle r="92" fill="none" stroke="#ddd" stroke-opacity=".5" stroke-width="1.5"/>'
           f'<path d="M0,-78 A78,78 0 0 1 67,-40 L0,0 Z" fill="#5b8fe0" fill-opacity=".22"/><text x="20" y="-90" font-size="11.5" font-family="{MONO}" fill="#e4e6e9">rz +32.0°</text></g>')
    sc = "".join(f'<line x1="640" y1="210" x2="{640+dx}" y2="{210+dy}" stroke="{c}" stroke-width="3.2"/><rect x="{640+dx-7}" y="{210+dy-7}" width="14" height="14" fill="{c}"/>' for dx, dy, c in [(90, 14, "#e05a5a"), (0, -90, "#6cc06c"), (-56, 44, "#5b8fe0")])
    gz = svg(780, 380, viewer.translate_gizmo(150, 220, 95) + rot + sc + '<rect x="633" y="203" width="14" height="14" fill="#fff"/>' +
             f'<text x="90" y="352" font-size="12" fill="{C["faded"]}">Translate</text><text x="370" y="352" font-size="12" fill="{C["faded"]}">Rotate</text><text x="610" y="352" font-size="12" fill="{C["faded"]}">Scale</text>')
    # 2 light gizmos
    lg = f'<g stroke="#f0d78a" fill="none" stroke-width="1.8">'
    lg += f'<g transform="translate(150,150) rotate(-20)"><rect x="-50" y="-28" width="100" height="56" fill="#f0d78a" fill-opacity=".08"/><line x1="0" y1="0" x2="0" y2="80" stroke-dasharray="4 3"/><path d="M-6,72 L0,86 L6,72" fill="#f0d78a" stroke="none"/></g>'
    lg += f'<circle cx="390" cy="150" r="20"/><path d="M370,150 L330,290 M410,150 L450,290" stroke-dasharray="4 3"/><ellipse cx="390" cy="290" rx="62" ry="14"/><ellipse cx="390" cy="290" rx="44" ry="10" stroke-opacity=".5"/>'
    lg += f'<circle cx="640" cy="150" r="24"/>' + "".join(f'<line x1="{640+30*math.cos(a)}" y1="{150+30*math.sin(a)}" x2="{640+44*math.cos(a)}" y2="{150+44*math.sin(a)}"/>' for a in [i*math.pi/4 for i in range(8)]) + '</g>'
    lg += (f'<circle cx="208" cy="250" r="6" fill="#f0d78a"/><text x="220" y="254" font-size="11" font-family="{MONO}" fill="#f0d78a">exposure 3.50</text>'
           f'<circle cx="452" cy="290" r="6" fill="#f0d78a"/><text x="462" y="294" font-size="11" font-family="{MONO}" fill="#f0d78a">cone 32°</text><circle cx="433" cy="290" r="4" fill="none" stroke="#f0d78a"/><text x="350" y="324" font-size="11" font-family="{MONO}" fill="#f0d78a">penumbra 6°</text>'
           f'<text x="600" y="230" font-size="11" font-family="{MONO}" fill="#f0d78a">radius 0.25</text>'
           f'<text x="110" y="352" font-size="12" fill="{C["faded"]}">Rect</text><text x="370" y="352" font-size="12" fill="{C["faded"]}">Spot</text><text x="620" y="352" font-size="12" fill="{C["faded"]}">Sphere</text>')
    lgs = svg(780, 380, lg)
    # 3 HUD + view cube
    hud = (f'<div class="hud" style="left:18px;top:18px"><span><b>shotCam</b></span><span class="k mono">35mm · f/2.8</span><span class="k mono">2048×858</span><span class="mono">frame <b>1042</b></span></div>'
           f'<div class="hud" style="left:18px;top:62px;gap:12px"><span class="dotg"></span><span>RenderMan XPU</span><span style="width:120px;height:5px;border-radius:3px;background:#2e3034;position:relative;display:inline-block"><span style="position:absolute;left:0;top:0;bottom:0;width:34%;background:{C["accent"]};border-radius:3px"></span></span><span class="mono">34%</span><span class="k mono">22/64 spp</span></div>'
           f'<div class="hud" style="left:18px;top:106px;gap:10px"><span style="width:8px;height:8px;border-radius:50%;background:{C["warning"]}"></span><span>Cycles</span><span class="k">paused · scene changed — click to resume</span></div>'
           f'<div class="hud" style="left:18px;top:150px;gap:10px"><span style="width:8px;height:8px;border-radius:50%;background:{C["error"]}"></span><span>RenderMan</span><span class="k">license error — see Messages</span></div>'
           f'<div class="hud" style="left:18px;bottom:18px"><span class="mono"><span class="k">/world/</span>creature/<b>body</b></span><span class="k">· 1 selected</span></div>'
           f'<div style="position:absolute;left:0;top:0">{svg(780, 380, viewer.view_cube(620, 40, 96) + viewer.gnomon(660, 330))}</div>')
    # 4 crop region
    cr, Gc = viewer.scene_svg(780, 380, gate=True, gizmo=False, crop=True, rendered=True)
    crop = f'<div style="position:absolute;left:0;top:0">{svg(780, 380, cr)}</div>'
    # 5 light linking
    ll, Gl = viewer.scene_svg(780, 380, gate=True, gizmo=False, crop=False, lightlink=True, rendered=True)
    llh = (f'<div style="position:absolute;left:0;top:0">{svg(780, 380, ll)}</div>'
           f'<div class="hud" style="left:14px;top:14px;flex-direction:column;align-items:stretch;gap:5px"><b>Light linking · keyLight</b>'
           f'<span style="display:flex;gap:8px;align-items:center"><span style="width:10px;height:10px;border:2px solid {C["success"]};border-radius:2px"></span>linked · 2</span>'
           f'<span style="display:flex;gap:8px;align-items:center"><span style="width:10px;height:10px;background:repeating-linear-gradient(45deg,#000 0 2px,#666 2px 4px);border-radius:2px"></span>excluded · 1  <span class="k">/world/creature/eyes</span></span></div>')
    # 6 inspector card
    insp = (f'<div style="position:absolute;inset:0;background:radial-gradient(circle at 30% 40%,#8a6b58,#2a201b 60%)"></div>'
            f'<div class="hud" style="left:290px;top:24px;flex-direction:column;align-items:stretch;gap:0;padding:0;width:460px;white-space:normal;background:rgba(28,29,32,.94)">'
            f'<div style="display:flex;justify-content:space-between;padding:10px 12px;border-bottom:1px solid {C["border"]}"><b>/world/lights/keyLight</b><span class="k">Inspect · light</span></div>'
            + "".join(f'<div style="display:grid;grid-template-columns:110px 1fr 160px;gap:8px;align-items:center;padding:7px 12px;border-bottom:1px solid {C["border"]}"><span class="k">{a}</span><span class="fld" style="{st}">{v}</span><span class="k" style="font-size:11px">{s}</span></div>'
                      for a, v, s, st in [("exposure", "3.50", "◆ lookdevEdits", "background:#2f5a8a"), ("intensity", "1.00", "keyLight (source)", ""), ("color", "1.00 0.94 0.86", "◆ lookdevEdits", "background:#2f5a8a"),
                                          ("enableShadows", "on", "keyLight (source)", ""), ("lightGroup", "key", "Spreadsheet · shot 1042", "background:#5a4a1e")])
            + f'<div style="padding:8px 12px" class="k">Colour of the value = where it is authored. Click the source to jump to the node.</div></div>')
    cells = [cell("Transform gizmos", f'<div style="position:absolute">{gz}</div>', "Thicker axes with a dark under-stroke so they read on bright renders, a constant screen size (<code>Handle::setRasterScale</code>), arc fills while rotating and live numeric readouts.", ["cpp"]),
             cell("Light gizmos", f'<div style="position:absolute">{lgs}</div>', "Each light shows its real shape with handles you can drag: exposure, cone and penumbra, radius. Values are labelled while hovered (LightTool, LightPositionTool).", ["cpp"]),
             cell("HUD states and view cube", hud, "The render HUD has states for running, paused/stale and error, and links to the Messages panel. The view cube and gnomon sit together top-right and bottom-right.", ["py", "cpp"]),
             cell("Crop / render region", crop, "Explicit amber region with 8 handles and a coordinate badge. Pixels outside the region stay dimmed so you know they are stale (CropWindowTool).", ["cpp"]),
             cell("Light-linking overlay", llh, "Pick a light and the scene shows what it lights: linked objects get a green outline, excluded ones are hatched, with rays to each. This is the most-asked-for lookdev overlay, built on <code>SceneAlgo::linkedObjects</code>.", ["py", "cpp"]),
             cell("Inspector card", insp, "Today's _SceneViewInspector, redesigned as a floating card. It shows where each value comes from (source node, edit scope or spreadsheet), colour-coded with the same Edit-scope colour as the toolbar.", ["py"])]
    grid = '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:28px">' + "".join(cells) + "</div>"
    body = f'''<div class="kicker">GAFFER v2 · VIEWER · BOARD 8</div><h1>Viewer overlays</h1>
    <div class="lede">Overlays follow one rule: <b style="color:#e4e6e9">a translucent chip if it is information, a solid colour if you can grab it</b>. Gizmos are saturated, with dark under-strokes. HUD chips are 72% black glass. The render region is amber, which is reserved for "this limits your render".</div>
    {grid}'''
    return page(body, VCSS)

if __name__ == "__main__":
    shoot([("08-viewer-scene", scene_board(), 2560, 1200, True)])
