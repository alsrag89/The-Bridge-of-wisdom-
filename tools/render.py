"""Render a branded 1080x1350 post image.

Usage: python3 tools/render.py spec.json out.png
spec.json (one language): {"lang": "ar" | "en",
            "title": "headline (use <br> for a line break)",
            "subtitle": "optional short line in the same language",
            "numbered": true|false,
            "items": ["line", ...]}   # 3 to 6 items
(older bilingual form still works: no "lang", items as [["Arabic", "English"], ...])
"""
import asyncio, pathlib, html
from playwright.async_api import async_playwright

FONTS = pathlib.Path(__file__).resolve().parent / 'fonts'
import base64
def _u(pkg, f): return 'data:font/woff2;base64,' + base64.b64encode((FONTS/f).read_bytes()).decode()
FACES = "".join(
  "@font-face{font-family:'%s';src:url(%s);font-weight:%d}" % (fam, _u(pkg, f), w)
  for fam, pkg, f, w in [
    ('PlexAr','fontsource-ibm-plex-sans-arabic-5.3.0','ibm-plex-sans-arabic-arabic-400-normal.woff2',400),
    ('PlexAr','fontsource-ibm-plex-sans-arabic-5.3.0','ibm-plex-sans-arabic-arabic-500-normal.woff2',500),
    ('PlexAr','fontsource-ibm-plex-sans-arabic-5.3.0','ibm-plex-sans-arabic-arabic-600-normal.woff2',600),
    ('PlexAr','fontsource-ibm-plex-sans-arabic-5.3.0','ibm-plex-sans-arabic-arabic-700-normal.woff2',700),
    ('Plex','fontsource-ibm-plex-sans-5.3.0','ibm-plex-sans-latin-400-normal.woff2',400),
    ('Plex','fontsource-ibm-plex-sans-5.3.0','ibm-plex-sans-latin-500-normal.woff2',500),
    ('Plex','fontsource-ibm-plex-sans-5.3.0','ibm-plex-sans-latin-600-normal.woff2',600),
    ('Plex','fontsource-ibm-plex-sans-5.3.0','ibm-plex-sans-latin-700-normal.woff2',700),
    ('Amiri','fontsource-amiri-5.3.0','amiri-arabic-700-normal.woff2',700),
  ])
