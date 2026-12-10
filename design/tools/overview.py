from themes import THEMES
def build_html():
    cells = "".join(f'''<div class="cell"><img src="file:///workspace/gaffer-themes/{t["id"]}-mockup.png"><div class="cap"><div class="n"><span class="dot" style="background:{t["c"]["accent"]}"></span>{t["name"]}{' <span class="rec">RECOMMENDED</span>' if t["id"]=="graphite" else ''}</div><div class="p">{t["pitch"]}</div>
      <div class="chips">{"".join(f'<span style="background:{t["c"][k]}"></span>' for k in ("s0","s1","s3","s5","fg","accent","error","warning"))}{"".join(f'<span style="background:{t["plugs"][k]}"></span>' for k in ("scene","filter","shader","task","color"))}</div></div></div>''' for t in THEMES)
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
    *{{margin:0;padding:0;box-sizing:border-box}} body{{width:2560px;background:#0b0b0c;color:#eee;font-family:Inter;padding:40px 40px 30px}}
    h1{{font-size:34px;font-weight:700}} .sub{{color:#9a9aa2;font-size:16px;margin:6px 0 26px}}
    .g{{display:grid;grid-template-columns:1fr 1fr;gap:28px 32px}}
    .cell img{{width:1224px;height:688.5px;display:block;border-radius:8px;border:1px solid #2a2a2e}}
    .cap{{padding:12px 4px 0;display:grid;grid-template-columns:1fr auto;column-gap:20px}}
    .n{{font-size:22px;font-weight:700;display:flex;align-items:center;gap:10px}} .dot{{width:14px;height:14px;border-radius:50%}}
    .rec{{font-size:11px;letter-spacing:.12em;background:#e9e9ec;color:#111;padding:3px 8px;border-radius:4px}}
    .p{{grid-column:1;color:#b0b0b8;font-size:14px;margin-top:4px}}
    .chips{{grid-column:2;grid-row:1/3;display:flex;gap:4px;align-self:center}} .chips span{{width:22px;height:22px;border-radius:4px;border:1px solid #333}}
    </style></head><body><h1>Gaffer UI — four dark theme directions</h1><div class="sub">Full main window at 2560×1440 per theme (Standard layout: Viewer / Graph Editor left, Node Editor / Hierarchy View right, Timeline). Chips: surfaces · text · accent · status · scene/filter/shader/task/colour wires.</div><div class="g">{cells}</div></body></html>'''
