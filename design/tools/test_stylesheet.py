# Verifies the stylesheet rebuild against the real _StyleSheet.py with PySide6 (no Gaffer install).
import sys, types, json, re, os
os.environ.setdefault("GAFFER_ROOT", "/nonexistent")
sys.path.insert(0, "/workspace/gaffer-themes/src-gaffer/python")
pkg = types.ModuleType("GafferUI"); pkg.__path__ = ["/workspace/gaffer-themes/src-gaffer/python/GafferUI"]; sys.modules["GafferUI"] = pkg
import importlib; ss = importlib.import_module("GafferUI._StyleSheet")
sys.modules["GafferUI.Widget"] = types.ModuleType("GafferUI.Widget")
src = open("/workspace/gaffer-themes/reference/startup/gui/zzTheme.py").read()
fn = src[src.index("def __rebuildStyleSheet"):src.index("def __applyStandardStyle")].replace("__rebuildStyleSheet", "rebuild")
ns = {"sys": sys, "IECore": None, "__rgb": lambda v: tuple(int(x) for x in v)}
exec("def __rgb( v ) :\n\treturn tuple( int( x ) for x in v )\n" + fn.replace("rebuild(", "rebuild(", 1), ns)
for name in ["graphite", "tungsten", "glacier", "gaffer-tape"]:
    before = ss._styleSheet
    theme = json.load(open(f"/workspace/gaffer-themes/tokens/{name}.json"))
    ns["rebuild"](theme)
    out = sys.modules["GafferUI.Widget"]._styleSheet
    left = re.findall(r"\$[a-zA-Z]+", out)
    print(name, "len", len(out), "unsubstituted:", left[:5], "font-size count", out.count(f'font-size: {theme["typography"]["sizePx"]["body"]}px'),
          "accent present", f'rgb({", ".join(map(str, theme["gaffer"]["_StyleSheet._styleColors"]["brightColor"]))})' in out,
          "white-on-accent left", "color: white;" in out)
