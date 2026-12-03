"""Générateur de carrousels Panier Malin.
Usage : python3 gen.py spec.json dossier_sortie
spec = {"theme": "creme|vert|jaune|nuit", "slides": [ {kind, ...}, ... ]}
kinds :
  cover        {title, sub?, photo?, highlight?}      -> 1re slide (hook)
  photo_text   {photo, title, text?}                  -> photo plein cadre + texte
  number       {n, title, text?}                      -> erreur/astuce numérotée
  text         {tag?, title, text?}                   -> slide texte
  list         {tag?, title, items:[..]}              -> liste à coches
  ticket       {day?, emoji?, title, lines:[[nom,prix]], total} -> ticket de caisse
  big          {value, label, text?}                  -> gros chiffre
  cta          {title, text?, button?}                -> dernière slide
Les photos sont des noms de fichiers du dossier photos/ (sans .jpg).
"""
import asyncio, base64, html, json, os, sys
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, "photos")
THEMES = {
 "creme": ("#FFF6E9", "#1E3D2F", "#FFC93C", "#FF6B4A"),
 "vert":  ("#1E3D2F", "#FFF6E9", "#FFC93C", "#FF8A6B"),
 "jaune": ("#FFC93C", "#1E3D2F", "#FFF6E9", "#C2410C"),
 "nuit":  ("#111827", "#F9FAFB", "#34D399", "#FBBF24"),
}
e = lambda s: html.escape(str(s or "")).replace("« ", "«&nbsp;").replace(" »", "&nbsp;»").replace(" :", "&nbsp;:").replace(" ?", "&nbsp;?").replace(" !", "&nbsp;!")

