# Gaffer UI themes: token handoff for a coding agent

There are four dark themes: **Graphite**, **Tungsten**, **Glacier** and **Gaffer Tape**. This doc maps every design token to the exact place it lives in Gaffer.

I checked everything against the source of **GafferHQ/gaffer `main` @ `3cce433` (2026-12-09)**. File and line references below are for that commit.

| Theme | Pitch | UI / mono font |
|---|---|---|
| **Graphite** (`tokens/graphite.json`) | Neutral pro-DCC grey with one honest azure accent - the Gaffer you know, re-engineered for colour-critical lookdev. | Inter / JetBrains Mono |
| **Tungsten** (`tokens/tungsten.json`) | Warm 3200K charcoal and amber for 10-hour night sessions - low blue light everywhere except the viewer, which stays neutral. | IBM Plex Sans / IBM Plex Mono |
| **Glacier** (`tokens/glacier.json`) | Cool slate with crisp 1px borders, a hyper-legible typeface at 13px and vivid typed wires - built to read at a glance on a 4K panel. | Atkinson Hyperlegible / Fira Code |
| **Gaffer Tape** (`tokens/gaffer-tape.json`) | Matte black stage with glow-tape chartreuse and gel-magenta keys - a signature look that makes selection and focus impossible to miss. | Geist / Geist Mono |

**Recommended default: Graphite.** Ship Tungsten as the "night" variant. Glacier and Gaffer Tape are opt-in.

All four themes keep the **viewer surround at the same neutral `#383838` (R=G=B)**. This is deliberate. A tinted surround shifts how you judge render colour (chromatic adaptation). The warmth of Tungsten and the chartreuse of Gaffer Tape stay in the chrome and never touch the image.

Deliverables:
- `*-mockup.png`: full main window at 2560×1440, built in HTML/SVG, so the hex values are exact.
- `*-tokens.png`: token sheets.
- `gaffer-themes-overview.png`: all four themes together.
- `tokens/*.json`: machine-readable tokens.
- `reference/startup/gui/zzTheme.py`: a working prototype loader.
- `tools/`: the generators. Change `tools/themes.py` and re-run `render.py mockups sheets overview` plus `export_json.py` and `write_md.py`.

---

## 1. How Gaffer theming actually works (verified)

Gaffer has three independent colour systems, plus a set of hardcoded values. A theme has to touch all of them.

### 1a. Qt stylesheet: `python/GafferUI/_StyleSheet.py`
- **`_styleColors`** (about 50 RGB/RGBA tuples, L51–157) and **`_themeVariables`** (radii, mono font, L159–166) are flattened into **`substitutions`** (L168–176). They are fed to `string.Template(<~1680-line QSS>).substitute( substitutions )` (L1834).
- This happens **once, at import time**. `Widget.py` L47 does `from ._StyleSheet import _styleSheet`. `Widget._setStyleSheet()` (L914) applies that module global when a `Window` (Window.py L86), a `Menu` (Menu.py L85) or a GL overlay (GLWidget.py L111) is constructed.
  - Consequence: you can't re-theme by editing the dict after import. You must either (a) patch the source, or (b) rebuild the sheet and reassign `GafferUI.Widget._styleSheet` before the first window exists. The prototype does (b).
- **`styleColor( key )`** (L178) returns a `QColor` for Python-painted widgets. Those are `Image.py`, `MessageWidget.py`, `VectorDataWidget.py`, `PathListingWidget.py`, `_HeaderView.py`, `EditScopeUI.py` and `MultiLineTextWidget.py`. Several of them import the `_styleColors` dict directly, so **update it in place** and never rebind it.
- **Fonts:** the QSS never sets a family. It sets `font: 10px` twice (L233 window rule, L246 label/menu/tab/line-edit rule), so the family falls back to the OS default. Mono uses `$monospaceFontFamily` (4 uses).
- **Literal colours that bypass tokens** (template body): `#555555` (window border), `#b0d8fb` (highlighted label), `color: white` (L534 pressed button and L845 menu highlight, both on `$brightColor`), and about 15 `rgb()/rgba()` literals such as `rgb(75,113,155)`, `rgb(108,108,108)` and `rgba(70,184,255,25)`. Find them with `grep -nE "#[0-9a-f]{6}|rgba?\(" _StyleSheet.py`.

