# Gaffer "v3 calm": upstream-friendly implementation plan

Status: plan only. No code has been changed or pushed.
Audience: Gaffer engineers / maintainers (GafferHQ/gaffer).
Verified against: `src-gaffer` @ `3cce433` (Merge PR #7310). Every file/line below was checked in that tree; corrections to the earlier design docs are in section 12.
Inputs: `v3-calm/` boards + `gaffer-v3-colour-delta.md` (the delta wins over v2 on colour), `v2-redesign/gaffer-v2-implementation.md`, v1 tokens + `zzTheme.py`.

---

## 0. TL;DR

1. **Modular by design.** The look is a *theme module*: a self-contained Python package registered with a small `GafferUI.Themes` registry. `v3 calm` is the first module; more can be added without touching Gaffer. `default` = stock look = no-op.
2. **Switch:** preference `preferences["ui"]["theme"]` (persisted, discoverable) with `GAFFER_UI_THEME=<name>` as an override for studios/CI/screenshots. Applied once at start-up, **restart to switch** (section 2.5 explains why live switching is a follow-up).
3. **Upstream = 10 small PRs** (3 hygiene, 1 registry, 6 generic C++ settings). Every C++ setting is generic ("expose a setting"), defaults reproduce today's pixels, nothing hardcodes the v3 look.
4. **Outside Gaffer = the `calm` theme package** (a Gaffer extension dir: startup stub + Python module + glyph PNGs). It only uses the hooks above. A compat shim lets it run on *unmodified* Gaffer for colours/stylesheet/metadata, so it is useful before any PR lands.
5. **Effort** (looks only, upstream PRs + theme package): about **7 agent-days** or **~38 human dev-days (~7.5 weeks)**, excluding review latency. The structural features in v2 (badge rail, FOCUS/EDIT flags, LOD, minimap, Tab menu v2, view cube...) are **not** theme work; they are separate RFCs (section 9).
6. **Most controversial:** the theme registry itself (new public API), nodule shapes (layout/hit-test), appending `StandardStyle::Color` entries (ABI), bundled glyph assets/icon changes, accessibility of the low-contrast "calm" palette. Raise as one GitHub discussion first (draft in section 10).

---

## 1. What v3 needs, classified

"Zero core change" = works on stock Gaffer today with only startup/Python/metadata (needs the compat shim for the stylesheet, see 2.7).

| v3 element (delta ID) | Mechanism today | Needs |
|---|---|---|
| Qt chrome colours / radii (tokens from v1) | `_StyleSheet._styleColors` (L51) + `_themeVariables` (L159) are baked into `_styleSheet` at import (L168-176, L189, L1834) and bound in `Widget.py` L47 | **Python core change** (PR2, PR3) to be clean; shim until then |
| Node body neutral `#2a2b2e` (G1) | `StandardStyle::RaisedColor` via Python `setColor` | **none** |
| Remove per-type node/wire/port colours (G1, G14, G5 colour) | `nodeGadget:color`, `nodule:color`, `connectionGadget:color` registered in `startup/gui/graphEditor.py` L58-86 (21 calls across 29 lines) | **none**: `Gaffer.Metadata.deregisterValue( type, key )` is Python-bound (`src/GafferModule/MetadataBinding.cpp` L523-524) |
| Neutral backdrops (G21) | `BackdropNodeGadget` reads `nodeGadget:color` (L143), else `RaisedColor` | **none** (register a colour on `Gaffer.Backdrop`) |
| Highlight/wire/aux colours | `StandardStyle::setColor( Highlight / Connection / AuxiliaryConnection / Foreground / AnimationCurve )` | **none** |
| 14px mono glyph per node (G1/G2) | `icon` + `iconScale` metadata (StandardNodeGadget.cpp L573-574, `updateIcon` L1417+); assets via extension `graphics/` -> `GAFFERUI_IMAGE_PATHS` (`_gaffer.py` L362) | **none** (PNG, not SVG: `ImageGadget` loads via IECoreImage) |
| Graph / viewer background (G29, V16) | hardcoded `glClearColor( 0.26 )`, ViewportGadget.cpp L1257 | **C++** PR5 |
| Selection ring (G4) | `colorForState()` L1331: Highlighted replaces fill with `HighlightColor` | **C++** PR6 |
| Wire weight by type, dashed task wires (G14) | width `min( 1.5, max( 0.5, pixelSize*3 ) )` StandardStyle.cpp L742; no dash support in shader | **C++** PR7 |
| Port shapes by type (G5) | `renderNodule( radius, state, userColor )` draws a circle only (L714-740) | **C++** PR8 |
| Focus frame, bypass line, disabled blend, axis colours (V8) | literals: L712 `0.878`; L1342/1347/1351 `0.26`; StandardNodeGadget L790-796; `colorForAxes` L82 | **C++** PR9 |
| Render-region / light gizmo colours (V7, V9) | literals: CropWindowTool.cpp L265, LightTool.cpp L103-108 | **C++** PR10 (optional) |
| Monochrome badge rail, FOCUS/EDIT flags, bypass hatch, inline error strip, perf heat, path highlight, LOD, minimap, Tab menu v2, HUD chips, tool rail, view cube, gate dimming... | new features | **separate RFCs** (section 9) |

So the *calm look* (what `01-before-after` shows at a glance: neutral body, glyph, grey wires, ring selection, quiet chrome) needs **4 C++ settings** (background, ring, wire width/dash, port shapes) plus Python/stylesheet work. The rest is feature work.

---

## 2. Theme module system (new requirement)

### 2.1 Goals
- Adding a UI = dropping a package on a path. No edits to Gaffer, no monkey-patching.
- Stock Gaffer is byte-for-byte unchanged unless a theme is selected.
- A bad theme must never prevent start-up.

### 2.2 What a theme provides (interface)

All hooks are optional; the base class makes every one a no-op. Sketch (not implemented):

```python
# GafferUI/Themes.py  (core, ~150 lines, pure Python)
class Theme :
    name = ""            # id, used by GAFFER_UI_THEME and the preference
    label = ""           # shown in Preferences
    description = ""
    apiVersion = 1       # bumped on incompatible interface change; mismatches are skipped with a warning

    def styleSheet( self ) :
        """Return Themes.StyleSheet( colors = {...}, variables = {...} ) or None.
        Keys are those of GafferUI._StyleSheet._styleColors / _themeVariables."""
    def configureStyle( self, style ) :
        """Called with the default StandardStyle. Use setColor/setFont and the new
        generic settings (ring, wire width, shapes, tokens)."""
    def registerMetadata( self ) :
        """Gaffer.Metadata.registerValue / deregisterValue calls, incl. editor settings
        such as Gaffer.Metadata.registerValue( "graphEditor", "backgroundColor", Color3f )."""
    def activate( self, applicationRoot ) :
        """Escape hatch for anything else (e.g. add preference plugs). Runs last."""

# registry
Themes.register( name, label, factory )   # factory = dotted path "Module.Class" (lazy) or a callable
Themes.registeredNames()
Themes.current()                          # name applied in this process, "default" if none
Themes.applyCurrent( applicationRoot )    # called once from apps/gui/gui-1.py
```

Apply order inside `applyCurrent`: `styleSheet()` -> `configureStyle()` -> `registerMetadata()` -> `activate()`. Each step is wrapped in try/except: on error log a `Msg.Error`, and carry on with what already applied (never abort start-up). `default` applies nothing.

### 2.3 Packaging and discovery (uses mechanisms Gaffer already has)

A theme is a normal Gaffer **extension directory** (`GAFFER_EXTENSION_PATHS`; wiring verified in `bin/__private/_gaffer.py` L351-366: `python/`, `graphics/`, `startup/`, `apps/`, `glsl/`, `shaders/`, `lib/`, `bin/`; **not** `fonts/`):

```
gaffer-theme-calm/
  startup/gui/themeCalm.py          # 2 lines: GafferUI.Themes.register( "calm", "Calm", "GafferThemeCalm.CalmTheme" )
  python/GafferThemeCalm/__init__.py   # class CalmTheme( GafferUI.Theme )
  python/GafferThemeCalm/tokens.json   # optional: colours/variables as data
  graphics/glyph*.png                # node glyphs via `icon` metadata
```

- **Discovery:** `IECore.loadConfig( "GAFFER_STARTUP_PATHS" )` runs each `startup/gui/*.py`. Verified semantics (Cortex `ConfigLoader.py`): path list reversed, files sorted, so stock files run first, extensions next, `~/gaffer/startup` (incl. `preferences.py`) last. The registration stub only *registers a lazy factory name*; the theme module is imported only if selected. 20 installed themes cost 20 tiny stubs at start-up.
- **Single-file themes** also work: `~/gaffer/startup/gui/myTheme.py` can define a class and register it.
- **Declarative themes** (JSON only, using the v1 `gaffer-theme/1` token format) are a thin helper class `JSONTheme` kept in the *external* package, so core stays small (see 2.6).

### 2.4 Selection

Precedence: `GAFFER_UI_THEME` (if set and registered) > preference > `default`.

- Preference: core adds `preferences["ui"]["theme"]` (`StringPlug`, default `"default"`), same pattern as `startup/gui/viewer.py` L52-57 (`preferences["viewer"]["gridDimensions"]`). Presets come from the registry via a *function-valued* `presetNames`/`presetValues` registration (function-valued metadata is supported, see `GafferTest/MetadataTest.py` L68). Verified in `startup/`: only `viewer` exists today, so `ui` has no name clash.
- Unknown name: warn once, fall back to `default`.
- `preferences.py` is loaded **last** in the user dir (verified), so the pref is known by the time `_run` executes.

### 2.5 When it takes effect: restart (v1), live later

- **Hook point:** `apps/gui/gui-1.py` `_run()` (first statement today is `GafferUI.ScriptWindow.connect( self.root() )`). Add `GafferUI.Themes.applyCurrent( self.root() )` before it. At that point all startup files incl. `preferences.py` have run and no window exists, so the stylesheet is picked up by every `Window` (Window.py L86), `Menu` (Menu.py L85) and GL overlay (GLWidget.py L111) via `Widget._setStyleSheet()` (Widget.py L914).
- **Pref change at runtime:** takes effect on next start (pref description says so).
- **Why not live in v1:**
  1. Type-level metadata overrides cannot be cleanly reverted: `Metadata` has `deregisterValue()` but no way to restore the stock registration that a theme replaced.
  2. Editors read settings (e.g. background) at construction.
  3. `StandardStyle` settings and the stylesheet *could* be re-applied live (`_StyleSheet` override + `Widget._repolish`), so a later PR can add `Themes.setCurrent()` live switching for themes that declare `liveSwitchable = True`. Out of scope for the first wave.
- Calling `applyCurrent()` twice in one process with a different theme logs a warning and is ignored.

### 2.6 Core registry vs outside core (recommendation)

Recommend **proposing PR4 upstream**, with a pre-agreed fallback:
- *For core:* ~150 lines of Python, no C++, no new dependency, no behaviour change; it is what makes "opt-in" real (a discoverable, persisted switch and a documented extension contract) instead of every studio shipping a private monkey-patch; the hooks in PR5-PR10 are useless without a sanctioned place to set them.
- *Against:* new public API surface and a UX policy question ("does Gaffer want themes?"). Maintainers may prefer studios to keep doing this in startup files.
- **Fallback:** the same module ships in the external package as `GafferThemes` (identical API, `apiVersion` 1). The calm theme imports `GafferUI.Themes` if present, else its bundled copy. PR1-PR3 and PR5-PR10 do **not** depend on PR4, so a "no" costs nothing upstream.
- Flagged for the discussion post (section 10).

### 2.7 v3 calm as the first module

`CalmTheme` supplies (all values from the v3 delta, sections 1-3):
- `styleSheet()`: Graphite tokens (v1 `tokens/graphite.json`) with v3 chrome overrides (animated field `#383a40`, playhead `#e4e6e9`, key ticks `#8f959e`).
- `configureStyle()`: `RaisedColor #2a2b2e`, `HighlightColor #5aa2f0`, `ConnectionColor #656a72`, auxiliary wire faint grey, node ring mode, wire width range, port shapes, axis colours (`#c5625c / #6fa66f / #5f88c6`).
- `registerMetadata()`: deregister the 21 stock colour registrations (`graphEditor.py` L58-86, plus those in `ShaderUI.py`, `ArnoldShaderUI.py`, `MeshLightUI.py`, `RenderPassEditor.py`); neutral backdrop colour; per-plug-type `connectionGadget:width` / `nodule:shape`; `icon` per node family; background colours.
- **Compat shim** (calm package only, **not** for upstream): if `GafferUI.Themes`/`_StyleSheet` override API is missing, fall back to the prototype's exec-patch of `_StyleSheet.py` (`zzTheme.py`). This keeps the theme usable on today's Gaffer and is deleted once PR3 lands.

A second theme (e.g. v1 "Tungsten") is then a ~30-line class + token file, which is the proof that the system is modular.

---

## 3. Switch recommendation (justification)

| Option | + | - |
|---|---|---|
| Env var only (`GAFFER_UI_V2`) | trivial; good for CI | invisible, not persisted, cannot be changed in-app, hard to test |
| **Preference + env override (recommended)** | persisted, listed in Preferences, matches `viewer.gridDimensions` / `backups` pattern; env var wins for studios, screenshot tests, bug reports | needs the registry for the preset list |
| Preference only | simplest UX | awkward for pipeline wrappers |

Naming: `GAFFER_UI_THEME=<name>` (not `V2`; v1/v2/v3 are design iterations, not product versions).

---

## 4. What can be done with zero C++ (and zero core change)

Verified achievable on `3cce433` using only startup/Python/metadata:
- StandardStyle colours via `GafferUI.StandardStyle.setColor` (`StyleBinding.cpp` L131-151); fonts via `setFont` (Label/Body only).
- Neutral node body, neutral wires, neutral ports, neutral backdrops, azure highlight (but highlight still *fills* the node; see PR6).
- Glyphs via `icon`/`iconScale` metadata + extension `graphics/` PNGs. Only ~24 `"icon"` registrations exist in core today, and 334 C++ node types exist, so a glyph map by base-class family (~25 glyphs) plus ~60 overrides is the practical scope.
- Qt chrome via the exec-patch shim only (not upstreamable).

Cannot (needs C++): background colour, selection ring, wire width above the clamp / dashes, port shapes, focus/bypass/disabled/axis colour tokens, tool overlay colours.

Known leaks of "no hue" without C++: `EditScope.cpp` L256 registers `nodeGadget:color` *per instance* on internal nodes (stays blue), and shader node colours come from `Shader.cpp` (L1176 reads `nodeGadget:color`). Instance-level colours are user intent and the v3 contract keeps `nodeGadget:color` as an opt-in override, so these are accepted, not fought.

---

## 5. Generic C++ settings: API shapes (defaults = today's behaviour)

Principle: add **settings**, never the look. Python-bound, `changedSignal` emitted, default value reproduces current pixels, no new GL state per node in the default path.

### 5.1 Viewport background (PR5)
- `ViewportGadget::setBackgroundColor( const Imath::Color3f & )`, `getBackgroundColor()`; default `Color3f( 0.26f )`. `render()` L1257 `glClearColor( 0.26f ... )` becomes `glClearColor( m_backgroundColor ... )`. Setter requests a re-render like other `ViewportGadget` setters. L1365 (`0,0,0,0`, a different pass) and `DepthRender.cpp` L84 (`0.26` for depth) are **not** touched.
- Consumption (Python): `GraphEditor.__init__` (L107) reads `Gaffer.Metadata.value( "graphEditor", "backgroundColor" )`. Same key family for the viewer under target `"viewer"`, in a separate commit because viewer surround is colour-critical (default stays `0.26`).
- Alternative for maintainers: a `StandardStyle::Color` entry. Rejected as default because `BackgroundColor` already exists with a different meaning (`0.1`, used by `renderLine` L1171).

### 5.2 Selection ring (PR6)
- `StandardStyle::setNodeHighlightMode( NodeHighlightMode )`, enum `{ Fill, Ring }`, default `Fill`. `setNodeRingWidth( float )` (default `2`), `setNodeRingOffset( float )` (default `4`), both in **raster pixels** (use `m_pixelSize`, computed in `bind()` L560-568, so the ring is constant-size on screen).
- Change is confined to `StandardStyle::renderNodeFrame` (L705) and `colorForState`: in `Ring` mode a Highlighted node keeps its normal fill and an extra rounded outline is drawn in `HighlightColor` beneath it.
- Shader: one new fragment uniform `ringWidth` (default `0`). The frame shader already encodes the node as padded box with corner radius = padding, so a ring is `alpha *= step( 1.0 - ringWidth, r )` using the existing `r` (fragment shader, `if( border )` block at L1477). Must be reset to `0` after use (uniform state persists across draws).
- Bounds: `StandardNodeGadget::renderBound()` pads by `g_maxFocusWidth = 2.0` graph units (L85; `renderBound` L888); clamp ring offset+width to that, or enlarge. Selection hit-testing is unaffected (it uses `bound()`).
- Scope: nodes only. Backdrops already outline when highlighted (`renderBackdrop` L1014-1018). Nodules keep their own hover highlight.

### 5.3 Wire width and dash (PR7)
- Global: `StandardStyle::setConnectionWidth( float maxWidth = 1.5, float minWidth = 0.5 )` replacing the literals in `renderConnection` L742. **Units are graph units, not pixels** (corrects the earlier docs); width = `clamp( 3 * pixelSize, min, max )`.
- Per plug (read from the destination plug, exactly like `connectionGadget:color`, `StandardConnectionGadget.cpp` L70 / L710-734):
  - `connectionGadget:width` : `FloatData`, a **multiplier** on the style width, default `1.0`.
  - `connectionGadget:style` : `StringData`, `"solid"` (default) or `"dashed"`.
- Style API: new `Style::renderConnection` overload taking a small `ConnectionOptions { float widthScale = 1; bool dashed = false; }`, with a **non-pure default implementation that forwards to the existing method**, so subclasses are not broken. `StandardStyle` overrides it.
- Shader: `connectionDisplayList()` already emits tex coord `y` in 0..1 along the curve; add uniforms `dashLength`, `gapLength` and a `curveLength` estimate (chord length plus tangent allowance); dash is `fract( y * curveLength / period )` in the fragment shader, only active if `dashLength > 0`. Dash phase is approximate (curve parameter is not arc length); acceptable for a dependency-wire cue.
- Auxiliary wires: `renderAuxiliaryConnection` width `0.2` (L756, L807) becomes `setAuxiliaryConnectionWidth( float = 0.2 )`.
- Mapping v3 weights to multipliers (scene 2.2, shader 1.8, filter 1.3, values 1.2, driver 1.0) needs one measurement of graph-unit-to-pixel at 100% zoom on a real build (see open questions).

### 5.4 Port shapes (PR8)
- Metadata `nodule:shape` on plugs (type-level registrable): `"circle"` (default), `"capsule"`, `"diamond"`, `"ring"`. New namespace key next to `nodule:color`/`nodule:type` (`StandardNodule.cpp` L68, `Nodule.cpp` L102).
- Style API: `Style::NoduleShape` enum and a `renderNodule( radius, shape, axis, state, userColor )` overload with default-forwarding implementation. `axis` comes from `nodeGadget->connectionTangent( this )` (already used for labels, StandardNodule.cpp L255), so capsules orient correctly on any edge.
- Rendering: capsule = frame shader with elliptical `borderRadius`; diamond = rotated quad; ring = frame shader + PR6 `ringWidth` (so **PR8 depends on PR6** for `ring`).
- **Footprint:** first version draws every shape *inside the current nodule footprint* (`bound()` is fixed `+-0.5`, StandardNodule.cpp L102-105; highlighted radius `1.0`; `renderBound` `+-1`). v3's 16x6px capsules would need larger bounds and therefore affect `NoduleLayout` spacing and hit-testing; that is a deliberately separate, later PR (PR8b, section 9) because it moves layout.

### 5.5 Style tokens for remaining literals (PR9)
Append to `StandardStyle::Color` (before `LastColor`): `FocusRegionColor` (today `Color3f( 0.878 )`, L712), `DisabledBlendColor` (`0.26`, L1342/1347/1351), `BypassLineColor` / `BypassLineActiveColor` / `BypassLineDynamicColor` (StandardNodeGadget.cpp L788-797: `0.1`, `0.2`, `240,220,40`), `XAxisColor`/`YAxisColor`/`ZAxisColor` (`colorForAxes` L82-99, today `(0.73,0.17,0.17)`, `(0.2,0.57,0.2)`, `(0.2,0.36,0.74)`). Defaults identical to today. The existing `StandardStyleTest.testColorAccessors` already iterates every enum name, so accessors are covered automatically.
ABI: appending changes `LastColor` and the `m_colors` array, so it is an ABI break; `Changes.md` already has a "Breaking Changes" section on this branch, so land it in the same window and label `pr-majorVersion`.

### 5.6 Tool overlays (PR10, optional)
`CropWindowTool.cpp` L265 (`1.0, 0.33, 0.33` coral, 2.5px solid, with a `0,0,0,0.2` mask at L244) and `LightTool.cpp` L103-108 colours read from `StandardStyle` tokens. A *dashed* region frame needs line stipple, which is not core-profile friendly; propose colour tokens only and leave dashing out.

---

## 6. Upstream PR list (ordered)

Effort: **agent** = wall-clock for a coding agent incl. build/test loops with a ready Gaffer build; **human** = experienced Gaffer dev, excluding review latency. Dependencies: "-" = fully independent.

| # | Title (commit prefix style) | Kind | Depends | Agent | Human |
|---|---|---|---|---|---|
| 1 | `StyleBinding : Fix setDefaultStyle(), bind HeadingText / setFontScale` | C++ binding (tiny) | - | 1 h | 0.5 d |
| 2 | `_StyleSheet : Replace literal colours and fonts with tokens` | Python | - | 2 h | 1 d |
| 3 | `_StyleSheet : Support overriding colours and variables` | Python | 2 (soft) | 2 h | 1 d |
| 4 | `Themes : Add theme registry, ui.theme preference` | Python | 3 | 4 h | 3 d |
| 5 | `ViewportGadget : Add backgroundColor` | C++ small | - | 3 h | 2 d |
| 6 | `StandardStyle : Add ring highlight mode for nodes` | C++ + shader | - | 6 h | 4 d |
| 7 | `StandardStyle : Add connection width and dash settings` | C++ + shader | - | 6 h | 4 d |
| 8 | `StandardNodule : Add nodule:shape metadata` | C++ | 6 (for `ring`) | 8 h | 6 d |
| 9 | `StandardStyle : Add colour tokens for focus, bypass, disabled, axes` | C++ (ABI) | - | 4 h | 2 d |
| 10 | `Tools : Make render region and light gizmo colours style-driven` | C++ (optional) | 9 | 3 h | 2 d |
| | **Upstream total** | | | **~39 h (~5 d)** | **~25.5 d (~5 wks)** |

Each PR must follow Gaffer conventions (verified in tree): tabs; spaces inside parentheses; Allman braces; commit subjects `Module : Description`, <=72 cols; one logical change per commit; PR template (description, related issues, dependencies, breaking changes, checklist); a new feature must ship a unit test (CONTRIBUTING.md); `Changes.md` entries under `Features | Improvements | Fixes | API | Breaking Changes | Build`, format `- Component : Sentence.`; no new third-party dependencies; whitespace CI check (`git diff --check` with `indent-with-non-tab`) over `include src python`.

### PR 1: StyleBinding fixes
- **Scope:** `.def( "setDefaultStyle", &Style::getDefaultStyle )` is a copy-paste bug (calls the getter). Fix to `setDefaultStyle`; add `TextType.HeadingText` and `TextType.LastText` (enum binds only Label/Body; `StandardStyleTest.py` L74 already guards `if n=="LastText"`), `StandardStyle.setFontScale/getFontScale`, and `Axes.XY/XZ/YZ`.
- **Files:** `src/GafferUIModule/StyleBinding.cpp` (L104 and the enum blocks L114-124), `python/GafferUITest/StandardStyleTest.py`, `Changes.md`.
- **Changes.md:** *Fixes* - `Style : Fixed Python binding of setDefaultStyle(), which previously called getDefaultStyle().` *API* - `StandardStyle : Added Python bindings for setFontScale(), getFontScale(), Style.TextType.HeadingText, Style.TextType.LastText and Style.Axes.XY/XZ/YZ.`
- **Tests:** `StandardStyleTest.testDefaultStyle` (set, assert `getDefaultStyle()`, restore with `addCleanup`), `testFontScale` (accessors and `changedSignal`), `testAxes` / `testFontAccessors` (covers `HeadingText`).

### PR 2: Tokenise `_StyleSheet` literals (no visual change)
- **Scope:** replace the literals that bypass the token tables: `#555555` (L236), `#b0d8fb` (L253), `color: white` x2 (L534, L845, both on a `$brightColor` fill), `font: 10px` x2 (L233, L246), `font-size: 11px` x2 (L419, L1611, monospace), and 18 `rgb()`/`rgba()` literals across L1516-1528, L1557-1558, L1570-1585 (22 colour literal occurrences across 16 lines total). Defaults reproduce the exact same parsed Qt QSS colours and fonts (**CSS-equivalent, zero visual change**; note `substitutions` formats `_styleColors` tuples as `rgb(r, g, b)` / `rgba(r, g, b, a)` without interior spaces, so `#555555`, `#b0d8fb`, `white`, and spaced `rgb( ... )` normalise to `rgb(...)`/`rgba(...)` while font tokens are byte-identical).
- **Files:** `python/GafferUI/_StyleSheet.py`, `python/GafferUITest/StyleSheetTest.py` + `python/GafferUITest/__init__.py`, `Changes.md`; literal colours in `Slider.py`, `Timeline.py`, `ColorSwatch.py` are a *follow-up commit* (they use `QColor( r, g, b )` directly; 9 call sites in those 3 files).
- **Changes.md:** *Improvements* - `StyleSheet : Moved hardcoded colours and font sizes into the themable token tables. Default appearance is unchanged.`
- **Tests:** verify normalised old vs new `_styleSheet` is identical before and after; `StyleSheetTest` checks all new tokens resolve cleanly and no hardcoded hex/`rgb()`/`rgba()`/`white` colour literals remain in the template.

### PR 3: Overridable stylesheet
- **Scope:** wrap the existing import-time build in `_buildStyleSheet()`; add `GafferUI._StyleSheet.override( colors = None, variables = None )` and `reset()`. Must update `_styleColors`, `_themeVariables`, and `substitutions` **in place** (`_styleColors` is imported by name in 6 modules: `GafferUI/EditScopeUI.py` L48, `GafferUI/MultiLineTextWidget.py` L47, `GafferUI/PathListingWidget.py` L50, `GafferUI/_HeaderView.py` L40, `GafferDispatchUI/DispatcherUI.py` L47, `GafferFlamencoUI/FlamencoDispatcherUI.py` L47), rebuild `_styleSheet`, and `Widget.py` must stop doing `from ._StyleSheet import _styleSheet` (L47) and read `_StyleSheet._styleSheet` in `_setStyleSheet()` (L914-916). Note: pre-existing `styleColor()` at L184 calls `QtGui.QColor.fromRgba( *color )` on 4-tuples, which fails because `fromRgba` expects a single `QRgb` int rather than 4 ints (separate bug; `fromRgb( *color )` handles both 3- and 4-tuples).
- **Replaces** the prototype's exec-patch of the source text, which is a fork-only hack.
- **Changes.md:** *API* - `StyleSheet : Added override() and reset() to customise colours and variables before the first window is created.`
- **Tests:** `StyleSheetTest` (exported in `python/GafferUITest/__init__.py`): override then a new `Window` carries the new colour; in-place `_styleColors` references and `styleColor()` reflect it; `reset()` restores the exact default sheet; default sheet unchanged when never called.

### PR 4: Themes registry (discussion item)
- **Scope:** `GafferUI.Theme`, `GafferUI.Themes` (section 2). `startup/gui/themes.py` creates `preferences["ui"]["theme"]` and reads `GAFFER_UI_THEME`. One line in `apps/gui/gui-1.py` `_run()`.
- **Files:** `python/GafferUI/Themes.py` (new), `python/GafferUI/__init__.py`, `startup/gui/themes.py` (new), `apps/gui/gui-1.py`, `python/GafferUITest/ThemesTest.py` + `__init__.py`, short doc page under `doc/source/Appendices` or Preferences docs.
- **Changes.md:** *Features* - `Themes : Added theme registry, the ui.theme preference and the GAFFER_UI_THEME environment variable, allowing the look of the UI to be customised by extensions. The default theme leaves the UI unchanged.`
- **Tests (`ThemesTest`):** default is a no-op (stylesheet and `StandardStyle` colours unchanged); register/lookup; lazy import (module not imported until selected); env var beats preference; unknown name falls back with a warning; a theme raising in each hook does not abort; `apiVersion` mismatch skipped; `assertCanLoadGUIConfigs()` still passes; preference presets reflect the registry.

### PR 5: ViewportGadget background
- **Scope/API:** section 5.1. Python binding in `ViewportGadgetBinding.cpp`; `GraphEditor.py` reads metadata at construction.
- **Files:** `include/GafferUI/ViewportGadget.h`, `src/GafferUI/ViewportGadget.cpp` (L1257 + member), `src/GafferUIModule/ViewportGadgetBinding.cpp`, `python/GafferUI/GraphEditor.py` (L107).
- **Changes.md:** *Improvements* - `GraphEditor : Added support for "graphEditor:backgroundColor"-style customisation (see below).` *API* - `ViewportGadget : Added setBackgroundColor() and getBackgroundColor().`
- **Tests:** `ViewportGadgetTest.testBackgroundColor` (default `0.26`, accessor, render request); one `GadgetWidget` grab test reading a corner pixel (precedent: `GLWidgetTest.py` L198 `grab().toImage()`; CI runs under Xvfb/Mesa).

### PR 6: Ring highlight
- **Scope/API/shader:** section 5.2. **Files:** `include/GafferUI/StandardStyle.h`, `src/GafferUI/StandardStyle.cpp` (`renderNodeFrame` L705, `colorForState` L1331, fragment source, uniform table L1544-1571), `StyleBinding.cpp`, optionally `StandardNodeGadget.cpp` `renderBound`.
- **Changes.md:** *API* - `StandardStyle : Added setNodeHighlightMode(), setNodeRingWidth() and setNodeRingOffset(), allowing selected nodes to be indicated by a ring instead of a fill.`
- **Tests:** accessors/defaults/`changedSignal` in `StandardStyleTest`; pixel tests (node centre in `Fill` mode = highlight colour = **regression guard for the default**; in `Ring` mode = raised colour; pixel at ring offset = highlight colour). **Perf:** no cost when `Fill`; one extra quad per *selected* node when `Ring`.

### PR 7: Wire width and dash
- **Scope/API:** section 5.3. **Files:** `Style.h` (+ default-forwarding overload), `StandardStyle.h/.cpp` (L742, L756, L807, shader), `StandardConnectionGadget.h/.cpp` (new metadata keys next to `g_colorKey` L70, update path L710-734), bindings.
- **Changes.md:** *Improvements* - `GraphEditor : Added "connectionGadget:width" and "connectionGadget:style" plug metadata.` *API* - `StandardStyle : Added setConnectionWidth() and setAuxiliaryConnectionWidth().`
- **Tests:** `ConnectionGadgetTest`: metadata read, live update on metadata change, defaults; pixel test for a dashed wire (alternating alpha along a horizontal wire) and for width multiplier. **Perf:** connection draw path is hot in big graphs; the change adds uniforms only, no per-wire allocations; verify with a 2,000-node benchmark (no such fixture exists: `GraphGadgetTest` builds at most 100 nodes, L485; a fixture must be added).

### PR 8: Nodule shapes
- **Scope/API:** section 5.4 (shapes inside the current footprint). **Files:** `Style.h`, `StandardStyle.h/.cpp` (`renderNodule` L714), `StandardNodule.cpp/.h` (metadata key beside `g_colorKey` L68, state update, pass tangent), bindings.
- **Changes.md:** *Improvements* - `StandardNodule : Added "nodule:shape" plug metadata, supporting "circle", "capsule", "diamond" and "ring".`
- **Tests:** `NoduleTest`: metadata -> shape accessor, live update; unchanged `bound()`; connection snapping/hit-test unchanged; pixel test per shape.

### PR 9: Style colour tokens
- **Scope/API:** section 5.5. **Files:** `StandardStyle.h/.cpp` (L534-541 defaults, L712, L1331-1353, `colorForAxes` L82), `StandardNodeGadget.cpp` L788-797 (reads style colours rather than local literals), `StyleBinding.cpp`.
- **Changes.md:** *API* - `StandardStyle : Added FocusRegionColor, DisabledBlendColor, BypassLine*Color and X/Y/ZAxisColor.` *Breaking Changes* - `StandardStyle : Added entries to the Color enum, changing the value of LastColor (ABI).`
- **Tests:** existing accessor test; new `testDefaultColoursUnchanged` pinning today's values.

### PR 10 (optional): Tool overlay colours
- **Scope:** section 5.6. **Files:** `CropWindowTool.cpp` L244/L265, `LightTool.cpp` L103-108, `SceneView.cpp` `CameraOverlay` (class L990; colours e.g. L1167). **Tests:** defaults pinned; no pixel test needed.

---

## 7. Theme package (outside Gaffer): `gaffer-theme-calm`

Lives in its own repo (the existing `gaffer-themes` folder is the seed). Uses only the hooks above. Milestones:

| # | Milestone | Needs | Agent | Human |
|---|---|---|---|---|
| T1 | Skeleton + registration stub + stylesheet tokens + StandardStyle colours + metadata neutralisation + compat shim. Runs on **unmodified** `3cce433`. | none | 4 h | 4 d |
| T2 | Wire in settings: background, ring, wire weights/dash per plug type, port shapes, token colours | PR3,5,6,7,8,9 | 4 h | 3 d |
| T3 | Glyph set: ~25 family glyphs + ~60 per-type overrides (PNG, `#b3b8c0`), plus optional pre-tinted "category tint" sets (no icon tint feature exists) | asset design | 8 h | 5 d |
| | **Package total** | | **~16 h (~2 d)** | **~12 d** |

Combined with upstream PRs: **~7 agent-days / ~38 human dev-days (~7.5 weeks)** for the calm *look*. Review/iteration time with maintainers is extra and likely dominates the calendar.

Acceptance (from the delta, section 5): hero hue count <= 4 outside viewport (`tools/huecount.py`; stock 7, v2 10, v3 2); plus visual regression grabs of `GadgetWidget` against the boards with a tolerance.

---

## 8. Opt-in and risk containment
- Default theme = stock; PR tests pin default colours and, where practical, default pixels.
- Settings are inert until a theme sets them; each PR is independently revertible.
- Themes cannot break start-up (try/except per hook, lazy import, `apiVersion`).
- Theme applies **after** all startup files, so it overrides studio colour customisations done in `~/gaffer/startup`; document it and let studio overrides live in a theme subclass (open question 6).

---

## 9. Out of scope for the first upstream wave (separate RFCs)

These are product features, not theming; none is needed for the calm look. Class/file references were checked where marked.

| Feature (v2/v3 ID) | Where (verified) | Note |
|---|---|---|
| Badge rail, computing spinner, perf heat (G7, G12, G13) | new `NodeBadges`; `PerformanceMonitor.cpp` exists; **no** `ComputeMonitor` | largest item (L); needs its own design |
| FOCUS / EDIT flags (G10) | stock already has a focus feature: `FocusGadget` (icon at `bound().max`, `nodeGadget:focusGadgetVisible`, L100-365) and focus region (OverBackdrops layer) | v3 flags *replace* an existing UX; talk to maintainers first |
| Bypass hatch + pass-through (G9) | stock draws a strike-through line (L780-805) and dims via `DisabledState` | new draw code |
| Inline error strip (G8) | `StandardNodeGadget::ErrorGadget` (L371) | |
| Path highlight, LOD, minimap, drag-to-connect glow, insert-on-wire (G16, G25, G26, G28, G19) | no LOD concept exists in `GraphGadget`; `ContextTracker` exists | performance-sensitive |
| Node hover lift (state board) | nodes have **no** hover state; only selection sets Highlighted (GraphGadget.cpp L877-888, L1579, L1597); nodules highlight on hover | new state |
| Collapsible backdrops, Box peek (G21, G22) | `BackdropNodeGadget`, `BoxIONodeGadget` | |
| Tab menu v2 (G27) | `NodeMenu.py`, `NodeFinderDialogue.py` | |
| Breadcrumbs (G23) | **already exist** (`BreadCrumbsWidget`, `_HistoryWidget` in `GraphEditor.py`); only zoom readout/restyle is new | |
| Viewer chrome: grouped toolbar, tool rail, HUD chips, view cube, options bar (V1-V5, V10) | `SceneViewUI.py` `toolbarLayout:*`, `Viewer.py` `_Toolbar`/`_ToolChooser`; `GnomonGadget` is a class in `SceneView.cpp` L676 | Python-heavy |
| Gate dimming, region badge, gizmo restyle, light handles, linking overlay (V6-V9, V11) | `CameraOverlay` `SceneView.cpp` L990; `CropWindowTool`, `LightTool`, `StandardStyle::render*Handle` | |
| Nodule footprint change (PR8b) | `StandardNodule::bound()`, `NoduleLayout` | moves layout and hit-testing |

Remaining effort from the v2 doc (everything above) is roughly 9-10 human weeks and is **not re-estimated here**; that estimate was not re-verified line by line.

---

## 10. Controversial items and the discussion post

Raise **before** any PR (CONTRIBUTING.md asks for discussion of significant changes; the community venue it names is the gaffer-dev Google group, with GitHub Discussions as the proposed alternative; use whichever the team prefers).

| Item | Why it may be contentious | Mitigation |
|---|---|---|
| Theme registry as public API (PR4) | new extension contract; "do we want themes?" | pre-agreed external fallback, `apiVersion`, default no-op |
| Appending `StandardStyle::Color` (PR9) | ABI break | land in the current breaking window, or use a separate enum |
| Nodule shapes (PR8) and footprint change (PR8b) | layout, hit-testing, muscle memory | shapes-only first, defaults unchanged |
| Node graph draw-path performance (PR6-8) | graphs with thousands of nodes | benchmark fixture, no per-node allocation, default path unchanged |
| Accessibility / contrast | a "calm" palette lowers contrast; **shape**-only type coding is good for colour-blindness, grey-on-grey needs WCAG checks | measure contrast ratios in the theme, ship a high-contrast variant |
| Axis colours (PR9/V8) | X/Y/Z colour convention | token only; default unchanged |
| Bundled glyph/icon assets | licensing, asset churn, icon changes are visible to all | assets live in the external package, not core |
| Bundled fonts | licensing, size; extensions do **not** get `fonts/` on `IECORE_FONT_PATHS` (only listed dirs, `_gaffer.py` L351-366) | out of scope for upstream |
| Replacing existing UX (FOCUS flag, bypass, error strip) | section 9 | separate RFCs |

### Draft post

> **Title:** Opt-in UI themes: small generic hooks + a theme registry (RFC)
>
> Hi all. We'd like to contribute groundwork that lets studios (and us) ship alternative looks for the Graph Editor and Viewer **without forking and without changing the default look**.
>
> **Proposal (all defaults reproduce today's pixels):**
> 1. Python only: tokenise the remaining literals in `_StyleSheet.py`, and add `_StyleSheet.override()` so a startup file can supply colours before the first window. (Replaces the usual exec-patch hack.)
> 2. A small `GafferUI.Themes` registry (~150 lines of Python): extensions register a theme lazily; a `ui.theme` preference plus `GAFFER_UI_THEME` select it; applied once at start-up, restart to switch. `default` does nothing.
> 3. Generic C++ settings, each its own PR with tests: `ViewportGadget::setBackgroundColor()` (replaces `glClearColor( 0.26 )`), a ring highlight mode for nodes, connection width/dash (plug metadata, like `connectionGadget:color`), and `nodule:shape` metadata. Plus colour tokens for a handful of hardcoded literals.
>
> **Not proposed:** changing any default, bundling fonts or icon sets, or new node-graph features. Those would come separately if there's interest.
>
> **Questions:** (a) Is a theme registry in core welcome, or would you rather it stay an extension? (b) Preference name/location? (c) OK to append to `StandardStyle::Color` in the next breaking release? (d) Anything in the node graph draw path you'd want benchmarked first? (e) Discussion vs gaffer-dev list vs issue for tracking?
>
> We have a working prototype and mock-ups and can share them. Happy to split or drop any piece.

---

## 11. Open questions and risks

1. **Unit-to-pixel at 100% zoom** is needed to map v3 wire weights to multipliers (width is in graph units); measure on a real build.
2. **Build/test env:** this box has no Gaffer build; agent estimates assume a prepared dependency build (GafferHQ/dependencies) and Xvfb+Mesa for GL tests.
3. **Pixel tests** may be flaky across Mesa/macOS/Windows (CI matrix: linux, linux-debug, linux-platform25, windows, macos). Prefer tolerance-based single-pixel probes.
4. **Shader uniform state leaks:** all draws share one program; every new uniform must be reset by its draw path.
5. **Preference section name** `ui`: verified no clash in `startup/` (only `viewer` exists today); confirm naming preference with maintainers before PR4.
6. **Precedence** between theme and studio startup customisations (section 8).
7. **Metadata live-restore** not possible (no getter for replaced type-level registrations): blocks live theme switching.
8. **Instance-level colours** (EditScope internals, shaders) leak hue into the calm look.
9. **Dash phase** is parametric, not arc length.
10. **Metadata target names** for editor settings (`"graphEditor"`, `"viewer"` string targets) are new; maintainers may prefer a namespaced `"ui:graphEditor"`.
11. **PR8b (nodule footprint)** unscheduled; v3 port sizes (16x6) cannot be matched without it.
12. **Fonts:** GL text needs a TTF on `IECORE_FONT_PATHS`; extensions do not extend it.
13. `zzTheme.py` metadata path is untested; stylesheet part was tested with PySide6. Its `QTreeView::item:selected` text replacement depends on exact template whitespace, which will drift.

---

## 12. Corrections to the earlier docs (all verified against `3cce433`)

| Earlier claim | Reality |
|---|---|
| "1.5px wire cap" (`StandardStyle.cpp` L742) | L742 is right but the clamp is in **graph units**, not pixels: `min( 1.5, max( 0.5, pixelSize * 3 ) )`; visible width is ~60% of that (edge AA pulse in the fragment shader) |
| `glClearColor( 0.26 )` ~L1257 | Correct (L1257). Do not confuse with L1365 or `DepthRender.cpp` L84 |
| v2 rule 3: `ViewportGadget::rasterScale` | Does not exist. Real APIs: `ViewportGadget::RasterScope` (L257), `worldToRasterMatrix()`, `Handle::setRasterScale` |
| Highlighted = "selected **or hovered**" (tokens doc) | Nodes: selection only. Hover highlights **nodules** only |
| G5 "capsule ports... 16x6" as a restyle | Stock nodules are circles (`renderNodule( radius )`), no shape concept; fixed `bound()` |
| G9 "amber hatch" | Stock: strike-through line (grey static / yellow `240,220,40` dynamic, StandardNodeGadget L788-797) + disabled colour blend. No hatch |
| G10 "replace `nodeGadget:focusGadgetVisible` frame" | That key toggles the focus **icon**; the frame is `renderNodeFocusRegion` (L710-713, colour `0.878`) |
| G11 "dims" | Colour blend toward `0.26` (L1342-1351), not opacity |
| G14 aux wires "dotted" | Stock aux wires are solid, width 0.2, green `(0.3,0.45,0.3)` |
| V7 "amber render region" | Stock region frame is coral `(1.0,0.33,0.33)`, 2.5px (CropWindowTool L265), with a 20% black mask already |
| G23 breadcrumbs as new | Already in `GraphEditor.py` (`BreadCrumbsWidget`, `_HistoryWidget`); overlay at L153 holds only the annotations menu |
| v2 section 4 file list | `python/GafferUI/GraphGadget.py`, `CompoundNodule.py`, `ArrayPlugUI.py` do not exist (`ArrayPlugUI.cpp`, `CompoundNodule.cpp` are C++); `GnomonGadget` is a class inside `SceneView.cpp` L676, no own file |
| v2 section 5 "`GraphGadgetTest` has big-graph fixtures" | Largest loop is 100 nodes (L485); a 2,000-node fixture must be written |
| `colorForAxes` at L83 | L82 |
| (missing) | `Style.setDefaultStyle` Python binding is broken (StyleBinding.cpp L104) |
| `zz` prefix needed for ordering (zzTheme.py) | Only matters inside one directory. Across directories the loader reverses the path list (stock first, extensions, then `~/gaffer/startup`), so any extension already runs after stock |

Verified as correct: `_StyleSheet` L51/L159/L168/L176/L189/L1834; `font: 10px` L233/L246; `color: white` L534/L845; `#555555` L236; `#b0d8fb` L253; `Widget.py` L47/L914; `Window.py` L86; `Menu.py` L85; `GLWidget.py` L111; StandardStyle defaults L534-541; `renderNodeFocusRegion` L712; `colorForState` L1331; `Style.cpp` L49; `_gaffer.py` L94 (font path); StyleBinding L131-151; `StandardNodeGadget` `g_colorKey` L568; `BackdropNodeGadget` L143.
