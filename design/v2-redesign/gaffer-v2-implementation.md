# Gaffer v2: Graph Editor and Viewer redesign, implementation plan

This is a guide for a coding agent. It goes with the boards in this folder (`01`–`11`). It assumes the Graphite tokens from v1 (`../tokens/graphite.json`, `../reference/startup/gui/zzTheme.py`).
Source references are to the Gaffer checkout in `../src-gaffer` (commit `3cce433`).

**Legend.** Change type: **M** = metadata or startup file only · **Py** = Python UI · **C++** = gadget, style or GL code.
Effort: **S** ≤ 1 day · **M** 2–4 days · **L** 1–2 weeks (one experienced Gaffer dev).

---

## 0. Ground rules

1. **No forks of core behaviour.** Everything is either opt-in metadata, a new `Style` render path, or a Python layout change. The stock look must stay available behind one switch, `GAFFER_UI_V2=0`.
2. **One visual channel per state** (board 04): ring = selection or error · flag = focus or edit · hatch = bypass · opacity = context-inactive · badge rail = data facts · port colour = plug type.
3. **Raster-space sizes.** Badges, flags, backdrop titles at Far LOD and gizmo handles are specified in screen pixels, not graph units, using `ViewportGadget::rasterScale` and `Handle::setRasterScale`.
4. **All colours come from tokens.** The `StandardStyle` colour table gets new entries rather than literals in the render functions.

---

## 1. Graph Editor