### 1b. OpenGL gadgets: `GafferUI::StandardStyle`
Files: `include/GafferUI/StandardStyle.h` and `src/GafferUI/StandardStyle.cpp`. This draws the graph editor nodes, nodules and wires, plus viewer handles.
- `enum Color { BackgroundColor, SunkenColor, RaisedColor, ForegroundColor, HighlightColor, ConnectionColor, AuxiliaryConnectionColor, AnimationCurveColor }`. Defaults are set in the ctor (cpp L534–541): Raised 0.4, Foreground 0.9, Highlight (0.466,0.612,0.741), Connection 0.6, and so on.
- **Python-bound:** `GafferUI.StandardStyle.setColor( GafferUI.StandardStyle.Color.X, imath.Color3f )` and `setFont( GafferUI.Style.TextType.LabelText|BodyText, IECoreGL.Font )` (StyleBinding.cpp L131–151). The default style is `GafferUI.Style.getDefaultStyle()`, a `StandardStyle` (Style.cpp L49).
  - **Not bound:** `setFontScale`, and `TextType.HeadingText`.
- GL fonts default to `Vera.ttf` and `VeraBd.ttf` (cpp L525–532), loaded from `IECORE_FONT_PATHS`. `bin/__private/_gaffer.py` L94 prepends `$GAFFER_ROOT/fonts`.
- `colorForState()` (cpp L1331):
  - Highlighted (selected or hovered) replaces the colour outright with `HighlightColor`. That's why a selected node today becomes a solid blue slab and loses its type colour.
  - Disabled does `lerp( c, 0.26 grey, 0.75 )`, which is hardcoded.
- Further hardcoded values:
  - Node corner radius = frame padding (`renderFrameInternal`, cornerSizes = padding / size).
  - Wire width `min( 1.5, max( 0.5, pixelSize*3 ) )` (L742).
  - Focus-region colour `Color3f( 0.878 )` (L712).
  - Axis colours `colorForAxes` (L83).

### 1c. Metadata: per node/plug type colours
Registered in `startup/gui/graphEditor.py` and read by the gadgets:
- `nodeGadget:color`, read by `StandardNodeGadget.cpp` L568/L1326 and `BackdropNodeGadget.cpp` L143. Registered for SceneProcessor (magenta), SceneElementProcessor, GlobalsProcessor (green), Transform/Constraint, TaskNode (red), SubGraph/BoxIO, EditScope, Expression, Random, Animation and Spreadsheet.
- `nodule:color`, read by `StandardNodule.cpp`. Registered for ScenePlug, FilterPlug, FloatPlug, Color3fPlug, V3fPlug and TaskPlug.
- `connectionGadget:color`, read by `StandardConnectionGadget.cpp` L724 from the **destination** plug. **Only TaskPlug has one by default**, so every scene wire today is the grey `ConnectionColor`. Typed wires are a one-line `registerValue` per plug type, in pure Python.
- Shader nodes take their colour from `Metadata.value( "<type>:<name>", "nodeGadget:color" )`, for example `ri:surface:PxrSurface` (`ShaderUI.py` L58–66, L109). There is no per-type default, so they fall back to `RaisedColor`.

### 1d. Hardcoded colours in Python-painted widgets
- `Slider.py` L312–339: black outline, `QColor(128,128,128)` and `QColor(119,156,255)` position fill.
- `Timeline.py` L275: frame indicator `QColor(240,220,40)`.
- `ColorSwatch.py` L134–138: highlight `QColor(119,156,255)` and error `QColor(255,85,85)`.

### 1e. Hardcoded in C++, untouchable from Python
- **`ViewportGadget.cpp` L1257: `glClearColor( 0.26, 0.26, 0.26 )`.** This is the background of **both** the Graph Editor and the Viewer. `DepthRender.cpp` L84 has the same value.

---

## 2. Token → Gaffer hook map

