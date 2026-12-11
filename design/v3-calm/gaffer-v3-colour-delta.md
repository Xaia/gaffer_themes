# Gaffer v3 "calm": colour delta to `../v2-redesign/gaffer-v2-implementation.md`

Structure, anatomy, badge rail, LOD, breadcrumbs, minimap, Tab menu and the viewer chrome are **unchanged** from v2. This doc only replaces the colour decisions. Where this doc and the v2 doc disagree on colour, this one wins.

## 1. The colour contract

| Meaning | Colour | Used for, and nothing else |
|---|---|---|
| Selected / viewed / edited / active | **Azure** `#5aa2f0` (`accentFg` `#0b1220`) | selection ring and selected wire, FOCUS flag (filled), EDIT flag (outline), the active tool, the computing spinner and live-render dot/progress bar |
| Error | **Red** `#f2605a` | error ring, error badge, inline error strip, error plug field |
| Warning | **Amber** `#e9a23b` | warnings only (hot perf bar, stale/paused render). It does not appear in the default hero frame |
| Everything else | Graphite neutrals | node bodies, wires, ports, badges, HUD chips, backdrops, viewer chrome |

Hue budget: **≤ 4 outside viewport content** (azure, red, amber + one spare). Measured in the hero: 2 (azure, red).
Viewport content (render, gizmos) is exempt, but gizmos use muted standard axis colours: X `#c5625c`, Y `#6fa66f`, Z `#5f88c6`.

## 2. What changes, by element (v2 doc IDs)

| ID | v2 | v3 | Where | Effort delta |
|---|---|---|---|---|
| G1 | Icon chip in category colour + 22% wash | **No chip fill, no wash.** 14px glyph in `#b3b8c0`. Body `#2a2b2e` | `StandardNodeGadget::renderLayer`, `StandardStyle::renderNodeFrame` | **smaller**: delete the wash quad |
| G2 | `nodeGadget:category` → 9 colours | `nodeGadget:category` selects the **glyph** (icon metadata), not a colour. Optional pref `graphEditor:categoryTint` = `none` (default) / `glyph` / `tick`; tint palette below | startup + one `Style` flag | S |
| G5 | Capsule ports coloured by plug type | **Port shape** encodes type: scene = capsule 16×6, filter = diamond 8, shader = ring r4.6, values = dot r3, task = hollow capsule. One port colour `#8f959e` | `StandardNodule::renderLayer`, `StandardStyle::renderNodule` (add `Style::NoduleShape` enum) | S → M (new shapes) |
| G7 | Coloured badges (purple ƒ, olive grid, teal ctx, green anim) | **Monochrome discs** `#35373c` + glyph `#b9bec6`. Red only for error. Computing spinner = azure | `NodeBadges.cpp` colour table | S |
| G9 | Amber hatch | Neutral hatch (white @ 16%) + dimmed glyph | `StandardNodeGadget` | S |
| G10 | FOCUS azure, EDIT white | FOCUS filled azure, **EDIT azure outline** | `StandardNodeGadget` | S |
| G14 | Per-type `connectionGadget:color` (6 hues) | **No colour metadata.** Wire `#656a72`; active/upstream `#aab0b9`; selected azure. Type = weight: scene 2.2, shader 1.8, filter 1.3, values 1.2, driver 1.0. **Only task wires are dashed** (`7 5`). Drivers become thin, faint, solid (were dotted) | `StandardStyle::renderConnection` (raise the 1.5 clamp), `connectionGadget:style` for task only | **smaller**: drops the `connectionGadget:color` startup file |
| G16 | Upstream path: halo in wire colour | Upstream path: brighten `#656a72 → #aab0b9`, +0.5px, 10% halo. Drivers dim to 38% | `GraphGadget` path pass | same |
| G21 | Tinted backdrops + colour strip | **Neutral backdrops:** body `graph +3.5% white`, header `+7.5%`, hairline `+7.5%`. No strip. `nodeGadget:color` on a backdrop remains an opt-in override | `BackdropNodeGadget` | **smaller** |
| G22 | Box peek in category colours | Peek uses grey blocks `#313337` | Python peek | S |
| G26 | Far LOD blocks tinted by category | Far LOD blocks neutral (`body +9% white`); selected/error/focus keep ring + name chip (azure/red) | `GraphGadget` LOD | same |
| V1/V2 | Accent-tinted active renderer / compare segment | Raised grey segment (`#313337`). Azure only for the live-render dot | `SceneViewUI.py` styles, `Viewer.py` | S |
| V5 | HUD chip with green status dot | Monochrome glass chips; render state dot and progress bar azure while computing, grey when idle, amber only for paused/stale | `_SceneViewHUD.py` | S |
| V7 | Amber render region | **White dashed frame** `#e4e6e9`, white handles, light coordinate badge with dark text | `CropWindowTool.cpp` | S |
| V8 | Axis colours `#e05a5a/#6cc06c/#5b8fe0` | Muted `#c5625c/#6fa66f/#5f88c6` | `Handle`/`StandardStyle::colorForAxes` | S |
| V9 | Pale-yellow light gizmos | Neutral `#dcdcdc` | `LightTool.cpp` | S |
| V11 | Green linked / red excluded | White outline for linked; excluded hatched grey; rays white/grey | `SceneGadget` link highlight | same |
| V12 | Blue/amber sources in inspector | Neutral fields; source shown by a glyph (◆ edit scope, ƒ expression, grid spreadsheet) | `_SceneViewInspector.py` | S |
| V13/V15 | R/G/B channel chips in channel colours, red/blue/amber deltas | Neutral chips (letters only), neutral deltas; A tag filled light, B tag outlined | `ImageViewUI.py`, `ColorInspectorToolUI.py` | S |
| Chrome | Animated plug fields green, playhead yellow, keyframe ticks green | Animated field `#383a40` with a diamond glyph, playhead `#e4e6e9`, ticks `#8f959e` | v1 stylesheet tokens (`zzTheme.py`) | S |

## 3. Optional category tint (preference only, off by default)

Nine muted hues at ~30–40% saturation (box ≈ 6%), 60–66% lightness, applied to the 14px glyph only (or a 2px left tick): source `#849ec2`, scene `#b188bf`, look `#78bab1`, filter `#c1a77b`, globals `#7ab880`, task `#c28c84`, util `#bab778`, expr `#9a8dc4`, box `#989ca4`.
Because the tint is a user preference, the shipped default does not add hues to the hue budget.

## 4. Phase impact

Net effect on the v2 plan: **about 3–4 dev-days less** in Phase 1 (no wash, no colour metadata file, no backdrop strip, no per-type colour plumbing) and **about 2 days more** for port shapes (G5), which moves from S to S–M. Phase 1 becomes: background API, selection ring, neutral body and glyph, port shapes, wire weight/colour/dash, chevrons, Dots, grouped toolbar, renderer control, image strip, gate dimming, plus the chrome token overrides above.

## 5. Acceptance check

Measure the hero with `tools/huecount.py`: pixels with S ≥ 28% and V ≥ 28%, 30° bins, excluding the viewport scene rect; a bin counts at ≥ 150 px. Target: **≤ 4 families, expected 2–3** (azure, red, amber).
Result on the three frames: stock Gaffer 7, v2 10, **v3 2**.
