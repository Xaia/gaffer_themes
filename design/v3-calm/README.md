# Gaffer v3 "calm": restraint pass on v2

| File | What |
|---|---|
| `01-before-after.png` | Stock Gaffer vs v2 vs v3: full window, Graph Editor, Viewer, hue count |
| `02-hero-main-window.png` | 2560×1440 hero of v3 |
| `03-graph-node-anatomy.png` | Anatomy, glyph options (neutral / tint / tick), variants, optional 9 muted category hues |
| `04-graph-node-states.png` | Node + badge states, legend |
| `05-graph-wires-organisation.png` | Wires (weight + port shape, grey), routing, path highlight, interactions, neutral backdrops |
| `08-viewer-scene.png` | Viewer scene mode, annotated (monochrome HUD, white region, muted axes) |
| `gaffer-v3-colour-delta.md` | Colour delta to the v2 implementation doc |

Boards 06, 07, 09, 10, 11 from v2 were not re-rendered; they follow the same kit and need the same recolour (see the delta doc).
Rebuild: `cd tools && python3 hero.py && python3 board_anatomy.py && python3 board_states.py && python3 board_wires.py && python3 board_viewer.py && python3 before_after.py`. Hue count: `python3 huecount.py ../02-hero-main-window.png`.