Change type legend:
- **DATA**: just a value in the theme JSON, once a loader exists.
- **PY**: a Python edit in Gaffer (or the prototype loader).
- **C++**: needs a C++ change and rebuild.

| Design token (JSON path) | Gaffer hook | Type |
|---|---|---|
| `palette.s0` deepest / menubar | `_styleColors.backgroundDarkest` (QMenuBar, QToolTip text) | DATA |
| `palette.s1` window | `backgroundDarker` (`*[gafferClasses~="GafferUI.Window"]`) + `StandardStyle.SunkenColor` | DATA |
| `palette.s2` sunken / tab bars | `backgroundDark`, `backgroundDarkTransparent`, `backgroundDarkHighlight` | DATA |
| `palette.s3` panel surface | `background`, `backgroundAlt`, `backgroundHighlight`, `backgroundLowlight`, `backgroundMidLowlight` (QTabBar::tab:selected, editors) | DATA |
| `palette.s4` raised | `backgroundRaised*` (QTreeView, nested tab widgets, collapsible sections) | DATA |
| `palette.s5` fields / menus | `backgroundLight*` (QLineEdit, QMenu, QComboBox), `valueEditorBackgroundReadOnly`, `*Adjoined` | DATA |
| `palette.s6` strong edge | `backgroundLighter` (thin buttons, combo popup selection) | DATA |
| `palette.fg` / `fgFaded` | `foreground` / `foregroundFaded`, `foregroundDebug` | DATA |
| `palette.accent` | `brightColor`, `brightColorTransparent` **and** `StandardStyle.HighlightColor` (selected node/wire, handles) | DATA |
| `palette.accentFg` text on accent | **new** `$brightColorForeground` replaces `color: white` at L534/L845 | PY |
| `palette.selectionBg` row fill | **new** `$selectionBackground` for `QTreeView::item:selected` (today `$brightColor`, white text, fails AA on bright accents) | PY |
| `palette.accentHover` | **new** `$brightColorHover` (QPushButton:hover, tab hover; today `$tintLighter`) | PY |
| `palette.border` | **new** `$borderColor` replaces `#555555`; Glacier uses it on panes/fields (flat + lines) | PY |
| `palette.fgDisabled` | **new** `$foregroundDisabled` (today `$tintLighterStrong/Stronger`) | PY |
| `palette.error` | `errorColor`, `foregroundError` (+ `ColorSwatch.py` literal) | DATA + PY |
| `palette.warning`, `info` | `foregroundWarning`, `foregroundInfo`; `inspectorSourceDownstream` | DATA |
| `palette.animated` / `animatedFg` | `animatedColor` / **new** `$animatedForeground` | DATA + PY |
| `palette.playhead` | `Timeline.py` L275 literal → `styleColor("playheadColor")` | PY |
| `palette.success` (keyframes) | AnimationEditor/Timeline key markers (literals) | PY |
| `palette.graphBg` | `ViewportGadget` clear colour (Graph Editor instance) | **C++** |
| `palette.viewerBg` | `ViewportGadget` clear colour (Viewer instance); `StandardStyle.BackgroundColor` for overlays | **C++** |
| `palette.focus` | focus-node frame `renderNodeFocusRegion` `Color3f(0.878)` | **C++** |
| `nodes.default` | `StandardStyle.RaisedColor` | DATA |
| `nodes.<category>` | `Metadata "nodeGadget:color"` on the type names in `nodes.*.metadataTargets` | DATA |
| `nodes.shader` | per-shader `"<type>:<name>"` keys, or a fallback function on `GafferScene.Shader` (see §5) | PY |
| `nodeText` | `StandardStyle.ForegroundColor` | DATA |
| `plugs.<type>` | `Metadata "nodule:color"` **and** `"connectionGadget:color"` on the plug type | DATA |
| `plugs.default` | `StandardStyle.ConnectionColor`; aux = `AuxiliaryConnectionColor` | DATA |
| `states.selected.nodeRing` | new branch in `StandardStyle::renderNodeFrame` for `HighlightedState`: keep userColor fill (+10%), draw 2.5px HighlightColor ring at 4px offset | **C++** |
| `states.selected.wire` width/halo | `StandardStyle::renderConnection` (width clamp L742) | **C++** |
| `states.hover.*` (nodes/wires) | needs a separate hover state; today hover = Highlighted | **C++** |
| `states.disabled.nodeRule` | `colorForState` lerp target `0.26` → `BackgroundColor` | **C++** |
| `shape.radiusPx.rounded/widget/control` | `_themeVariables.roundedCornerRadius/widgetCornerRadius/controlCornerRadius` | DATA |
| `shape.radiusPx.node` | `renderFrameInternal` (radius tied to padding) | **C++** |
| `typography.uiFamily` / `sizePx.body` | **new** `$fontFamily` / `$fontSize` replacing `font: 10px` (L233, L246) | PY |
| `typography.sizePx.small/heading` | **new** `$fontSizeSmall/$fontSizeHeading` (section titles, headers; currently inherit 10px) | PY |
| `typography.monoFamily` / `sizePx.mono` | `_themeVariables.monospaceFontFamily`; **new** `$monospaceFontSize` (11px literals) | DATA + PY |
| `typography.glFontFile` | `StandardStyle.setFont( LabelText/BodyText, IECoreGL.FontLoader.defaultFontLoader().load(file) )` | DATA (font file in `$GAFFER_ROOT/fonts`) |
| `typography.tabs.textTransform` (Gaffer Tape) | Qt QSS has **no `text-transform`**; uppercase must be done in Python (`TabbedContainer`/`CompoundEditor` tab labels) | PY |
| `spacing.*` | QSS `padding`/`min-height` px literals throughout the template (tabs, line edits, menu items, buttons) → tokenise as `$tabHeight`, `$fieldPaddingX`… | PY |
| focus halo (2px accent @25%) | **not possible**: QSS has no `box-shadow`; use the 1px `$brightColor` border Gaffer already draws | n/a |

