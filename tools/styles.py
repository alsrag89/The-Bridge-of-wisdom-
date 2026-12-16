"""Eleven branded post designs (1080x1350) for The Bridge of Wisdom.

Usage: python3 tools/styles.py spec.json STYLE out.png
STYLE: a number 0-10 or a name from STYLES.
spec.json: {"lang": "ar"|"en", "title": "...<br>...", "subtitle": "", "numbered": bool, "items": ["...", ...]}
"""
import asyncio, base64, html, json, pathlib, sys
from playwright.async_api import async_playwright

FONTS = pathlib.Path(__file__).resolve().parent / 'fonts'
AR_RANGE = 'U+0600-06FF,U+0750-077F,U+0870-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FEFF'
LA_RANGE = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
FAMILIES = {  # css name: (file prefix, weights, has latin)
    'Readex': ('readex-pro', (300, 400, 600, 700), True),
    'Alex': ('alexandria', (300, 500, 700, 800), True),
    'Messiri': ('el-messiri', (500, 700), True),
    'Tajawal': ('tajawal', (400, 500, 700), True),
    'NotoKufi': ('noto-kufi-arabic', (400, 500, 700, 800), True),
    'Reem': ('reem-kufi', (500, 700), True),
    'Amiri': ('amiri', (700,), True),
    'PlexAr': ('ibm-plex-sans-arabic', (400, 500, 600, 700), False),
    'Plex': ('ibm-plex-sans', (400, 500, 600, 700), None),
}
def _faces():
    out = []
    def face(fam, f, w, rng=None):
        p = FONTS / f
        if p.exists():
            src = 'data:font/woff2;base64,' + base64.b64encode(p.read_bytes()).decode()
            r = f';unicode-range:{rng}' if rng else ''
            out.append(f"@font-face{{font-family:'{fam}';src:url({src});font-weight:{w}{r}}}")
    for fam, (pre, ws, latin) in FAMILIES.items():
        for w in ws:
            if latin is None:
                face(fam, f'{pre}-latin-{w}-normal.woff2', w)
            else:
                face(fam, f'{pre}-arabic-{w}-normal.woff2', w, AR_RANGE if latin else None)
                if latin:
                    face(fam, f'{pre}-latin-{w}-normal.woff2', w, LA_RANGE)
    return ''.join(out)
FACES = _faces()

AR_DIG = '٠١٢٣٤٥٦٧٨٩'
CHECK = '<svg aria-hidden="true" viewBox="0 0 24 24" width="55%" height="55%" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

class C:  # rendering context
    def __init__(s, spec):
        s.lang = spec.get('lang', 'ar'); s.ar = s.lang == 'ar'
        s.dir = 'rtl' if s.ar else 'ltr'
        s.title = spec['title']
        s.sub = html.escape(spec.get('subtitle') or '')
        s.items = [html.escape(x if isinstance(x, str) else (x[0] if s.ar else x[1])) for x in spec['items']]
        s.numbered = spec.get('numbered', False)
        s.n = len(s.items)
    def num(s, i, pad=False):
        t = f'{i:02d}' if pad else str(i)
        return ''.join(AR_DIG[int(c)] for c in t) if s.ar else t
    def badge(s, i, pad=False):
        return s.num(i, pad) if s.numbered else CHECK
    def foot(s, color=''):
        ph = '<bdi dir="ltr">07727 659397</bdi>'
        wa = f'واتساب {ph}' if s.ar else f'WhatsApp {ph}'
        return f'<div class="ftr"><span dir="ltr">thebridgeofwisdom.co.uk</span><span>{wa}</span></div>'
    def subp(s, cls='sub'):
        return f'<p class="{cls}">{s.sub}</p>' if s.sub else ''

