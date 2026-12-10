# Gaffer "Calm" Theme Extension

An opt-in Gaffer UI theme implementing the v3 "calm" design: neutral low-chroma graphite surfaces, single azure selection/focus accent (`#5aa2f0`), node selection rings, monochrome node family glyphs, typed port shapes, weighted grey wires (dashed for tasks), dark graph canvas, white render-region frame, and muted gizmo axes.

## Usage

### Option 1: Built-in on `theme/v3-calm-integrated`
Build Gaffer from the `theme/v3-calm-integrated` branch. Launch Gaffer and either:
- Choose **Edit -> Preferences -> UI -> Theme -> Calm** (and restart Gaffer), or
- Launch with `GAFFER_UI_THEME=calm gaffer`.

### Option 2: External Gaffer Extension
On any Gaffer build with the upstream theme PRs (PR 1–PR 10), add this directory to `GAFFER_EXTENSION_PATHS`:

```bash
export GAFFER_EXTENSION_PATHS=/path/to/themes/calm:$GAFFER_EXTENSION_PATHS
GAFFER_UI_THEME=calm gaffer
```

## Layout

- `startup/gui/themeCalm.py` — Lazy registration stub (`GafferUI.Themes.register`).
- `python/GafferThemeCalm/__init__.py` — `CalmTheme( GafferUI.Theme )` implementation.
- `graphics/calmGlyph*.png` — Monochrome (`#b3b8c0`) node family glyphs.