---

## 3. Values per theme

| Token | Graphite | Tungsten | Glacier | Gaffer Tape |
|---|---|---|---|---|
| `palette.s0` | `#111214` | `#0f0d0b` | `#0a0d10` | `#070708` |
| `palette.s1` | `#17181a` | `#151210` | `#0e1215` | `#0c0c0d` |
| `palette.s2` | `#1c1d20` | `#1a1613` | `#12171b` | `#111113` |
| `palette.s3` | `#222326` | `#201b17` | `#171d22` | `#161618` |
| `palette.s4` | `#292a2e` | `#27211c` | `#1d242a` | `#1c1c1f` |
| `palette.s5` | `#313337` | `#302923` | `#252e35` | `#252529` |
| `palette.s6` | `#4a4d53` | `#4c4238` | `#3f4c58` | `#3c3c43` |
| `palette.border` | `#2e3034` | `#2e2721` | `#2c3741` | `#232327` |
| `palette.fg` | `#e4e6e9` | `#ecdfca` | `#f3f7fa` | `#efefef` |
| `palette.fgFaded` | `#a2a6ad` | `#b3a58f` | `#b7c3ce` | `#a8a8af` |
| `palette.fgDisabled` | `#6b6f76` | `#786b5c` | `#7a8793` | `#6a6a72` |
| `palette.accent` | `#5aa2f0` | `#e8a14a` | `#3fc4f2` | `#c6f03a` |
| `palette.accentHover` | `#7ab5f4` | `#f2b56a` | `#6ad3f6` | `#d6ff5a` |
| `palette.accentFg` | `#0b1220` | `#1a1006` | `#031219` | `#0f1300` |
| `palette.selectionBg` | `#24476e` | `#5a3d1c` | `#0f4a63` | `#3a4a10` |
| `palette.error` | `#f2605a` | `#ec6a52` | `#ff6b6b` | `#ff5146` |
| `palette.warning` | `#e9a23b` | `#e9bd4c` | `#ffb547` | `#ffb020` |
| `palette.info` | `#7fb3ff` | `#a9c1c6` | `#7dd8ff` | `#8fd3ff` |
| `palette.success` | `#6cc28a` | `#a3c06c` | `#4fd1a0` | `#c6f03a` |
| `palette.animated` | `#3f6b3a` | `#4a5a2a` | `#1f5a3a` | `#5a1f3e` |
| `palette.animatedFg` | `#e6f2df` | `#eef0d8` | `#e2fbe9` | `#ffe3f0` |
| `palette.playhead` | `#f0c43c` | `#f4c35a` | `#ffd54a` | `#ff4f9a` |
| `palette.graphBg` | `#1b1c1f` | `#181512` | `#11161a` | `#0f0f10` |
| `palette.viewerBg` | `#383838` | `#383838` | `#383838` | `#383838` |
| `palette.focus` | `#d9dbe0` | `#e9dcc6` | `#e8f6fd` | `#ff4f9a` |
| `nodeText` | `#f2f3f5` | `#f3e9d8` | `#ffffff` | `#f5f5f5` |
| `nodes.default` | `#3d4046` | `#463c33` | `#34404a` | `#2c2c31` |
| `nodes.sceneProcessor` | `#6b3f62` | `#6a3e4c` | `#6a3d74` | `#5b2a55` |
| `nodes.sceneElementProcessor` | `#344a68` | `#3c4a55` | `#2b4f78` | `#233f63` |
| `nodes.globalsProcessor` | `#3f6b4a` | `#4c5e3a` | `#23664f` | `#2f5a2a` |
| `nodes.transform` | `#6e4b36` | `#74492f` | `#7a4a2a` | `#6a3a1c` |
| `nodes.task` | `#8a2f33` | `#8c3426` | `#9a2f3a` | `#8c1f2a` |
| `nodes.shader` | `#2f5f66` | `#3e5c55` | `#1f6470` | `#12545a` |
| `nodes.subGraph` | `#333438` | `#362f29` | `#2a333b` | `#222226` |
| `nodes.editScope` | `#2f5a8a` | `#3d5566` | `#1d5a8f` | `#1f4f80` |
| `nodes.expression` | `#405f40` | `#4f5d39` | `#2d6640` | `#33552a` |
| `nodes.spreadsheet` | `#76602a` | `#76592a` | `#735c1d` | `#6b5312` |
| `nodes.backdrop` | `#26282c` | `#221d19` | `#161d23` | `#141416` |
| `plugs.scene` (wire + nodule) | `#5d8fd0` | `#8fb3bb` | `#4aa8ff` | `#7aa7ff` |
| `plugs.filter` (wire + nodule) | `#d9a441` | `#e5a54c` | `#ffb547` | `#ffb020` |
| `plugs.shader` (wire + nodule) | `#3fb7a8` | `#86bea4` | `#2fd3c0` | `#22e0c6` |
| `plugs.task` (wire + nodule) | `#d0605a` | `#e0745a` | `#ff6670` | `#ff5146` |
| `plugs.float` (wire + nodule) | `#7f9db6` | `#b0b6b4` | `#8fb4d0` | `#9aa6b8` |
| `plugs.int` (wire + nodule) | `#93a9bf` | `#bfae94` | `#a9c6e0` | `#b4bccb` |
| `plugs.color` (wire + nodule) | `#d8b04a` | `#e3c463` | `#ffd54a` | `#ffd23c` |
| `plugs.v3f` (wire + nodule) | `#c25a5a` | `#d07a6a` | `#ff7a7a` | `#ff6a5a` |
| `plugs.string` (wire + nodule) | `#a58bd6` | `#c79cc2` | `#c39bff` | `#d08bff` |
| `plugs.bool` (wire + nodule) | `#8fb86c` | `#adc47c` | `#7bd88f` | `#c6f03a` |
| `plugs.default` (wire + nodule) | `#8a8d93` | `#9c8f80` | `#9aa7b2` | `#8a8a92` |
| UI font | Inter 12/11/13px | IBM Plex Sans 12/11/13px | Atkinson Hyperlegible 13/12/14px | Geist 12/11/13px |
| Mono font | JetBrains Mono 12px | IBM Plex Mono 12px | Fira Code 12px | Geist Mono 11px |
| GL label font | `Inter-Medium.ttf` | `IBMPlexSans-Medium.ttf` | `AtkinsonHyperlegible-Bold.ttf` | `Geist-Medium.ttf` |
| Radius rounded/widget/control/node | 6/4/3/5px | 6/5/3/6px | 4/3/2/4px | 8/6/4/8px |
| Panel gap / tab h / row h / field h | 4/30/26/22px | 4/30/26/22px | 2/32/28/24px | 6/30/26/22px |
| Borders | tonal | tonal | lined | tonal |