BASE = "*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;overflow:hidden}.root{width:1080px;height:1350px;position:relative;overflow:hidden;display:flex;flex-direction:column;-webkit-font-smoothing:antialiased}.ftr{margin-top:auto;display:flex;justify-content:space-between;align-items:center}h1{font-weight:700}"
def fam(c, ar, en=None):  # font stack by language
    return f"'{ar}','Plex','PlexAr',sans-serif" if c.ar else f"'{en or ar}','Plex',sans-serif"

# ---------------------------------------------------------------- 0 classic green (original)
def s_classic(c):
    import importlib.util
    spec = importlib.util.spec_from_file_location('r', pathlib.Path(__file__).with_name('render.py'))
    r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
    return None, r.page(c.title, c.sub, r.items([html.unescape(i) for i in c.items], numbered=c.numbered), c.lang)

# ---------------------------------------------------------------- 1 geometric frame
def s_geometric(c):
    import math
    def star(cx, cy, r, ri):
        return ' '.join(f"{cx+(r if k%2==0 else ri)*math.cos(math.pi/8*k-math.pi/2):.1f},{cy+(r if k%2==0 else ri)*math.sin(math.pi/8*k-math.pi/2):.1f}" for k in range(16))
    tile = f"<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><polygon points='{star(60,60,40,30)}' fill='none' stroke='%23c9a24a' stroke-width='1.4' opacity='.35'/></svg>"
    css = f"""body{{background:#0a3a2c url("data:image/svg+xml;utf8,{tile}")}}
.root{{font-family:{fam(c,'PlexAr')};color:#fff;padding:56px}}
.fr{{flex:1;border:3px solid #c9a24a;border-radius:6px;background:linear-gradient(180deg,#0b4232f5,#08311ff5);position:relative;display:flex;flex-direction:column;align-items:center;padding:64px 80px 44px;text-align:center}}
.fr:before{{content:'';position:absolute;inset:12px;border:1px solid #c9a24a88;pointer-events:none}}
.bn{{font:700 54px Amiri,serif;color:#e3c06a}}
h1{{font-size:70px;line-height:1.25;margin-top:20px}}
.sub{{color:#e3c06a;font-size:31px;margin-top:10px}}
ol{{list-style:none;width:100%;margin:44px 0 auto;display:grid;gap:12px}}
li{{display:flex;align-items:center;gap:22px;font-size:37px;font-weight:600;border-bottom:1px solid #c9a24a55;padding-bottom:14px;text-align:start}}
li b{{flex:none;width:58px;height:58px;display:grid;place-items:center;font-size:28px;color:#0a3a2c;background:#e3c06a;clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%)}}
.ftr{{width:100%;color:#e3c06a;font:600 25px 'Plex','PlexAr',sans-serif}}"""
    body = f"""<div class="fr"><div class="bn">جسر الحكمة</div>
<svg width="70" height="70" style="margin-top:auto"><polygon points="{star(35,35,33,25)}" fill="#e3c06a"/><circle cx="35" cy="35" r="11" fill="#0b4232"/></svg>
<h1>{c.title}</h1>{c.subp()}<ol class="fit">{''.join(f'<li><b>{c.badge(i)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol>{c.foot()}</div>"""
    return css, body

