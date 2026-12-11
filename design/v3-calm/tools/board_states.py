from kit import *

def cell(title, svgc, hook, note=""):
    tags = "".join(f'<span class="tag t-{t}">{ {"meta":"metadata","py":"Python","cpp":"C++"}[t] }</span>' for t in hook)
    return (f'<div class="card g" style="padding:0;overflow:hidden"><div style="padding:14px 16px 0;display:flex;justify-content:space-between;align-items:center">'
            f'<b style="font-size:14px">{title}</b><span>{tags}</span></div>{svgc}<div class="note" style="padding:0 16px 14px;min-height:40px">{note}</div></div>')

def one(**kw):
    w = kw.pop("cw", 560); h = kw.pop("ch", 150)
    extra = kw.pop("extra", "")
    n, P = node(150, 58, **kw)
    return svg(w, int(h*1.12), f'<g transform="translate(-60,-22) scale(1.35)">{n + extra}</g>', bg=C["graph"])

def states():
    A = dict(name="assignSkin", cat="look", icon_name="brush", typ="ShaderAssignment", w=220, left="shader", right="filter")
    hov_extra = (f'<rect x="250" y="28" width="16" height="0"/><g transform="translate(270,22)"><rect width="150" height="22" rx="5" fill="{C["fg"]}"/>'
                 f'<text x="8" y="15" font-size="11" fill="#15171a">in · ScenePlug · ← world</text></g>'
                 f'<rect x="250" y="54" width="20" height="8" rx="4" fill="{PLUG["scene"][0]}" stroke="#fff" stroke-width="1.2"/>')
    cells = [
     cell("Normal", one(**A), ["cpp"], "Neutral body, glyph for type, port shape for plug type."),
     cell("Hover", one(**A, state=("hover",), extra=hov_extra), ["cpp"], "Body lifts +4%, the border lightens and the port under the cursor grows to 20×8 with its label."),
     cell("Selected", one(**A, state=("selected",)), ["cpp"], "2px accent ring at a 4px offset. Fill and glyph are untouched."),
     cell("Focus · being viewed", one(name="ipr", cat="task", icon_name="ipr", typ="InteractiveRender", w=220, outs=(), state=("focus",), badges=("compute",)), ["cpp", "py"],
          "FOCUS is a filled azure flag. The Viewer and all unpinned editors follow it, as today."),
     cell("Being edited", one(name="keyLight", cat="source", icon_name="light", typ="PxrRectLight", w=220, ins=(), state=("editing",)), ["py", "cpp"],
          "EDIT is an azure outline flag: a pinned Node Editor shows this node."),
     cell("Focus + selected + edited", one(name="keyLight", cat="source", icon_name="light", typ="PxrRectLight", w=220, ins=(), state=("focus", "editing", "selected")), ["cpp"],
          "Flags stack left to right and never overlap the label."),
     cell("Disabled / bypassed", one(name="pruneProxy", cat="scene", icon_name="prune", typ="Prune", w=220, state=("disabled",), badges=("bypass",), right="filter"), ["cpp"],
          "Neutral hatch, struck-through name, a dimmed glyph and a dashed pass-through wire, so you can see the scene flows straight through. No colour: grey is what “off” looks like."),
     cell("Error", one(name="Outputs", cat="globals", icon_name="monitor", w=220, state=("error",), badges=("error",), err="beauty: unknown display driver \"it_preview\"", ch=180), ["cpp"],
          "Red ring and badge, plus an inline error strip at zoom ≥ 75%. Red is reserved for errors."),
     cell("Inactive in context", one(**A, state=("inactive",)), ["cpp"],
          "ContextTracker already knows this. v3 dims the node to 42% so the active branch reads at a glance."),
     cell("Computing", one(**A, badges=("compute",), extra=f'<rect x="{150+110-10}" y="{58+40-5}" width="20" height="10" rx="5" fill="none" stroke="{C["accent"]}" stroke-width="2"/>'), ["cpp"],
          "The spinner is the one badge that uses the accent, because it is the only live one. Fed by a new compute monitor."),
     cell("Cached", one(**A, badges=("cached",)), ["cpp", "py"], "The last evaluation was served from the hash cache. Only shown when the perf overlay is on."),
     cell("Performance heat", one(name="creatureAsset", cat="source", icon_name="file", typ="SceneReader", w=220, ins=(), perf=("212 ms", .9)), ["py", "cpp"],
          "Grey bar and ms readout from PerformanceMonitor. It turns warning amber only for the hot nodes (> 60% of the slowest)."),
     cell("Expression-driven", one(name="keyLight", cat="source", icon_name="light", typ="PxrRectLight", w=220, ins=(), badges=("expr",)), ["py", "cpp"], "Any plug fed by an Expression: a mono ƒ glyph."),
     cell("Spreadsheet-driven", one(name="renderSettings", cat="globals", icon_name="sliders", typ="StandardOptions", w=220, badges=("sheet",)), ["py", "cpp"], "Any plug fed by a Spreadsheet row: a mono grid glyph."),
     cell("Animated", one(name="shotCam", cat="source", icon_name="camera", typ="Camera", w=220, ins=(), badges=("anim",)), ["py", "cpp"], "Any plug with an Animation curve: a mono diamond."),
     cell("Context variables", one(name="renderSettings", cat="globals", icon_name="sliders", typ="StandardOptions", w=220, badges=("ctx",)), ["py", "cpp"],
          "Sets context (ContextVariables, TimeWarp) or reads ${vars} in its plugs. Hover lists them."),
     cell("Referenced / read-only", one(name="creatureRig", cat="box", icon_name="box", typ="Reference · rig_v004.grf", w=240, badges=("ref", "lock")), ["py", "cpp"], "Reference nodes and MetadataAlgo.readOnly."),
     cell("Bookmarked", one(name="renderSettings", cat="globals", icon_name="sliders", typ="StandardOptions", w=220, bookmark=1), ["cpp"],
          "Numeric bookmark chip on the corner (keys 1–9 already exist in GraphBookmarksUI)."),
     cell("Overflow", one(name="renderSettings", cat="globals", icon_name="sliders", typ="StandardOptions", w=220, badges=("error", "sheet", "ctx"),
          extra=f'<rect x="{150+220-82}" y="{58+12}" width="22" height="16" rx="4" fill="{C["s5"]}"/><text x="{150+220-71}" y="{58+24}" text-anchor="middle" font-size="10" font-weight="700" fill="{C["fg"]}">+2</text>'), ["cpp"],
          "At most 3 badges. Priority: error > bypass > compute > driven > ctx > info. The rest collapse to +N."),
     cell("Drag source", one(**A, state=("selected",), extra=f'<path d="M260,98 C260,130 390,110 420,140" stroke="{PLUG["scene"][0]}" stroke-width="2.4" fill="none" stroke-dasharray="6 4"/><circle cx="420" cy="140" r="5" fill="{PLUG["scene"][0]}"/>', ch=175), ["cpp"],
          "The port you drag from stays lit. The live wire is dashed until it snaps to a target."),
    ]
    grid = '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:28px">' + "".join(cells) + "</div>"
    # badge legend
    rows = [("error", "Error", "ErrorGadget (exists) → moved into rail", "cpp"), ("bypass", "Disabled / bypass", "DependencyNode::enabledPlug() == False", "cpp"),
            ("compute", "Computing", "NEW ComputeMonitor → per-node in-flight count", "cpp"), ("cached", "Cached", "PerformanceMonitor hash-cache hits", "py"),
            ("expr", "Expression", "any input plug with source node Gaffer.Expression", "py"), ("sheet", "Spreadsheet", "any input from Gaffer.Spreadsheet.out", "py"),
            ("anim", "Animated", "Animation.isAnimated( plug )", "py"), ("ctx", "Context", "ContextVariables / ContextQuery / ${var} in string plugs", "py"),
            ("view", "Focus (viewed)", "ScriptNode.getFocus()", "py"), ("edit", "Edited", "NodeEditor instances with pinned nodeSet", "py"),
            ("ref", "Reference", "isinstance( node, Gaffer.Reference )", "py"), ("lock", "Read-only", "MetadataAlgo.readOnly( node )", "py"), ("1", "Bookmark", "MetadataAlgo.getNumericBookmark", "py")]
    leg = '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:6px 30px">' + "".join(
        f'<div style="display:flex;align-items:center;gap:12px;height:30px"><svg width="22" height="22">{badge(k, 11, 11, 9)}</svg><b style="width:130px;font-size:13px">{t}</b><span class="note" style="flex:1">{d}</span><span class="tag t-{h}">{ {"py":"Python","cpp":"C++"}[h] } data</span></div>' for k, t, d, h in rows) + "</div>"
    body = f'''<div class="kicker">GAFFER v3 · CALM · GRAPH EDITOR · BOARD 2</div><h1>Node and badge states</h1>
    <div class="lede">Same states as v2, with the hue taken out. Each state has one visual channel: ring for selection (azure) and error (red), flag for focus and edit (azure), hatch for bypass, opacity for context, and a monochrome glyph for every data fact. All badge data is computed in Python and handed to C++ through one new metadata key, <code>nodeGadget:badges</code>, so studios can add their own (for example "published", "out of date" or "cache on farm") without touching C++.</div>
    {grid}
    <div class="card" style="margin-top:28px"><h2>Badge legend · data source</h2>{leg}
    <div class="steal"><b>Steal from:</b> Houdini (flag glyphs), Linear (colour only when something needs you), Nuke (bypass hatch), Katana (edited/viewed markers).</div></div>'''
    return page(body)

if __name__ == "__main__":
    shoot([("04-graph-node-states", states(), 2560, 1200, True)])
