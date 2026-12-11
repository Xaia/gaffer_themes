import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from playwright.sync_api import sync_playwright
from themes import THEMES
import mockup
OUT = "/workspace/gaffer-themes"
def shoot(page, html, path, w, h, full=False):
    tmp = path.replace(".png", ".html")
    open(tmp, "w").write(html)
    page.set_viewport_size({"width": w, "height": h})
    page.goto("file://" + tmp); page.wait_for_timeout(300)
    page.evaluate("document.fonts.ready")
    page.screenshot(path=path, full_page=full)
if __name__ == "__main__":
    which = sys.argv[1:] or ["mockups"]
    os.makedirs(f"{OUT}/html", exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); page = b.new_page()
        for t in THEMES:
            if "mockups" in which:
                shoot(page, mockup.build_html(t), f"{OUT}/html/{t['id']}-mockup.png", 2560, 1440)
                os.replace(f"{OUT}/html/{t['id']}-mockup.png", f"{OUT}/{t['id']}-mockup.png")
            if "sheets" in which:
                import sheet
                shoot(page, sheet.build_html(t), f"{OUT}/html/{t['id']}-tokens.png", 2560, 1000, full=True)
                os.replace(f"{OUT}/html/{t['id']}-tokens.png", f"{OUT}/{t['id']}-tokens.png")
        if "overview" in which:
            import overview
            shoot(page, overview.build_html(), f"{OUT}/html/overview.png", 2560, 1200, full=True)
            os.replace(f"{OUT}/html/overview.png", f"{OUT}/gaffer-themes-overview.png")
        b.close()
