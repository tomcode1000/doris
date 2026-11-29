"""Capture the demo-video shots from the live site and the public GitHub evidence.
Each shot is a 1920x1400 slice starting just above an anchor element, so a scene
can pan 320 px through it. Run: python video/capture_shots.py"""

from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent / "film" / "assets" / "shots"
OUT.mkdir(parents=True, exist_ok=True)
SITE = "https://doris-home-b62pz.sprites.app"
GH = "https://github.com/tomcode1000/doris/blob/main"

# name, url, css anchor (None = top of page), offset above anchor
SHOTS = [
    ("01-landing-top", f"{SITE}/", None, 0),
    ("02-landing-activity", f"{SITE}/", ".strip", 420),
    ("03-landing-addresses", f"{SITE}/", ".cta", 260),
    ("04-diary-letter", f"{SITE}/diary", ".entry.letter-entry", 260),
    ("05-case-thread", f"{SITE}/case?id=case-0001", "#thread", 200),
    ("06-case-log", f"{SITE}/case?id=case-0001", ".log", 220),
    ("07-how-journey", f"{SITE}/how-it-works", ".steps.seven", 260),
    ("08-gh-isolation", f"{GH}/docs/runs/2026-11-27-connector-isolation.json", "body", 0),
    ("09-how-keys", f"{SITE}/how-it-works", ".cols3", 300),
    ("10-gh-eval", f"{GH}/docs/EVAL.md", "table", 420),
    ("11-landing-rules", f"{SITE}/", ".rules", 260),
    ("12-landing-addresses", f"{SITE}/", ".cta", 120),
    ("13-landing-header", f"{SITE}/", None, 0),
]

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1536, "height": 864}, device_scale_factor=1.25)  # a 1920 laptop at 125%
    for name, url, anchor, above in SHOTS:
        page.goto(url, wait_until="networkidle", timeout=90000)
        page.wait_for_timeout(1500)  # fonts and live data
        page.add_style_tag(content=".nav{position:static !important}")  # no sticky bar mid-shot
        top = 0
        if anchor and anchor != "body":
            top = page.eval_on_selector(anchor, "e => e.getBoundingClientRect().top + window.scrollY")
            top = max(0, int(top) - above)
        height = page.evaluate("document.documentElement.scrollHeight")
        top = min(top, max(0, height - 1120))
        page.screenshot(path=str(OUT / f"{name}.png"), full_page=True,
                        clip={"x": 0, "y": top, "width": 1536, "height": 1120})
        print(name, "top", top, "page", height)
    b.close()