AR = "'PlexAr','Plex',sans-serif"
EN = "'Plex','PlexAr',sans-serif"
CSS = FACES + f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;background:#0b3b2e;color:#fff;font-family:{AR};position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}}
.bridge{{position:absolute;left:0;bottom:0;width:1080px;height:250px;z-index:0}}
.brand{{position:absolute;top:64px;left:80px;right:80px;display:flex;justify-content:space-between;align-items:center}}
.brand .ar{{font-family:Amiri,serif;font-weight:700;font-size:60px;color:#e9c46a;line-height:1}}
.brand .en{{font-family:{EN};font-weight:500;font-size:26px;letter-spacing:.04em;opacity:.8}}
.main{{position:absolute;z-index:1;top:176px;left:80px;right:80px}}
h1{{font-family:{AR};font-weight:700;font-size:76px;line-height:1.3;direction:rtl;text-align:right;letter-spacing:0}}
h2{{font-family:{EN};font-weight:500;font-size:36px;line-height:1.3;margin-top:12px;opacity:.85;text-align:right}}
.rule{{width:110px;height:5px;background:#e9c46a;margin:30px 0 28px auto;border-radius:3px}}
ul{{list-style:none;display:grid;gap:14px}}
li{{display:grid;grid-template-columns:62px 1fr;align-items:center;gap:22px;background:rgba(255,255,255,.07);border:1px solid rgba(233,196,106,.18);border-radius:14px;padding:12px 22px;direction:rtl}}
li b{{width:62px;height:62px;border-radius:50%;background:#e9c46a;color:#0b3b2e;font-family:{EN};font-weight:600;font-size:30px;display:grid;place-items:center}}
li .t{{display:flex;flex-direction:column}}
li .ar{{font-family:{AR};font-weight:600;font-size:34px;line-height:1.35}}
li .en{{font-family:{EN};font-weight:400;font-size:23px;opacity:.75;direction:ltr;text-align:right}}
.roomy{{gap:22px}}.roomy li{{padding:24px 26px;grid-template-columns:74px 1fr}}.roomy li b{{width:74px;height:74px;font-size:36px}}.roomy li .ar{{font-size:40px}}.roomy li .en{{font-size:27px}}
li .one{{font-weight:600;font-size:36px;line-height:1.35}}
.roomy li .one{{font-size:42px}}
body.ar h2{{font-family:{AR};direction:rtl}}
body.ar li .one{{font-family:{AR}}}
body.en h1{{font-family:{EN};direction:ltr;text-align:left;font-size:72px;line-height:1.15;letter-spacing:-.01em}}
body.en h2{{text-align:left}}
body.en .rule{{margin:30px auto 28px 0}}
body.en li{{direction:ltr}}
body.en li .one{{font-family:{EN}}}
.foot{{position:absolute;bottom:58px;left:80px;right:80px;display:flex;justify-content:space-between;font-family:{EN};font-weight:600;font-size:25px;color:#0b3b2e;z-index:2;letter-spacing:.01em}}
"""

def _hangers():
    out=[]
    for span in (0,540):
        for k in range(1,9):
            t=k/9; x=span+540*t; y=300-420*t*(1-t)
            out.append(f'<line x1="{x:.0f}" y1="300" x2="{x:.0f}" y2="{y:.0f}"/>')
    return ''.join(out)
BRIDGE = ('<svg class="bridge" viewBox="0 150 1080 270" preserveAspectRatio="none">'
  '<rect x="0" y="300" width="1080" height="120" fill="#e9c46a"/>'
  '<g stroke="#e9c46a" stroke-width="4" opacity=".5">' + _hangers() + '</g>'
  '<path d="M0 300 Q270 90 540 300 Q810 90 1080 300" fill="none" stroke="#e9c46a" stroke-width="12"/>'
  '</svg>')

FOOT = '<div class="foot"><span>thebridgeofwisdom.co.uk</span><span>WhatsApp 07727 659397</span></div>'

def items(rows, numbered=True):
    out = []
    for i, row in enumerate(rows, 1):
        badge = f'<b>{i}</b>' if numbered else '<b>✓</b>'
        if isinstance(row, str):
            out.append(f'<li>{badge}<span class="t"><span class="one">{html.escape(row)}</span></span></li>')
        else:
            ar, en = row
            out.append(f'<li>{badge}<span class="t"><span class="ar">{html.escape(ar)}</span><span class="en">{html.escape(en)}</span></span></li>')
    cls = ' class="roomy"' if len(rows) <= 4 else ''
    return f'<ul{cls}>' + ''.join(out) + '</ul>'

def page(h1, h2, body, lang='both'):
    sub = f'<h2>{h2}</h2>' if h2 else ''
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{lang}">
<div class="brand"><span class="en">The Bridge of Wisdom</span><span class="ar">جسر الحكمة</span></div>
<div class="main"><h1>{h1}</h1>{sub}<div class="rule"></div>{body}</div>
{BRIDGE}{FOOT}</body></html>"""


async def render(spec, out):
    lang = spec.get('lang', 'both')
    rows = [i if isinstance(i, str) else tuple(i) for i in spec['items']]
    doc = page(spec['title'], html.escape(spec.get('subtitle', '')), items(rows, numbered=spec.get('numbered', False)), lang)
    async with async_playwright() as p:
        exe = next((c for c in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if pathlib.Path(c).exists()), None)
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        await pg.set_content(doc)
        await pg.evaluate('Promise.all([...document.fonts].map(f=>f.load()))')
        bad = await pg.evaluate("[...document.fonts].filter(f=>f.status!=='loaded').map(f=>f.family)")
        assert not bad, f'fonts not loaded: {bad}'
        await pg.wait_for_timeout(200)
        await pg.screenshot(path=out)
        await b.close()

if __name__ == '__main__':
    import json, sys
    asyncio.run(render(json.load(open(sys.argv[1], encoding='utf-8')), sys.argv[2]))
    print('saved', sys.argv[2])