def photo_url(name):
    p = os.path.join(PHOTOS, name + ".jpg")
    with open(p, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()

def css(bg, fg, acc, hot):
    return f"""*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:'Poppins',sans-serif;background:{bg};color:{fg}}}
.s{{width:1080px;height:1350px;padding:120px 96px;position:relative;display:flex;flex-direction:column;justify-content:center}}
.tag{{font-weight:700;font-size:34px;letter-spacing:2px;text-transform:uppercase;opacity:.75;margin-bottom:34px}}
h1{{font-weight:800;font-size:108px;line-height:1.05;letter-spacing:-2px}}
h2{{font-weight:800;font-size:84px;line-height:1.07;letter-spacing:-1.5px}}
p{{font-weight:500;font-size:46px;line-height:1.3;margin-top:40px}}
.hl{{background:linear-gradient(180deg,transparent 19%,{acc} 19%,{acc} 90%,transparent 90%);color:#1E3D2F;padding:0 14px;border-radius:12px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.num{{font-weight:800;font-size:220px;line-height:.9;color:{hot};margin-bottom:10px}}
.big{{font-weight:800;font-size:250px;line-height:.95;color:{hot};letter-spacing:-6px}}
.foot{{position:absolute;left:96px;right:96px;bottom:64px;display:flex;justify-content:space-between;font-weight:700;font-size:30px;opacity:.8}}
.swipe{{position:absolute;right:96px;bottom:140px;font-weight:800;font-size:44px}}
ul{{list-style:none;margin-top:36px}}
li{{font-weight:600;font-size:44px;line-height:1.25;margin:26px 0;padding-left:72px;position:relative}}
li:before{{content:'✓';position:absolute;left:0;top:0;width:52px;height:52px;border-radius:50%;background:{acc};color:#1E3D2F;font-size:32px;font-weight:800;display:flex;align-items:center;justify-content:center}}
.btn{{margin-top:56px;display:inline-block;background:{fg};color:{bg};font-weight:800;font-size:46px;padding:26px 42px;border-radius:24px;align-self:flex-start}}
.ph{{position:absolute;inset:0;background-size:cover;background-position:center}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.05) 25%,rgba(0,0,0,.82) 100%)}}
.onph{{position:relative;color:#fff;justify-content:flex-end;padding-bottom:180px}}
.onph .foot{{color:#fff}}
.r{{width:940px;background:#FFFDF7;color:#1d1d1d;padding:70px 80px 80px;box-shadow:0 30px 60px rgba(0,0,0,.35);transform:rotate(-1.2deg);align-self:center;position:relative}}
.r:after{{content:'';position:absolute;left:0;right:0;bottom:-24px;height:24px;background:linear-gradient(-45deg,transparent 16px,#FFFDF7 0),linear-gradient(45deg,transparent 16px,#FFFDF7 0);background-size:32px 32px}}
.day{{font-weight:800;font-size:50px;letter-spacing:6px;color:#E8553A;text-align:center}}
.em{{font-size:140px;text-align:center;line-height:1.1}}
.dish{{font-weight:800;font-size:72px;line-height:1.05;text-align:center;margin:10px 0}}
hr{{border:none;border-top:4px dashed #bbb;margin:28px 0}}
.l{{display:flex;font-family:'DejaVu Sans Mono',monospace;font-size:38px;margin:18px 0}}
.l .d{{flex:1;border-bottom:3px dotted #aaa;margin:0 12px 10px}}
.tot{{display:flex;justify-content:space-between;font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:54px}}
"""

def body(sl, i, n):
    k = sl["kind"]; foot = f'<div class="foot"><span>@paniermalin.site</span><span>{i}/{n}</span></div>'
    if k == "cover":
        t = e(sl["title"])
        if sl.get("highlight"): t = t.replace(e(sl["highlight"]), f'<span class="hl">{e(sl["highlight"])}</span>', 1)
        sub = f'<p>{e(sl["sub"])}</p>' if sl.get("sub") else ""
        if sl.get("photo"):
            return f'<div class="ph" style="background-image:url({photo_url(sl["photo"])})"></div><div class="shade"></div><div class="s onph"><div class="swipe" style="top:70px;bottom:auto">Swipe →</div><h1>{t}</h1>{sub}{foot}</div>'
        return f'<div class="s"><div class="tag">Panier Malin</div><h1>{t}</h1>{sub}<div class="swipe">Swipe →</div>{foot}</div>'
    if k == "photo_text":
        tx = f'<p>{e(sl["text"])}</p>' if sl.get("text") else ""
        return f'<div class="ph" style="background-image:url({photo_url(sl["photo"])})"></div><div class="shade"></div><div class="s onph"><h2>{e(sl["title"])}</h2>{tx}{foot}</div>'
    if k == "number":
        tx = f'<p>{e(sl["text"])}</p>' if sl.get("text") else ""
        return f'<div class="s"><div class="num">{e(sl["n"])}</div><h2>{e(sl["title"])}</h2>{tx}{foot}</div>'
    if k == "text":
        tag = f'<div class="tag">{e(sl["tag"])}</div>' if sl.get("tag") else ""
        tx = f'<p>{e(sl["text"])}</p>' if sl.get("text") else ""
        return f'<div class="s">{tag}<h2>{e(sl["title"])}</h2>{tx}{foot}</div>'
    if k == "list":
        tag = f'<div class="tag">{e(sl["tag"])}</div>' if sl.get("tag") else ""
        lis = "".join(f"<li>{e(x)}</li>" for x in sl["items"])
        return f'<div class="s">{tag}<h2>{e(sl["title"])}</h2><ul>{lis}</ul>{foot}</div>'
    if k == "big":
        tx = f'<p>{e(sl["text"])}</p>' if sl.get("text") else ""
        return f'<div class="s"><div class="big">{e(sl["value"])}</div><h2>{e(sl["label"])}</h2>{tx}{foot}</div>'
    if k == "ticket":
        lines = "".join(f'<div class="l"><span>{e(a)}</span><span class="d"></span><span>{e(b)}</span></div>' for a, b in sl["lines"])
        day = f'<div class="day">{e(sl["day"])}</div>' if sl.get("day") else ""
        em = f'<div class="em">{sl["emoji"]}</div>' if sl.get("emoji") else ""
        return f'<div class="s"><div class="r">{day}{em}<div class="dish">{e(sl["title"])}</div><hr>{lines}<hr><div class="tot"><span>TOTAL</span><span>{e(sl["total"])}</span></div></div>{foot}</div>'
    if k == "cta":
        tx = f'<p>{e(sl["text"])}</p>' if sl.get("text") else ""
        return f'<div class="s"><h1>{e(sl["title"])}</h1>{tx}<div class="btn">{e(sl.get("button","paniermalin.site · lien en bio"))}</div>{foot}</div>'
    raise ValueError(k)

async def render(spec, out):
    os.makedirs(out, exist_ok=True)
    bg, fg, acc, hot = THEMES[spec.get("theme", "creme")]
    alt = spec.get("alternate", True)
    slides = spec["slides"]; n = len(slides); paths = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, sl in enumerate(slides, 1):
            th = THEMES[sl["theme"]] if sl.get("theme") else ((fg, bg, acc, hot) if (alt and i % 2 == 0 and spec.get("theme", "creme") in ("creme", "vert")) else (bg, fg, acc, hot))
            if sl["kind"] == "ticket": th = ("#2F6B4F", "#FFF6E9", acc, hot)
            h = f"<html><head><style>{css(*th)}</style></head><body>{body(sl, i, n)}</body></html>"
            await pg.set_content(h); await pg.wait_for_timeout(200)
            fp = os.path.join(out, f"slide{i:02d}.jpg")
            await pg.screenshot(path=fp, type="jpeg", quality=90); paths.append(fp)
        await b.close()
    return paths

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    for p in asyncio.run(render(spec, sys.argv[2])): print(p)
