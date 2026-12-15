import sys, pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path(sys.argv[1]).resolve(); pdf=sys.argv[2]; pngdir=sys.argv[3] if len(sys.argv)>3 else None
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":794,"height":1123},device_scale_factor=1.5)
    pg.goto(src.as_uri()); pg.wait_for_timeout(800)
    # overflow check: content bottom vs footer per page
    print(pg.evaluate("""()=>[...document.querySelectorAll('.page')].map((p,i)=>{const f=p.querySelector('.foot').getBoundingClientRect().top;let m=0;p.querySelectorAll('*').forEach(e=>{if(e.closest('.foot')||e.closest('svg defs'))return;const r=e.getBoundingClientRect();if(r.height>0&&r.bottom>m&&!e.classList.contains('foot'))m=r.bottom});return [i+1,Math.round(f-m)]})"""))
    pg.pdf(path=pdf,format="A4",print_background=True,margin={"top":"0","bottom":"0","left":"0","right":"0"})
    if pngdir:
        for i,el in enumerate(pg.query_selector_all(".page")): el.screenshot(path=f"{pngdir}/p{i+1}.png")
    b.close()