The full derived `_styleColors` dict (all ~50 keys, including Highlight/Lowlight/Alt/Adjoined variants and tints) is in each JSON under `gaffer["_StyleSheet._styleColors"]`, ready to paste over the dict in `_StyleSheet.py`. Here is how the keys are derived:
- `*Highlight` = base mixed 5% toward white.
- `*Lowlight` = base mixed 12% toward black.
- `*Alt` = base mixed 7–8% toward black.
- `tint*` keep Gaffer's alphas. Tungsten's white tints are warm, `(255,246,232)`.

### WCAG check (computed; sheets show the full table)

| Pair | Graphite | Tungsten | Glacier | Gaffer Tape |
|---|---|---|---|---|
| fg on panel (s3) | 12.6:1 | 13.0:1 | 15.8:1 | 15.7:1 |
| fg in field (s5) | 10.1:1 | 10.9:1 | 12.8:1 | 13.3:1 |
| fgFaded on panel | 6.4:1 | 7.1:1 | 9.5:1 | 7.6:1 |
| fgFaded in field | 5.2:1 | 5.9:1 | 7.7:1 | 6.5:1 |
| accentFg on accent | 7.0:1 | 8.6:1 | 9.4:1 | 14.3:1 |
| fg on selectionBg | 7.6:1 | 7.5:1 | 8.9:1 | 8.4:1 |
| error on panel | 4.9:1 | 5.5:1 | 6.1:1 | 5.6:1 |
| animatedFg on animated | 5.4:1 | 6.5:1 | 7.4:1 | 10.3:1 |
| worst node label | 5.4:1 | 5.4:1 | 6.4:1 | 6.7:1 |