# ---------------------------------------------------------------- 2 editorial white
def s_editorial(c):
    css = f""".root{{background:#fbfaf6;color:#0b3b2e;font-family:{fam(c,'PlexAr')};padding:80px 110px 70px}}
.root:before{{content:'';position:absolute;top:0;inset-inline-start:0;width:22px;height:100%;background:#0b3b2e}}
.br{{display:flex;justify-content:space-between;align-items:baseline}}.br b{{font:700 50px Amiri,serif}}.br span{{font:600 21px Plex;color:#8a7a4a;letter-spacing:.08em}}
h1{{font-size:92px;line-height:1.12;margin-top:70px}}
.sub{{font-size:31px;color:#6b6b5e;margin-top:20px}}
ol{{list-style:none;margin-top:50px}}
li{{display:grid;grid-template-columns:110px 1fr;align-items:center;border-top:2px solid #0b3b2e;padding:22px 0 20px;font-size:41px;font-weight:600}}
li:last-child{{border-bottom:2px solid #0b3b2e}}
li b{{font:700 42px 'Plex','PlexAr';color:#b8892b;display:flex;align-items:center;height:48px;width:48px}}
.ftr{{font:600 24px 'Plex','PlexAr',sans-serif}}"""
    body = f"""<div class="br"><b>جسر الحكمة</b><span>THE BRIDGE OF WISDOM</span></div><h1>{c.title}</h1>{c.subp()}
<ol class="fit">{''.join(f'<li><b>{c.badge(i, True)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 3 gold split
def s_goldsplit(c):
    cols = 2 if c.n > 3 else 1
    css = f""".root{{background:#0b3b2e;font-family:{fam(c,'PlexAr')}}}
.top{{background:#e9c46a;padding:70px 90px 80px;color:#0b3b2e}}.top .b{{font:700 44px Amiri,serif}}
h1{{margin-top:36px;font-size:96px;line-height:1.1}}.top .sub{{font-size:32px;margin-top:14px;font-weight:500}}
ol{{list-style:none;margin:56px 90px 0;display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:20px}}
li{{background:#ffffff12;border-radius:20px;padding:26px 28px;color:#fff;font-size:36px;font-weight:600;line-height:1.3;min-height:150px}}
li:nth-child(odd):last-child{{grid-column:1/-1;min-height:0}}
li b{{display:flex;align-items:center;height:40px;font:700 30px 'Plex','PlexAr';color:#e9c46a;margin-bottom:8px}}
li b svg{{width:40px;height:40px}}
.ftr{{margin-inline:90px;padding:40px 0 60px;font:600 25px 'Plex','PlexAr',sans-serif;color:#e9c46a}}"""
    lbl = (lambda i: f'المرحلة {c.num(i)}' if c.ar else f'Stage {i}') if c.numbered else (lambda i: CHECK)
    body = f"""<div class="top"><div class="b">جسر الحكمة</div><h1>{c.title}</h1>{c.subp()}</div>
<ol class="fit">{''.join(f'<li><b>{lbl(i)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 4 arch, green night
def s_archgreen(c):
    css = f""".root{{background:radial-gradient(ellipse at 50% 30%,#14533f,#062519 70%);font-family:{fam(c,'PlexAr')};color:#fff;align-items:center;padding:56px 110px 58px}}
.b{{font:700 46px Amiri,serif;color:#d9b45a}}
.arch{{margin-top:26px;width:100%;flex:1;border:4px solid #d9b45a;border-radius:430px 430px 24px 24px;background:#ffffff08;position:relative;padding:190px 60px 30px;text-align:center;display:flex;flex-direction:column;align-items:center}}
.arch:before{{content:'';position:absolute;inset:16px;border:1.5px solid #d9b45a77;border-radius:414px 414px 14px 14px;pointer-events:none}}
h1{{font-size:66px;line-height:1.25}}.sub{{color:#d9b45a;font-size:29px;margin-top:12px}}
ol{{list-style:none;margin-top:36px;width:100%;text-align:start}}
li{{display:flex;align-items:center;gap:20px;font-size:35px;font-weight:500;padding:16px 10px;border-bottom:1px dashed #d9b45a66}}
li b{{width:52px;height:52px;border-radius:50%;border:2px solid #d9b45a;color:#d9b45a;display:grid;place-items:center;font:600 26px 'PlexAr','Plex';flex:none}}
.ftr{{width:100%;margin-top:26px;font:600 25px 'Plex','PlexAr',sans-serif;color:#d9b45a}}"""
    body = f"""<div class="b">جسر الحكمة</div><div class="arch"><h1>{c.title}</h1>{c.subp()}
<ol class="fit">{''.join(f'<li><b>{c.badge(i)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol></div>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 5 sage timeline
def s_sage(c):
    css = f""".root{{background:#e8efe9;color:#123a2e;font-family:{fam(c,'PlexAr')}}}
.head{{background:#123a2e;color:#fff;padding:70px 90px 56px;border-end-start-radius:120px}}
.head .b{{display:flex;justify-content:space-between;align-items:center}}.head .b b{{font:700 44px Amiri,serif;color:#e9c46a}}.head .b span{{font:600 20px Plex;letter-spacing:.1em;opacity:.7}}
h1{{margin-top:44px;font-size:76px;line-height:1.15}}.head .sub{{font-size:30px;color:#e9c46a;margin-top:12px}}
.tl{{margin:56px 90px 0;position:relative}}
.tl:before{{content:'';position:absolute;inset-inline-start:31px;top:30px;bottom:30px;width:4px;background:#e9c46a}}
.st{{position:relative;display:flex;align-items:center;gap:30px;margin-bottom:24px}}
.st b{{flex:none;width:66px;height:66px;border-radius:50%;background:#123a2e;color:#e9c46a;display:grid;place-items:center;font:700 30px 'Plex','PlexAr';box-shadow:0 0 0 6px #e8efe9}}
.st div{{flex:1;background:#fff;border-radius:18px;padding:24px 30px;font-size:37px;font-weight:600;box-shadow:0 6px 18px #123a2e14}}
.ftr{{margin-inline:90px;padding:30px 0 52px;font:600 24px 'Plex','PlexAr',sans-serif}}"""
    body = f"""<div class="head"><div class="b"><b>جسر الحكمة</b><span>THE BRIDGE OF WISDOM</span></div><h1>{c.title}</h1>{c.subp()}</div>
<div class="tl fit">{''.join(f'<div class="st"><b>{c.badge(i)}</b><div>{t}</div></div>' for i,t in enumerate(c.items,1))}</div>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 6 midnight & copper
def s_copper(c):
    cols = 1 if c.n <= 3 else 2
    css = f""".root{{background:#0F1B2D;color:#F4EDE4;font-family:{fam(c,'Readex')};padding:84px 88px 0}}
.ring{{position:absolute;inset-inline-end:-170px;top:-150px;opacity:.18}}
.br{{display:flex;justify-content:space-between;align-items:center;position:relative}}.br b{{font:700 52px Amiri,serif;color:#E9A877}}.br span{{font-size:20px;letter-spacing:.18em;color:#9FB0C6}}
h1{{margin-top:80px;font-size:96px;line-height:1.15;color:#fff}}
.sub{{margin-top:22px;font-size:32px;font-weight:300;color:#C9D3E0}}
ol{{list-style:none;margin-top:56px;display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:20px}}
li{{background:#172741;border:1px solid #2A3C5A;border-radius:22px;padding:38px 30px;display:flex;align-items:center;gap:22px;font-size:32px;font-weight:600;line-height:1.3}}
li:last-child{{background:#C8794A;border-color:#C8794A;color:#0F1B2D}}
li:nth-child(odd):last-child{{grid-column:1/-1}}
li b{{font-size:46px;font-weight:700;color:#E9A877;line-height:1;flex:none;display:flex;align-items:center}}li b svg{{width:46px;height:46px}}li:last-child b{{color:#0F1B2D}}
.ftr{{margin-inline:-88px;padding:34px 88px;border-top:1px solid #2A3C5A;font-size:26px;color:#C9D3E0}}.ftr bdi{{color:#E9A877;font-weight:600}}"""
    ring = '<svg class="ring" aria-hidden="true" width="520" height="520"><circle cx="260" cy="260" r="250" fill="none" stroke="#C8794A" stroke-width="2"/><circle cx="260" cy="260" r="200" fill="none" stroke="#C8794A"/><circle cx="260" cy="260" r="150" fill="none" stroke="#C8794A"/></svg>'
    body = f"""{ring}<div class="br"><b>جسر الحكمة</b><span>THE BRIDGE OF WISDOM</span></div><h1>{c.title}</h1>{c.subp()}
<ol class="fit">{''.join(f'<li><b>{c.badge(i)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 7 sand & terracotta
def s_terracotta(c):
    css = f""".root{{background:#F3E9DC;color:#2B1D14;font-family:{fam(c,'PlexAr')}}}
.hd{{background:#A8461F;color:#FFF6EC;padding:60px 88px 76px;position:relative}}
.hd .b{{display:flex;justify-content:space-between;align-items:center}}.hd .b b{{font:700 34px {fam(c,'Alex')}}}.hd .b span{{font-size:18px;letter-spacing:.2em;opacity:.85}}
h1{{margin-top:60px;font-family:{fam(c,'Alex')};font-weight:800;font-size:92px;line-height:1.1}}
.hd .sub{{margin-top:16px;font:300 40px {fam(c,'Alex')}}}
.dot{{position:absolute;inset-inline-end:88px;bottom:-56px;width:112px;height:112px;border-radius:50%;background:#2B1D14;color:#F3C99B;display:grid;place-items:center;font:800 56px {fam(c,'Alex')}}}
ol{{list-style:none;padding:70px 88px 0}}
li{{display:grid;grid-template-columns:96px 1fr;align-items:center;padding:20px 0;border-bottom:1.5px solid #D9C4AC;font-size:36px;font-weight:600}}li:last-child{{border:0}}
li b{{font:700 40px {fam(c,'Alex')};color:#A8461F;display:flex;align-items:center;height:48px}}li b svg{{width:44px;height:44px}}
.ftr{{padding:30px 88px;background:#2B1D14;color:#F3E9DC;font-size:25px}}.ftr bdi{{color:#F3C99B;font-weight:600}}"""
    body = f"""<div class="hd"><div class="b"><b>جسر الحكمة</b><span>THE BRIDGE OF WISDOM</span></div><h1>{c.title}</h1>{c.subp()}<div class="dot">{c.num(c.n)}</div></div>
<ol class="fit">{''.join(f'<li><b>{c.badge(i, True)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 8 royal plum arch
def s_plum(c):
    css = f""".root{{background:#35193F;color:#F7EEF5;font-family:{fam(c,'Tajawal')};align-items:center;padding-top:66px}}
.b{{font:700 44px {fam(c,'Messiri')};color:#E7B75F}}
.arch{{margin-top:32px;width:920px;flex:1;border:3px solid #E7B75F;border-bottom:0;border-radius:460px 460px 0 0;padding:100px 90px 30px;background:#42204E;display:flex;flex-direction:column;align-items:center;text-align:center}}
h1{{margin-top:22px;font-family:{fam(c,'Messiri')};font-size:76px;line-height:1.2;color:#fff}}
.sub{{margin-top:12px;font-size:30px;color:#D9BFD6}}
ol{{list-style:none;margin-top:40px;width:100%;display:flex;flex-direction:column;gap:14px;text-align:start}}
li{{display:flex;align-items:center;gap:22px;background:#52295F;border-radius:999px;padding:11px 18px;font-size:32px;font-weight:500}}
li b{{width:56px;height:56px;border-radius:50%;background:#E7B75F;color:#35193F;display:grid;place-items:center;font-weight:700;font-size:28px;flex:none}}
.ftr{{width:100%;padding:28px 80px;background:#E7B75F;color:#35193F;font-size:25px;font-weight:700}}"""
    body = f"""<div class="b">جسر الحكمة</div><div class="arch">
<svg aria-hidden="true" width="60" height="60" viewBox="0 0 64 64"><path d="M32 4 L38 26 L60 32 L38 38 L32 60 L26 38 L4 32 L26 26 Z" fill="#E7B75F"/></svg>
<h1>{c.title}</h1>{c.subp()}<ol class="fit">{''.join(f'<li><b>{c.badge(i)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol></div>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 9 teal & coral tiles
def s_teal(c):
    cols = 1 if c.n <= 3 else (3 if c.n % 3 == 0 else 2)
    css = f""".root{{background:#fff;color:#0B2F38;font-family:{fam(c,'NotoKufi')};padding:80px 80px 0}}
.blob{{position:absolute;top:-150px;inset-inline-end:-150px;width:260px;height:260px;border-radius:50%;background:#F26B4F}}
.br{{display:flex;justify-content:space-between;align-items:center;position:relative}}.br b{{font-weight:800;font-size:36px;color:#0E4D5C}}.br span{{font:500 18px Plex;letter-spacing:.18em;color:#4E6B72}}
.tag{{margin-top:56px;align-self:flex-start;background:#E3F1F3;color:#0E4D5C;font-weight:700;font-size:24px;padding:8px 22px;border-radius:999px}}
h1{{margin-top:22px;font-weight:800;font-size:82px;line-height:1.25;color:#0E4D5C}}
.sub{{margin-top:14px;font-size:28px;color:#4E6B72}}
ol{{list-style:none;margin-top:46px;display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:18px}}
li{{background:#E3F1F3;border-radius:26px;padding:28px 26px;min-height:{230 if cols==3 else 190 if cols==2 else 0}px;display:flex;flex-direction:{'row' if cols==1 else 'column'};align-items:{'center' if cols==1 else 'stretch'};justify-content:{'flex-start' if cols==1 else 'space-between'};gap:{26 if cols==1 else 16}px;font-weight:700;font-size:30px;line-height:1.45}}
li:first-child{{background:#0E4D5C;color:#fff}}li:last-child{{background:#F26B4F;color:#fff}}
li:nth-child(odd):last-child{{grid-column:{'auto' if cols==3 else '1/-1'}}}
li b{{font-weight:800;font-size:52px;color:#F26B4F;line-height:1;display:flex}}li b svg{{width:52px;height:52px}}li:first-child b{{color:#F9A48F}}li:last-child b{{color:#0B2F38}}
.ftr{{margin-inline:-80px;padding:30px 80px;background:#0E4D5C;color:#fff;font-size:24px}}.ftr bdi{{color:#F9A48F;font-weight:700}}"""
    tag = 'جسر الحكمة' if c.ar else 'The Bridge of Wisdom'
    body = f"""<div class="blob"></div><div class="br"><b>جسر الحكمة</b><span>THE BRIDGE OF WISDOM</span></div><div class="tag">{tag}</div>
<h1>{c.title}</h1>{c.subp()}<ol class="fit">{''.join(f'<li><b>{c.badge(i, True)}</b>{t}</li>' for i,t in enumerate(c.items,1))}</ol>{c.foot()}"""
    return css, body

# ---------------------------------------------------------------- 10 indigo & saffron timeline
def s_indigo(c):
    css = f""".root{{background:#22265E;color:#F3F1FA;font-family:{fam(c,'PlexAr')};padding:80px 88px 0}}
.orn{{position:absolute;inset-inline-end:-150px;top:120px;opacity:.12}}
.br{{display:flex;justify-content:space-between;align-items:center;position:relative}}.br b{{font:700 42px {fam(c,'NotoKufi')};color:#F2A93B}}.br span{{font-size:18px;letter-spacing:.18em;color:#A7ABDA}}
h1{{margin-top:64px;font-family:{fam(c,'NotoKufi')};font-size:88px;line-height:1.2;color:#fff;position:relative}}
.sub{{margin-top:14px;font-size:30px;color:#C7CAEB;position:relative}}
.tl{{margin-top:52px;position:relative;display:flex;flex-direction:column;gap:24px}}
.tl:before{{content:'';position:absolute;inset-inline-start:29px;top:30px;bottom:30px;width:3px;background:#F2A93B}}
.st{{display:flex;align-items:center;gap:28px;position:relative}}
.st b{{width:62px;height:62px;border-radius:50%;background:#F2A93B;color:#22265E;display:grid;place-items:center;font-weight:700;font-size:30px;font-family:{fam(c,'NotoKufi')};flex:none}}
.st span{{flex:1;background:#2E3378;border-radius:16px;padding:18px 28px;font-size:33px;font-weight:600}}
.ftr{{margin-inline:-88px;padding:30px 88px;background:#F2A93B;color:#22265E;font-size:25px;font-weight:600;position:relative}}"""
    orn = '<svg class="orn" aria-hidden="true" width="560" height="560" viewBox="0 0 100 100"><rect x="20" y="20" width="60" height="60" fill="none" stroke="#F2A93B" stroke-width="1.2"/><rect x="20" y="20" width="60" height="60" fill="none" stroke="#F2A93B" stroke-width="1.2" transform="rotate(45 50 50)"/><circle cx="50" cy="50" r="18" fill="none" stroke="#F2A93B" stroke-width="1.2"/></svg>'
    body = f"""{orn}<div class="br"><b>جسر الحكمة</b><span>THE BRIDGE OF WISDOM</span></div><h1>{c.title}</h1>{c.subp()}
<div class="tl fit">{''.join(f'<div class="st"><b>{c.badge(i)}</b><span>{t}</span></div>' for i,t in enumerate(c.items,1))}</div>{c.foot()}"""
    return css, body

STYLES = ['classic', 'geometric', 'editorial', 'goldsplit', 'archgreen', 'sage', 'copper', 'terracotta', 'plum', 'teal', 'indigo']
FUNCS = [s_classic, s_geometric, s_editorial, s_goldsplit, s_archgreen, s_sage, s_copper, s_terracotta, s_plum, s_teal, s_indigo]

def document(spec, style):
    i = style if isinstance(style, int) else STYLES.index(style)
    c = C(spec)
    css, body = FUNCS[i](c)
    if css is None:
        return body
    return (f'<!doctype html><html lang="{c.lang}" dir="{c.dir}"><head><meta charset="utf-8"><style>{FACES}{BASE}{css}</style></head>'
            f'<body><div class="root" dir="{c.dir}">{body}</div></body></html>')

FIT_JS = """() => {
  const H = 1350, root = document.querySelector('.root') || document.body;
  const over = () => { const f = document.querySelector('.ftr, .foot'); if (!f) return false;
    const r = f.getBoundingClientRect(); return r.bottom > H + 1 || root.scrollHeight > H + 1; };
  const fit = document.querySelector('.fit'); const n = fit ? fit.children.length : 0;
  let z = n <= 3 ? 1.3 : n == 4 ? 1.2 : n == 5 ? 1.08 : 1; if (fit) fit.style.zoom = z;
  while (fit && over() && z > 0.6) { z -= 0.03; fit.style.zoom = z; }
  return {zoom: z, overflow: over()};
}"""

async def render_many(jobs, browser=None):
    """jobs: list of (spec, style, out_path). Returns list of fit results."""
    res = []
    async with async_playwright() as p:
        exe = next((x for x in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if pathlib.Path(x).exists()), None)
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for spec, style, out in jobs:
            await pg.set_content(document(spec, style))
            await pg.evaluate('Promise.all([...document.fonts].map(f=>f.load()))')
            bad = await pg.evaluate("[...document.fonts].filter(f=>f.status==='error').map(f=>f.family)")
            assert not bad, f'fonts failed: {bad}'
            fit = await pg.evaluate(FIT_JS)
            await pg.wait_for_timeout(80)
            kw = {'type': 'jpeg', 'quality': 92} if str(out).endswith('.jpg') else {}
            await pg.screenshot(path=str(out), **kw)
            res.append(fit)
        await b.close()
    return res

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    st = sys.argv[2]; st = int(st) if st.isdigit() else st
    print(asyncio.run(render_many([(spec, st, sys.argv[3])])))