| # | Element (board) | Where | Type | Effort | Notes |
|---|---|---|---|---|---|
| G1 | **Neutral node body + category chip + wash** (03) | `src/GafferUI/StandardNodeGadget.cpp` (`renderLayer`, `updateFromMetadata`), `StandardStyle::renderNodeFrame` | C++ | M | Today `nodeGadget:color` fills the whole frame. v2: body = token `node.body`, a 22px icon chip at left in the category colour, and a 22%→0 horizontal wash (an alpha-ramped quad). Keep reading `nodeGadget:color` but treat it as **category colour**. Add `nodeGadget:category` (string) as the preferred key; a startup file maps the ~14 existing colours to the 9 categories. |
| G2 | **Category map + icons** (03) | new `startup/gui/v2NodeCategories.py` | M | S | `Gaffer.Metadata.registerValue( GafferScene.ShaderAssignment, "nodeGadget:category", "look" )` and so on, plus `icon` metadata (mono 14px PNG/SVG set in `resources/graphics/v2/`). `StandardNodeGadget` already loads `icon` and `iconScale`, so you only need to reposition it into the chip. |
| G3 | **Name + type label** (03) | `StandardNodeGadget` (NameGadget), new `TypeLabel` text in `renderLayer` | C++ | S | Draw the type (`node->typeName()` short form) at 10px under the name when it differs from the name. Hide it at Far LOD. Metadata switch: `nodeGadget:typeLabelVisible`. |
| G4 | **Selection ring instead of recolour** (03, 04) | `StandardStyle::renderNodeFrame` (Highlighted state), `StandardNodeGadget::renderLayer` | C++ | S | Replace the `HighlightedState` fill with a 2px ring at a 4px raster offset plus a 7% accent fill. **Biggest single visual win.** |
| G5 | **Typed port capsules** (03) | `StandardNodule.cpp` (`renderLayer`), `StandardStyle::renderNodule` | C++ | S | 16×6 capsules on top/bottom edges, 6×16 on side edges, coloured from `nodule:color` (already metadata). Hover grows to 20×8 with a label tooltip. Register `nodule:color` per plug type in a startup file (**M**). |
| G6 | **Array plug comb + PlugAdder slot** (03) | `CompoundNodule.cpp` / `ArrayPlugUI.py` / `PlugAdder.cpp`, `noduleLayout:customGadget:*` | C++ + M | M | Draw connected children as capsules plus dashed empty slots. The PlugAdder becomes the last dashed slot with a `+`. No new plugs or API needed. |
| G7 | **Badge rail** (04) | new `src/GafferUI/NodeBadges.cpp` (drawn by `StandardNodeGadget`), new metadata `nodeGadget:badges` (StringVectorData), new `python/GafferUI/NodeBadges.py` | C++ + Py | L | C++ only **draws** an ordered list of badge ids (error, bypass, compute, cached, expr, sheet, anim, ctx, ref, lock), at most 3 plus `+N`. Python **computes** them on `plugInputChangedSignal`, `plugDirtiedSignal` and metadata changes, then writes per-node *instance* metadata (non-persistent; use `persistent = False`). Studios can register extra badge ids plus icons (`NodeBadges.registerBadge( id, icon, priority, tooltipFn )`). |
| G8 | **Error ring + inline strip** (04) | `StandardNodeGadget::ErrorGadget` (exists) | C++ | S | Move the error from the floating `gadgetError.png` into the badge rail plus a red ring. At Mid/Near LOD draw the first line of the error message as an inline strip to the right (raster-constant 11px). |
| G9 | **Bypass hatch + pass-through** (04) | `StandardNodeGadget::renderLayer`, reads `enabledPlug()` | C++ | S | Amber 45° hatch (stencil-free: a tiled texture), a struck-through name, and a dashed line from the `correspondingInput` nodule to the out nodule. |
| G10 | **FOCUS / EDIT flags** (04) | `StandardNodeGadget` (replace `nodeGadget:focusGadgetVisible` frame), `GraphGadget` listens to `ScriptNode::focusChangedSignal`; Python `NodeEditor` pin → instance metadata `nodeGadget:editing` | C++ + Py | M | Flags sit outside the top-left corner in raster space and stack. The existing focus toggle click area stays. |
| G11 | **Inactive in context** (04) | `ContextTracker` (exists) → `StandardNodeGadget` already dims | C++ | S | Change the dim to opacity 0.42 for the whole node *and* its wires. |
| G12 | **Computing indicator** (04) | new `Gaffer::ComputeMonitor` (a Monitor subclass, like `PerformanceMonitor`), polled at 10 Hz by `NodeBadges.py` | C++ + Py | M | Counts in-flight `Process`es per node. Only active while a Viewer or IPR is open. **Phase 3** (needs care for thread-safety). |
| G13 | **Perf heat bar** (04) | `PerformanceMonitor` (exists) + Python overlay toggle in the GraphEditor toolbar | Py + C++ | M | A bar under the node plus an ms readout. Reuses the stats behind `gui/annotations` timings. |
| G14 | **Typed wires** (05) | `StandardConnectionGadget.cpp`, `StandardStyle::renderConnection` (L742 clamps width to 1.5) | C++ + M | M | Colour from `connectionGadget:color` (exists, so it's metadata-only for colour: **Phase 1**). New: `connectionGadget:style` (solid/dashed/dotted) and `connectionGadget:width`, read in StandardConnectionGadget and passed to the style. Raise the clamp. Task wires: dashed by default. Aux (`AuxiliaryConnectionsGadget`): dotted. |
| G15 | **Midpoint chevrons** (05) | `StandardStyle::renderConnection` | C++ | S | At t=0.5 of the bezier, oriented along the tangent. Only when the on-screen length is > 60px and zoom ≥ 0.6. |
| G16 | **Upstream/downstream path highlight** (05) | `GraphGadget` (new `setPathHighlightMode( Off/Up/Down/Both )`), `ConnectionGadget::setHighlighted`-style state | C++ + Py | M | On selection change, walk `Gaffer::NodeAlgo`-style upstream with a budget of 2000 nodes, mark connections, and dim aux wires that aren't on the path. GraphEditor toolbar toggle (Py). |
| G17 | **Orthogonal routing option** (05) | `StandardStyle::renderConnection`, plug `GraphEditor` → `userDefault` | C++ | M | Elbow path with 10px rounded corners. Per-graph metadata `graphEditor:connectionRouting`. |
| G18 | **Dots** (05) | `DotNodeGadget.cpp` | C++ | S | A 14px ring with a 28px hit area and an optional label (`Dot` already has a label mode). Alt-click on a wire already works through `StandardConnectionGadget::m_dotPreview`; restyle only. |
| G19 | **Insert node on wire by drag** (05) | `GraphGadget::dragMove/dragEnd` | C++ | M | When a node with a single compatible in/out is dropped on a connection, highlight the wire, then splice it on release (with undo). |
| G20 | **Minimised input stubs** (05) | `GraphGadget::setNodeInputConnectionsMinimised` (exists) | C++ | S | Draw the stub as a labelled pill (`◂ sourceName`); clicking it frames the source. |
| G21 | **Collapsible backdrops** (05) | `BackdropNodeGadget.cpp` + metadata `backdrop:collapsed` | C++ | L | Collapsed: hide contained nodes (`BackdropNodeGadget::framed()` already computes membership), draw a 34px pill with a count, and re-route wires to the pill edge. Header bar with a colour strip, title, description, ▾ and a resize grip. |
| G22 | **Box stacked-card + peek + dive** (05) | `StandardNodeGadget` with `nodeGadget:type = "GafferUI::BoxNodeGadget"` (new small subclass), Python peek popup renders a child `GraphGadget` into a `GadgetWidget` tooltip | C++ + Py | M | Peek is a 220×120 live mini-graph shown after a 400ms hover. The `›` button or double-click calls `GraphEditor.setRoot(box)` (exists). |
| G23 | **Breadcrumb / path bar** (05, 07) | `python/GafferUI/GraphEditor.py` (`__gadgetWidget.addOverlay`, L153 already uses overlays) | Py | S | Clickable crumbs plus zoom %. Promoted plugs drawn as edge rails is a **C++ M** follow-up (`BoxIONodeGadget`). |
| G24 | **Floating graph toolbar** (05) | `GraphEditor.py` overlay | Py | S | Tab-find field, path-highlight mode, perf toggle, layers (show aux, annotations). |
| G25 | **Minimap** (07) | new `python/GafferUI/GraphMinimap.py` (overlay `GadgetWidget` with its own `ViewportGadget` drawing a simplified `GraphGadget` at Far LOD) | Py + C++ | M | Draggable viewport rect, M to toggle. Reuses Far LOD so it's cheap. |
| G26 | **LOD system** (06) | `GraphGadget::renderLayer` computes the LOD from the viewport raster scale (with hysteresis), passes it via a new `Style::LOD` enum to `StandardNodeGadget`, `StandardNodule`, `StandardConnectionGadget`, `BackdropNodeGadget` | C++ | L | Far (< 0.5): 48×10 blocks, no text except for selected/error/focus name chips, backdrop titles in raster space. Mid: standard. Near (> 1.5 or `nodeGadget:lod:pinNear`): plug rows with live values (rows reuse `noduleLayout` sections; values drawn as text, and editing them opens the PlugValueWidget popup, the same mechanism as `GraphEditor`'s existing plug popups). 120ms crossfade. |
| G27 | **Tab menu v2** (07) | `python/GafferUI/NodeMenu.py` (definitions stay), new `python/GafferUI/NodeSearchPopup.py` replacing the menu search | Py | M | Fuzzy over menu path, node type and plug names; recents; category chips; ghost preview (an overlay rect); ⇧⏎ add+connect, ⌥⏎ insert-on-wire. Find mode (⌘F) replaces `NodeFinderDialogue` for the common case. |
| G28 | **Drag-to-connect glow + drop-on-empty search** (07) | `StandardNodule`/`ConnectionCreator::canCreateConnection` (exists) queried for visible nodules during a drag; `GraphGadget::dragEnd` on empty → `NodeSearchPopup( filter = plugType )` | C++ + Py | M | Fade incompatible nodes to 35% and pulse compatible ports, with a 24px raster snap radius. |
| G29 | **Graph background** | `ViewportGadget.cpp` L1257 hardcodes `glClearColor(0.26)` | C++ | S | Add `ViewportGadget::setBackgroundColor()`, plus a dot grid drawn in `GraphGadget` (Back layer). **Phase 1** (it was already needed for the v1 themes). |

## 2. Viewer

| # | Element (board) | Where | Type | Effort | Notes |
|---|---|---|---|---|---|
| V1 | **Grouped top toolbar** (08) | `python/GafferSceneUI/SceneViewUI.py` and `GafferImageUI/ImageViewUI.py` `toolbarLayout:*` metadata; `python/GafferUI/Viewer.py` `_Toolbar` | M + Py | S | Reorder with `toolbarLayout:index/divider`. Add a `toolbarLayout:group` key so `_Toolbar` wraps consecutive widgets in one rounded "segment" frame. **Phase 1.** |
| V2 | **Renderer segmented control** (08) | `SceneViewUI.py` (`renderer` plug widget) | Py | S | OpenGL / Cycles / RenderMan as a segmented control with a live-state dot, plus pause/stop and a quality dropdown (from `renderer.<name>` plugs). |
| V3 | **Floating grouped tool rail** (08) | `Viewer.py` (`__toolChooser` / `_ToolChooser`), tool metadata `order` | Py | S | Groups come from new tool metadata `viewer:toolGroup`. The rail floats as a `ListContainer` in a viewport overlay with shadow. |
| V4 | **Tool options bar** (08) | new `Viewer.py` bottom-centre overlay showing the active tool's plugs (`toolbarLayout:section = "Bottom"` already exists for tools) | Py | S | Mostly re-housing existing tool toolbars into a floating bar. |
| V5 | **HUD chips** (08, 10) | new `python/GafferSceneUI/_SceneViewHUD.py` (overlay widgets on the viewer's GadgetWidget), data from the `camera` plug, `ScriptNode` frame, and the InteractiveRender message/progress stream | Py | M | Camera, lens, res and frame (top-left); render state with progress, spp and paused/stale/error states (top-right); selection path plus stats (bottom-left). |
| V6 | **Gate with dimmed outside + action safe** (08) | `src/GafferSceneUI/SceneView.cpp` `CameraOverlay` | C++ | S | CameraOverlay already draws the resolution gate; add an outside fill at 45% and an action-safe guide. |
| V7 | **Render region badge** (08, 10) | `src/GafferSceneUI/CropWindowTool.cpp` | C++ | S | 8 handles, an amber dashed outline and a coordinate badge in raster space. |
| V8 | **Gizmo restyle** (10) | `src/GafferUI/Handle.cpp`, `TranslateHandle`, `RotateHandle`, `ScaleHandle`; `StandardStyle::renderTranslateHandle` etc. (`colorForAxes` is fixed) | C++ | M | Thicker axes with a dark under-stroke, arc fill while rotating, live Δ readout (a text gadget near the handle). Axis colours become style tokens. |
| V9 | **Light gizmos with value handles** (10) | `src/GafferSceneUI/LightTool.cpp` | C++ | M | LightTool already has spot cone/penumbra handles; add rect/area size, exposure and radius handles plus hover labels. |
| V10 | **View cube** (08, 10) | new `ViewCubeGadget` in `SceneView.cpp` next to `GnomonGadget` | C++ | M | Face/edge/corner click → animated `ViewportGadget::setCameraTransform`; drag to orbit; home → frame all. |
| V11 | **Light-linking overlay** (10) | new SceneView mode: Python computes `GafferScene.SceneAlgo.linkedObjects( scene, lightPath )` → passes PathMatchers to `SceneGadget` selection-style highlight (2 colours) + hatched excluded | Py + C++ | L | `SceneGadget` already supports a selection mask and highlighting; it needs a second "linked" highlight set and a hatch shader for excluded objects. |
| V12 | **Inspector card** (10) | `python/GafferSceneUI/_SceneViewInspector.py` | Py | M | Restyle as a floating card; colour each value by its source (edit scope / source node / spreadsheet) using the existing `Inspector.Result.sourceType()`. |
| V13 | **Image strip** (09) | `ImageViewUI.py` toolbar metadata on `Bottom` + `channels`, `soloChannel`, `displayTransform` plugs | M + Py | S | Channel chips R/G/B/A/L mapped to `soloChannel`, exposure/gamma scrub sliders, OCIO display/view/look, a clip-warning toggle, and a resolution/zoom readout. **Phase 1.** |
| V14 | **Compare: Off/Wipe/Over/Difference/Side-by-side** (09) | `ImageView` `compare.mode`, `compare.wipe`, `compare.image`, `catalogueOutput` plugs (exist) | Py (+C++ for new modes) | M | Wipe/Over exist. Difference and Side-by-side need `ImageGadget` shader work (**C++ M**). A/B tags and the rotate knob are a small C++ gadget. |
| V15 | **Pixel inspector card + pins** (09) | `src/GafferImageUI/ColorInspectorTool.cpp` + `ColorInspectorToolUI.py` | Py + C++ | M | The tool already supports multiple inspectors; a floating card with an A/B/Δ table, HSV/Y and swatches (Python widget positioned at the cursor); pins numbered in C++. |
| V16 | **Viewer background** | `ViewportGadget` (see G29) | C++ | S | The same API as the graph. |

---

## 3. Phased plan (biggest visual wins first)

### Phase 1: "It looks like a different app" (about 2 weeks; mostly metadata and small C++)
G29 background API · G4 selection ring · G1 neutral body, chip and wash · G2 category map and icons · G3 type label · G5 typed ports · G14 wire colours (metadata) and width/dash · G15 chevrons · G18 Dots · V1 grouped toolbar · V2 renderer control · V13 image strip · V6 gate dimming.
*Outcome:* boards 02/03 are roughly 70% reproduced. Low risk: every change is in render functions or startup metadata, with no new behaviour.

### Phase 2: "State you can see" (about 3 weeks)
G7 badge rail (excluding compute) · G8 inline error · G9 bypass hatch · G10 FOCUS/EDIT flags · G11 context dim · G16 path highlight · G23 breadcrumb · G24 graph toolbar · V3 tool rail · V4 tool options bar · V5 HUD chips · V7 render region · V8 gizmo restyle.
*Outcome:* boards 04, 05 (minus collapse) and 08 complete.

### Phase 3: "Navigation and scale" (about 4 weeks)
G26 LOD system · G25 minimap · G27 Tab menu v2 · G28 drag-to-connect glow and drop search · G19 insert-on-wire · G22 Box peek · G21 collapsible backdrops · G6 array comb · G20 stubs · G17 orthogonal routing.
*Outcome:* boards 06, 07 and 11 (compact-plus) complete.

### Phase 4: "Lookdev power tools" (about 3–4 weeks)
V14 compare modes (Difference, Side by side) · V15 pixel inspector card · V10 view cube · V9 light value handles · V11 light-linking overlay · V12 inspector card · G12 ComputeMonitor + computing badge · G13 perf heat.

**Total:** about 12–13 dev-weeks for everything. Phase 1 alone delivers most of the perceived redesign.

---

## 4. Suggested file layout for the change

```
startup/gui/v2NodeCategories.py      # nodeGadget:category + icon per node type (M)
startup/gui/v2PlugStyles.py          # nodule:color, connectionGadget:color/style/width per plug type (M)
startup/gui/v2Viewer.py              # toolbarLayout:group/index for SceneView, ImageView (M)
python/GafferUI/NodeBadges.py        # badge computation + registry (Py)
python/GafferUI/NodeSearchPopup.py   # Tab menu v2 / find (Py)
python/GafferUI/GraphMinimap.py      # minimap overlay (Py)
python/GafferSceneUI/_SceneViewHUD.py
src/GafferUI/NodeBadges.cpp          # badge drawing
src/Gaffer/ComputeMonitor.cpp        # phase 4
resources/graphics/v2/*.svg          # mono icons + badges
```

## 5. Testing notes
- `GafferUITest`: add `StandardNodeGadgetTest.testBadgesMetadata`, `GraphGadgetTest.testPathHighlight`, `GraphGadgetTest.testLODHysteresis`.
- Performance: measure frame time on a 2,000-node script (`GafferUITest.GraphGadgetTest` has big-graph fixtures) at each LOD. Far must be **faster** than today's draw at the same zoom.
- Visual regression: render `GadgetWidget` grabs for the board scenes and diff against these mockups (tolerance-based).
- Keep `GAFFER_UI_V2=0` (env var read in `startup/gui`) as a full fallback until Phase 3 is done.