Every body-text pair passes AA (4.5:1). Disabled text (`fgDisabled`, about 3.1–4.6:1) is exempt under WCAG, and I kept it dim on purpose.

**Required for AA:** with Gaffer's stock `color: white` on `$brightColor`, white text on these bright accents would sit around 2–3:1. So `$brightColorForeground` (or the prototype's string replace) is not optional.

---

## 4. Pure stylesheet/data vs code changes

**Works with zero Gaffer source edits**, via a user startup file (`reference/startup/gui/zzTheme.py` plus `GAFFER_THEME=…json`):
- The whole Qt palette, radii and mono font.
- UI font family and size (by re-templating the `font: 10px` rules at load time).
- Text-on-accent.
- Tree-row selection fill.
- The window border literal.
- `StandardStyle` colours (node default, label text, highlight, wire default, aux wire).
- GL fonts (if the TTF is on `IECORE_FONT_PATHS`).
- All node, nodule and typed-wire colours via Metadata.

I tested the stylesheet rebuild against the real `_StyleSheet.py` with PySide6 6.12 for all 4 themes: no unsubstituted `$tokens`, and no `color: white` left. I could not launch Gaffer itself on the box, so the StandardStyle and Metadata half is unrun.

**Python edits inside Gaffer (small, upstreamable):**
1. A `GAFFER_THEME` loader in `_StyleSheet.py`: merge JSON into `_styleColors`/`_themeVariables` before `substitutions` is built. This replaces the exec-hack in the prototype.
2. Tokenise the template: `$fontFamily`, `$fontSize`, `$fontSizeSmall`, `$fontSizeHeading`, `$monospaceFontSize`, `$brightColorForeground`, `$selectionBackground`, `$brightColorHover`, `$borderColor`, `$foregroundDisabled`, `$animatedForeground`. Also replace the ~17 literal colours.
3. `Slider.py`, `Timeline.py` and `ColorSwatch.py`: replace `QColor(...)` literals with `GafferUI._StyleSheet.styleColor(...)` (new keys `playheadColor`, `brightColor`, `errorColor`).
4. Uppercase tab labels (Gaffer Tape only; QSS has no `text-transform`).
5. Bundle the OFL fonts (Inter, IBM Plex, Atkinson Hyperlegible, Geist, JetBrains Mono, Fira Code). Use **static** TTFs in `$GAFFER_ROOT/fonts`, then `QFontDatabase.addApplicationFont`. This also closes the `\todo` at L164 ("Use a font that we bundle with Gaffer").
6. Shader node colour: `Gaffer.Metadata.registerValue( "ri:surface:PxrSurface", "nodeGadget:color", … )` per shader family. Or wrap `__shaderMetadata` to fall back to `nodes.shader`.

