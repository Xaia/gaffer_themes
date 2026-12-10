import sys, re
sys.path.insert(0, "/workspace/gaffer-themes/tools")
import mockup as v1, themes as v1t
from kit import *
import viewer, graph_scene

def window(graph_inner_fn=None, viewer_fn=None, theme=None, title="v3 calm · Graph + Viewer", graph_bg=None):
    import copy
    t = theme or copy.deepcopy([x for x in v1t.THEMES if x["id"] == "graphite"][0])
    if theme is None:  # v3 calm: strip the remaining incidental hues from the chrome (animated=green, playhead=yellow, success=green)
        t["c"].update(animated="#383a40", animatedFg="#e4e6e9", playhead="#e4e6e9", success="#8f959e", info="#a2a6ad")
    html = v1.build_html(t)
    # remove the open Edit menu + menubar "open" state
    html = re.sub(r'<div class="menu abs".*?</div></body>', '</body>', html, flags=re.S)
    html = html.replace('<div class="item open">Edit</div>', '<div class="item">Edit</div>').replace("theme: " + t["name"], title)
    parts = html.split('<div class="pane abs')
    # parts[1]=viewer, parts[2]=graph (has 'focus'), parts[3]=node editor, parts[4]=hierarchy(+timeline...)
    gap = 4; mainTop = 36; viewH = 650; graphY = mainTop + viewH + gap; graphH = 1440 - 32 - 48 - 8 - viewH - gap
    pw = 1776
    vw, vh = pw - 2, viewH - 30 - 2
    vhtml, _ = viewer.scene_viewer(vw, vh) if viewer_fn is None else viewer_fn(vw, vh)
    viewer_pane = (f'" style="left:{gap}px;top:{mainTop}px;width:{pw}px;height:{viewH}px">'
                   + v1.tabs(["Viewer", "UV Inspector", "Local Jobs"]) + vhtml + '</div>\n    ')
    gw, gh = pw - 2, graphH - 30 - 2
    gin, _ = graph_scene.scene(w=gw, h=gh) if graph_inner_fn is None else graph_inner_fn(gw, gh)
    graph_pane = (f' focus" style="left:{gap}px;top:{graphY}px;width:{pw}px;height:{graphH}px">'
                  + v1.tabs(["Graph Editor", "Light Editor", "Render Pass Editor", "Attribute Editor", "Animation Editor", "Primitive Inspector", "Light Linking Editor"])
                  + svg(gw, gh, gin, bg=graph_bg or C["graph"], dots=graph_bg is None) + '</div>\n    ')
    html = parts[0] + '<div class="pane abs' + viewer_pane + '<div class="pane abs' + graph_pane + '<div class="pane abs' + parts[3] + '<div class="pane abs' + parts[4]
    html = html.replace("</style>", viewer.VCSS + "</style>", 1) if theme is None else html
    return html

if __name__ == "__main__":
    shoot([("02-hero-main-window", window(), 2560, 1440, False)])
