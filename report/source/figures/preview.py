"""Render SVG figures to PNG previews (2x) in report/source/prev/ (git-ignored).

    python preview.py ../img/architecture_iso.svg dark:../img/cover_radar.svg

Prefix a path with 'dark:' to preview it on the dark cover background.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parent.parent / "prev"
OUT.mkdir(exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    for arg in sys.argv[1:]:
        dark = arg.startswith("dark:")
        src = pathlib.Path(arg[5:] if dark else arg).resolve()
        pg = b.new_page(device_scale_factor=2)
        pg.goto(src.as_uri())
        if dark:
            pg.evaluate("document.documentElement.style.background='#0B1F3A'")
        svg = pg.query_selector("svg")
        bb = svg.bounding_box()
        pg.set_viewport_size({"width": int(bb["width"]) + 20, "height": int(bb["height"]) + 20})
        svg.screenshot(path=str(OUT / (src.stem + ".png")))
        pg.close()
    b.close()
