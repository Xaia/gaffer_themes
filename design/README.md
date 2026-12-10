# Gaffer UI theme designs

Design material for a modern, modular Gaffer UI: theme concepts, the v2 and v3 "calm" node graph / viewer redesigns, and an upstream-friendly implementation plan. Nothing in this folder changes Gaffer code; it is documentation, mockups and prototypes.

The file/line references in the docs were checked against **GafferHQ/gaffer `main` @ `3cce433`** (Merge PR #7310).

## Recommended reading order

1. **[plan/gaffer-v3-upstream-plan.md](plan/gaffer-v3-upstream-plan.md)**: the implementation plan for the approved v3 calm look. Modular theme system (each look is a self-contained theme package, picked with a preference or `GAFFER_UI_THEME`), stock Gaffer stays the default, split into 10 small upstream PRs, with a list of points to raise with the maintainers first.
2. **[v3-calm/](v3-calm/)**: the approved v3 "calm" boards and `gaffer-v3-colour-delta.md`. Where the delta disagrees with v2 on colour, the delta wins.
3. **[v2-redesign/](v2-redesign/)**: the v2 Graph Editor / Viewer redesign boards and `gaffer-v2-implementation.md` (maps every element to Gaffer classes and files, with effort estimates).
4. **v1 theme tokens**: [gaffer-themes-tokens.md](gaffer-themes-tokens.md) and [tokens/](tokens/), four dark theme concepts (Graphite, Tungsten, Glacier, Gaffer Tape).
5. **[reference/startup/gui/zzTheme.py](reference/startup/gui/zzTheme.py)**: prototype startup loader for the v1 themes.

## Folder index

| Path | What |
|---|---|
| `plan/` | `gaffer-v3-upstream-plan.md`, the upstream-friendly implementation plan |
| `v3-calm/` | v3 calm boards (PNG), HTML sources in `html/`, generators in `tools/`, `gaffer-v3-colour-delta.md`, `README.md` |
| `v2-redesign/` | v2 boards (PNG), HTML sources in `html/`, generators in `tools/`, `gaffer-v2-implementation.md`, `README.md` |
| `gaffer-themes-tokens.md` | v1 token handoff doc for the four theme concepts |
| `tokens/` | v1 machine-readable tokens (`*.json`) |
| `gaffer-themes-overview.png`, `*-mockup.png`, `*-tokens.png` | v1 overview, mockups and token sheets for the four concepts |
| `html/` | HTML/SVG sources of the v1 boards |
| `tools/` | v1 generators (mockups, token sheets, overview, JSON/Markdown export) |
| `reference/startup/gui/zzTheme.py` | v1 prototype theme loader (Gaffer startup script) |

The board PNGs were rendered from the HTML sources with Playwright + headless Chromium (see the per-folder READMEs for rebuild commands).
