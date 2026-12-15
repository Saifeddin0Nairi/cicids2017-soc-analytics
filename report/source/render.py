"""Print report.html to an A4 PDF with headless Chromium and check that every page fits.

    python render.py report.html out.pdf [png_dir]

Prints [page, free pixels above the footer] for each page; a negative value
means that page overflows. With png_dir, also saves one PNG per page.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

FIT_CHECK = """() => [...document.querySelectorAll('.page')].map((p, i) => {
  const foot = p.querySelector('.foot').getBoundingClientRect().top;
  let bottom = 0;
  p.querySelectorAll('*').forEach(e => {
    if (e.closest('.foot') || e.closest('svg defs')) return;
    const r = e.getBoundingClientRect();
    if (r.height > 0 && r.bottom > bottom) bottom = r.bottom;
  });
  return [i + 1, Math.round(foot - bottom)];
})"""

src = pathlib.Path(sys.argv[1]).resolve()
pdf = sys.argv[2]
png_dir = sys.argv[3] if len(sys.argv) > 3 else None

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=1.5)
    page.goto(src.as_uri())
    page.wait_for_timeout(800)
    print(page.evaluate(FIT_CHECK))
    page.pdf(path=pdf, format="A4", print_background=True,
             margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    if png_dir:
        for i, el in enumerate(page.query_selector_all(".page")):
            el.screenshot(path=f"{png_dir}/p{i + 1}.png")
    browser.close()
