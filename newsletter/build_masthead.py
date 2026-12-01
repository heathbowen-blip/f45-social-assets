"""Render the newsletter masthead (white, open, Jotform-promo inspired) to a 2x PNG.

Usage: python3 build_masthead.py "Chandler North" "December" "2026" "Gift of F45 · Member spotlight · Holiday hours" out.png
"""
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

FONTS = Path("/home/claude/heathbowen-blip/partners/ig-shared/fonts")
LOGO_WHITE = Path("/home/claude/heathbowen-blip/partners/ig-shared/f45-logo-white.png")
NAVY = (33, 21, 81)
WORK = Path("/home/claude/nl/build")


def navy_logo():
    """Recolor the white F45 logo to navy, keeping the red bars."""
    im = Image.open(LOGO_WHITE).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and r > 180 and g > 150 and b > 150:  # white/near-white strokes
                px[x, y] = (*NAVY, a)
    WORK.mkdir(parents=True, exist_ok=True)
    out = WORK / "f45-logo-navy.png"
    im.save(out)
    return out


def render(studio, month, year, teaser, out):
    logo = navy_logo()
    ghost = (month.upper() + " ") * 4
    html = f"""<!DOCTYPE html><html><head><style>
@font-face{{font-family:GN;src:url('{(FONTS/'GothamNarrow-Black.woff2').as_uri()}');font-weight:900}}
@font-face{{font-family:GN;src:url('{(FONTS/'GothamNarrow-Bold.woff2').as_uri()}');font-weight:700}}
@font-face{{font-family:GN;src:url('{(FONTS/'GothamNarrow-Book.woff2').as_uri()}');font-weight:400}}
html,body{{margin:0;padding:0;background:#fff}}
.m{{position:relative;width:600px;height:290px;overflow:hidden;font-family:GN,Arial,sans-serif;text-align:center;
   background:radial-gradient(120% 90% at 50% 0%,#f4f3fa 0%,#ffffff 62%)}}
.ghost{{position:absolute;left:-40px;right:-40px;white-space:nowrap;font-weight:900;font-size:92px;letter-spacing:2px;
   color:transparent;-webkit-text-stroke:1.2px #e1dfec;line-height:1}}
.g1{{top:-38px}} .g2{{bottom:-44px}}
.in{{position:relative;padding-top:38px}}
.logo{{width:112px;display:block;margin:0 auto 18px}}
.k{{font-weight:700;font-size:11px;letter-spacing:3.2px;color:#d6001c;text-transform:uppercase;margin-bottom:8px}}
.h{{font-weight:900;font-size:78px;line-height:.92;color:#211551;letter-spacing:1px;text-transform:uppercase}}
.pill{{display:inline-block;margin-top:16px;background:#d6001c;color:#fff;font-weight:700;font-size:11.5px;letter-spacing:1.6px;
   text-transform:uppercase;padding:7px 14px 6px}}
.sub{{margin-top:12px;font-weight:400;font-size:12px;letter-spacing:1.5px;color:#6b6788;text-transform:uppercase}}
</style></head><body><div class="m">
<div class="in"><img class="logo" src="{logo.as_uri()}">
<div class="k">The Monthly · {studio}</div>
<div class="h">{month}</div>
<div class="pill">{teaser}</div>
<div class="sub">Your studio news · {month} {year}</div></div></div></body></html>"""
    WORK.mkdir(parents=True, exist_ok=True)
    page_file = WORK / "masthead.html"
    page_file.write_text(html)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 600, "height": 290}, device_scale_factor=2)
        pg.goto(page_file.as_uri())
        pg.wait_for_timeout(800)
        pg.locator(".m").screenshot(path=str(out))
        b.close()
    im = Image.open(out).convert("RGB")
    im.save(out, optimize=True)
    print(out, im.size)


if __name__ == "__main__":
    render(*sys.argv[1:6])
