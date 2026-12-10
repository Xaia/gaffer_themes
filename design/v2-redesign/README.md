# Gaffer v2: Graph Editor and Viewer redesign

| File | What |
|---|---|
| `01-before-after.png` | Stock Gaffer 1.6 (recreated from source defaults) vs v2: full windows plus Graph and Viewer crops |
| `02-hero-main-window.png` | 2560×1440 hero of the full main window in v2 |
| `03-graph-node-anatomy.png` | Node anatomy with dimensions, variants, and rules |
| `04-graph-node-states.png` | All node states + badge legend with data sources |
| `05-graph-wires-organisation.png` | Wire types, routing, Dots, path highlight, interactions, backdrops/Boxes |
| `06-graph-lod.png` | LOD at 35 / 100 / 200 % |
| `07-graph-navigation.png` | Tab menu, drag-to-connect, drop search, Box breadcrumbs/rails/minimap, focus, find |
| `08-viewer-scene.png` | Viewer scene mode, annotated (12 callouts) |
| `09-viewer-image.png` | Image mode: A/B wipe, compare modes, pixel inspector |
| `10-viewer-overlays.png` | Gizmos, light gizmos, HUD states, view cube, crop region, light linking, inspector card |
| `11-graph-alternative-directions.png` | Compact vs Rich vs Compact-plus (recommended) |
| `gaffer-v2-implementation.md` | Per-element classes/files, change type, effort, phased plan |

To rebuild: `cd tools && python3 hero.py && python3 classic.py && python3 board_anatomy.py && python3 board_states.py && python3 board_wires.py && python3 board_lod.py && python3 board_nav.py && python3 board_viewer.py && python3 board_alt.py && python3 before_after.py`. The renders use Playwright + headless Chromium.
