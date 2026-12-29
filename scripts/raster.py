"""Raster brand files, drawn from the SVG logo and a render of the site's own globe. Run by hand when the brand changes."""
from playwright.sync_api import sync_playwright
import pathlib; R=pathlib.Path(__file__).resolve().parent.parent/"public"; u=lambda p:(R/p).as_uri()
with sync_playwright() as p:
    b=p.chromium.launch(); 
    def shot(w,h,html,out): g=b.new_page(viewport=dict(width=w,height=h)); f=R/"_t.html"; f.write_text(f"<style>*{{margin:0}}body{{width:{w}px;height:{h}px;background:#000;overflow:hidden;position:relative}}</style>{html}"); g.goto(f.as_uri()); g.wait_for_timeout(500); g.screenshot(path=str(R/out)); g.close(); f.unlink()
    shot(180,180,f'<body style="background:#03080B"><img src="{u("branding/symbol-dark.svg")}" style="width:128px;margin:26px">',"branding/apple-touch-icon.png")
    shot(800,800,f'<body style="background:#03080B"><img src="{u("branding/symbol-dark.svg")}" style="width:520px;margin:140px">',"branding/social-profile.png")
    shot(1200,630,f'<img src="{u("textures/baltimore-3d.webp")}" style="position:absolute;width:1300px;left:-40px;top:-30px"><div style="position:absolute;inset:0;background:linear-gradient(90deg,#000c,transparent 70%)"></div><img src="{u("branding/logo-dark.svg")}" style="position:absolute;left:64px;top:60px;width:470px"><p style="position:absolute;left:64px;bottom:60px;color:#EDF5F7;font:700 58px/1.05 Barlow,Arial;width:700px;text-transform:uppercase">Understanding Earth. Anticipating change.</p>',"branding/open-graph.png")