**C++ changes (GafferUI):**
1. **`ViewportGadget::setBackgroundColor()`** plus a Python binding, used by GraphEditor (`graphBg`) and Viewer (`viewerBg`). Today both are fixed at `0.26` (`ViewportGadget.cpp` L1257). This is the single most visible thing a stylesheet can't do; every mockup has a darker graph than viewer.
2. Selected-node ring instead of a full HighlightColor fill (`colorForState` / `renderNodeFrame`). It keeps the node-type colour readable while selected.
3. Wire width tokens: 1.8px normal and 2.6px selected with a halo, instead of the fixed 1.5px clamp. Also a distinct hover state for wires and nodes (today hover = selected colour).
4. Focus-region colour as a `StandardStyle::Color` enum entry (today `Color3f(0.878)`).
5. Disabled blend target = `BackgroundColor` instead of literal `0.26`.
6. Node corner radius independent of border padding.
7. Bind `setFontScale` and `TextType.HeadingText`.

Axis colours (`colorForAxes`) should stay as they are; they're universal X/Y/Z conventions.

---

## 5. Recommended implementation order

1. **Prototype first (half a day, no rebuild):** drop `zzTheme.py` into `~/gaffer/startup/gui/`, set `GAFFER_THEME=…/tokens/graphite.json` and launch Gaffer. Check the menus, Node Editor, Hierarchy and the typed wires. Iterate on the JSON only.
2. **Upstreamable Python PR 1:** the theme loader plus tokenised fonts plus `$brightColorForeground`/`$selectionBackground`. That covers the AA fixes and is the biggest perceived change.
3. **PR 2:** replace literal colours in the template, `Slider.py`, `Timeline.py` and `ColorSwatch.py`, and bundle the fonts.
4. **PR 3:** register `connectionGadget:color` per plug type by default (typed wires). The metadata already exists for nodules.
5. **C++ PR 4:** `ViewportGadget` background colour API, then the selection ring, then wire width and hover. Run the GafferUITest image/gadget tests after each step.
6. Optional: a Preferences entry to switch themes. Restart-to-apply is fine, because the stylesheet is bound when each window is constructed.

### Snippet: the loader for `_StyleSheet.py` (PR 1)
Insert this just before `substitutions = {}`:
```python
import json
__themeFile = os.environ.get( "GAFFER_THEME" )
if __themeFile :
	with open( __themeFile ) as f :
		__theme = json.load( f )["gaffer"]
	for k, v in { **__theme["_StyleSheet._styleColors"], **__theme["_StyleSheet._styleColors.newKeys"] }.items() :
		_styleColors[k] = tuple( v )
	_themeVariables.update( __theme["_StyleSheet._themeVariables"] )
```
Then provide defaults for the new keys in `_styleColors`/`_themeVariables` so stock Gaffer renders identically without a theme.

### Snippet: StandardStyle and metadata (startup)
```python
style = GafferUI.Style.getDefaultStyle()
style.setColor( GafferUI.StandardStyle.Color.HighlightColor, imath.Color3f( 0.3529, 0.6353, 0.9412 ) )  # Graphite accent #5aa2f0
Gaffer.Metadata.registerValue( GafferScene.ScenePlug, "connectionGadget:color", imath.Color3f( 0.3647, 0.5608, 0.8157 ) )  # typed scene wire
```
UI colours in Gaffer are used as display values, with no OCIO on chrome. So the JSON `rgb` floats are simply `hex/255`.
