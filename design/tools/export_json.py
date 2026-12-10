import json, os
from themes import *
OUT = "/workspace/gaffer-themes/tokens"
os.makedirs(OUT, exist_ok=True)
NODE_TARGETS = {
 "sceneProcessor": ["GafferScene.SceneProcessor"], "sceneElementProcessor": ["GafferScene.SceneElementProcessor"],
 "globalsProcessor": ["GafferScene.GlobalsProcessor"], "transform": ["GafferScene.Transform", "GafferScene.Constraint"],
 "task": ["GafferDispatch.TaskNode"], "subGraph": ["Gaffer.SubGraph", "Gaffer.BoxIO"], "editScope": ["Gaffer.EditScope"],
 "expression": ["Gaffer.Expression", "Gaffer.Random", "Gaffer.RandomChoice", "Gaffer.Animation"], "spreadsheet": ["Gaffer.Spreadsheet"],
 "shader": ["GafferScene.Shader (fallback; see doc - per-shader key '<type>:<name>')"], "backdrop": ["Gaffer.Backdrop"],
 "default": ["StandardStyle.RaisedColor (no metadata)"],
}
PLUG_TARGETS = {
 "scene": "GafferScene.ScenePlug", "filter": "GafferScene.FilterPlug", "task": "GafferDispatch.TaskNode.TaskPlug",
 "float": "Gaffer.FloatPlug", "int": "Gaffer.IntPlug", "color": "Gaffer.Color3fPlug", "v3f": "Gaffer.V3fPlug",
 "string": "Gaffer.StringPlug", "bool": "Gaffer.BoolPlug", "shader": "shader output plugs (Shader 'out'; register per shader type)",
 "default": "StandardStyle.ConnectionColor",
}
f3 = lambda h: list(lin3(h))
for t in THEMES:
    sc, new = style_colors(t)
    ss = standard_style(t)
    c = t["c"]
    doc = {
     "$schema": "gaffer-theme/1", "id": t["id"], "name": t["name"], "pitch": t["pitch"],
     "sourceVerifiedAgainst": "GafferHQ/gaffer main @ 3cce433 (2026-12-09)",
     "typography": {"uiFamily": t["fontUI"], "monoFamily": t["fontMono"], "glFontFile": t["fontGL"],
                    "sizePx": {"body": t["fontSize"], "small": t["fontSmall"], "heading": t["fontHeading"], "mono": t["fontMonoSize"]},
                    "weights": {"body": 400, "label": 500, "heading": 600}, "tabs": {"textTransform": t["tabCase"], "letterSpacing": t["tabTracking"],
                    "family": t["fontMono"] if t["tabCase"] == "uppercase" else t["fontUI"]}},
     "shape": {"radiusPx": t["radius"], "borderStyle": t["borderStyle"], "borderWidthPx": 1, "focusRing": "1px brightColor"},
     "spacing": t["spacing"],
     "palette": {k: {"hex": v} for k, v in c.items()},
     "nodes": {k: {"hex": v, "metadataTargets": NODE_TARGETS[k], "labelContrast": round(contrast(t["nodeText"], v), 2)} for k, v in t["nodes"].items()},
     "nodeText": t["nodeText"],
     "plugs": {k: {"hex": v, "target": PLUG_TARGETS[k]} for k, v in t["plugs"].items()},
     "states": {
       "hover": {"widgetBackground": lighten(c["s4"], .06), "fieldBackground": lighten(c["s5"], .06), "nodeBorderLighten": 0.22, "wireLighten": 0.25},
       "selected": {"accent": c["accent"], "textOnAccent": c["accentFg"], "rowFill": c["selectionBg"], "nodeRing": {"color": c["accent"], "widthPx": 2.5, "offsetPx": 4}, "nodeFillLighten": 0.10, "wire": {"color": c["accent"], "widthPx": 2.6, "haloAlpha": 0.28}},
       "focus": {"fieldBorder": c["accent"], "focusNodeFrame": c["focus"]},
       "error": {"color": c["error"], "fieldFill": mix(c["s5"], c["error"], .22), "fieldBorder": c["error"]},
       "animated": {"fill": c["animated"], "text": c["animatedFg"]},
       "disabled": {"text": c["fgDisabled"], "nodeRule": "Gaffer colorForState: lerp(color, 0.26 grey, 0.75); proposal: lerp toward graphBg"},
     },
     "gaffer": {
       "_StyleSheet._styleColors": {k: list(v) for k, v in sc.items()},
       "_StyleSheet._styleColors.newKeys": {k: list(v) for k, v in new.items()},
       "_StyleSheet._themeVariables": theme_variables(t),
       "StandardStyle.Color": {k: {"hex": v, "rgb": f3(v)} for k, v in ss.items()},
       "StandardStyle.fonts": {"LabelText": t["fontGL"], "BodyText": t["fontGL"].replace("-Medium", "-Regular").replace("-Bold", "-Regular")},
       "Metadata": {
         "nodeGadget:color": {tgt: f3(t["nodes"][k]) for k, tgts in NODE_TARGETS.items() for tgt in tgts if not tgt.startswith(("StandardStyle", "GafferScene.Shader"))},
         "nodule:color": {tgt: f3(t["plugs"][k]) for k, tgt in PLUG_TARGETS.items() if "." in tgt and not tgt.startswith(("StandardStyle", "shader"))},
         "connectionGadget:color": {tgt: f3(t["plugs"][k]) for k, tgt in PLUG_TARGETS.items() if "." in tgt and not tgt.startswith(("StandardStyle", "shader"))},
         "shaderNodeFallback": f3(t["nodes"]["shader"]), "shaderPlugColor": f3(t["plugs"]["shader"]),
       },
       "hardcodedPython": {
         "GafferUI/Slider.py": {"positionFill": c["accent"], "positionFillDisabled": c["s6"], "outline": c["s0"]},
         "GafferUI/Timeline.py": {"frameIndicator": c["playhead"], "frameIndicatorDisabled": c["fgDisabled"]},
         "GafferUI/ColorSwatch.py": {"highlightBorder": c["accent"], "errorBorder": c["error"]},
       },
       "cppOnly": {
         "ViewportGadget.clearColor.graphEditor": c["graphBg"], "ViewportGadget.clearColor.viewer": c["viewerBg"],
         "StandardStyle.focusRegionColor": c["focus"], "StandardStyle.connectionWidthPx": {"normal": 1.8, "selected": 2.6},
         "StandardStyle.nodeCornerRadiusPx": t["radius"]["node"], "StandardStyle.disabledBlendTarget": c["graphBg"],
       },
     },
    }
    json.dump(doc, open(f"{OUT}/{t['id']}.json", "w"), indent=2)
print(os.listdir(OUT))
