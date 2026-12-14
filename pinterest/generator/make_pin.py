#!/usr/bin/env python3
"""Génère une épingle Pinterest Panier Malin (PNG 1000x1500) à partir d'une fiche JSON.

Usage : python3 make_pin.py fiche.json sortie.png

Fiche JSON :
{
  "template": "recette" | "menu" | "antigaspi" | "batch",
  "image": "/chemin/absolu/photo.jpg",        # photo Pexels téléchargée
  "kicker": "RECETTE PETIT BUDGET",             # petite ligne au-dessus du titre (recette, antigaspi)
  "title": "Gratin de pâtes au *jambon*",       # *texte* = mis en couleur
  "subtitle": "4 personnes · 35 min",           # recette, batch
  "badge": "1,80 €|par pers.",                  # recette : pastille ronde (ligne1|ligne2) ; menu/batch : étiquette
  "items": ["Lun|Lasagnes", ...],               # menu : 7 lignes "Jour|Plat" ; antigaspi : ["N°1 · Curry", "carottes, riz"]
  "footer": "Liste de courses incluse",         # texte bas gauche
  "accent": "#C8442A"                           # optionnel
}
"""
import html, json, re, sys, asyncio, pathlib
from playwright.async_api import async_playwright

GREEN = "#1F3D2B"


def fmt(t, accent):
    t = html.escape(t or "")
    return re.sub(r"\*(.+?)\*", rf'<span style="color:{accent}">\1</span>', t)


def footer(left, color=GREEN, site_color=GREEN, border="#EFEAE4"):
    return f'''<div style="margin-top:auto;display:flex;align-items:center;justify-content:space-between;border-top:2px solid {border};padding-top:18px">
<span style="font-size:17px;color:{color}">{html.escape(left)}</span>
<span style="font-family:Poppins,sans-serif;font-size:18px;font-weight:800;color:{site_color}">paniermalin.site</span></div>'''


def recette(s, a, img):
    b1, _, b2 = (s.get("badge") or "").partition("|")
    badge = f'''<div style="position:absolute;right:28px;bottom:-56px;width:128px;height:128px;border-radius:50%;background:{a};color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:Poppins,sans-serif;border:6px solid #fff;box-sizing:border-box">
<span style="font-size:{30 if len(b1) <= 6 else 24}px;font-weight:800;line-height:1">{html.escape(b1)}</span><span style="font-size:15px;font-weight:600">{html.escape(b2)}</span></div>''' if b1 else ""
    return f'''<div style="width:600px;height:900px;background:#fff;display:flex;flex-direction:column">
<div style="position:relative;height:540px;flex-shrink:0"><img src="{img}" style="width:100%;height:100%;object-fit:cover;display:block">{badge}</div>
<div style="padding:36px 40px 32px;display:flex;flex-direction:column;gap:12px;flex-grow:1">
<p style="margin:0;font-size:15px;font-weight:600;letter-spacing:2px;color:{a}">{html.escape(s.get("kicker",""))}</p>
<h1 style="margin:0;font-family:Poppins,sans-serif;font-size:46px;font-weight:800;line-height:1.08;color:{GREEN};max-width:400px">{fmt(s["title"], a)}</h1>
<p style="margin:0;font-size:19px;color:#4A4A4A">{html.escape(s.get("subtitle",""))}</p>
{footer(s.get("footer","Ton menu selon ton budget"))}</div></div>'''


def menu(s, a, img):
    items = s.get("items", [])
    left, right = items[:4], items[4:]
    order = []
    for i in range(4):
        order.append(left[i] if i < len(left) else "")
        order.append(right[i] if i < len(right) else "")
    cells = "".join(
        f'<span><b style="color:{a}">{html.escape(x.partition("|")[0])}</b> {html.escape(x.partition("|")[2])}</span>' if x else "<span></span>"
        for x in order)
    tag = f'<div style="position:absolute;left:28px;top:28px;background:#fff;color:{GREEN};border-radius:999px;padding:10px 20px;font-family:Poppins,sans-serif;font-size:17px;font-weight:800">{html.escape(s["badge"])}</div>' if s.get("badge") else ""
    return f'''<div style="width:600px;height:900px;background:#fff;display:flex;flex-direction:column">
<div style="position:relative;height:400px;flex-shrink:0"><img src="{img}" style="width:100%;height:100%;object-fit:cover;object-position:center 60%;display:block">{tag}</div>
<div style="padding:30px 40px;display:flex;flex-direction:column;gap:16px;flex-grow:1">
<h1 style="margin:0;font-family:Poppins,sans-serif;font-size:42px;font-weight:800;line-height:1.08;color:{GREEN}">{fmt(s["title"], a)}</h1>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:20px;row-gap:9px;font-size:17px;color:#2E2E2E;line-height:1.3">{cells}</div>
{footer(s.get("footer","Liste de courses incluse"))}</div></div>'''


def antigaspi(s, a, img):
    it = s.get("items", ["", ""]) + ["", ""]
    card = f'''<div style="position:absolute;left:20px;bottom:20px;background:#fff;color:{GREEN};border-radius:14px;padding:12px 18px;font-size:17px;line-height:1.35;max-width:440px">
<b style="font-family:Poppins,sans-serif">{html.escape(it[0])}</b><br>{html.escape(it[1])}</div>''' if it[0] else ""
    return f'''<div style="width:600px;height:900px;background:{GREEN};display:flex;flex-direction:column">
<div style="padding:44px 40px 28px;display:flex;flex-direction:column;gap:12px">
<p style="margin:0;font-size:15px;font-weight:600;letter-spacing:2px;color:#F2C14E">{html.escape(s.get("kicker","ANTI-GASPI"))}</p>
<h1 style="margin:0;font-family:Poppins,sans-serif;font-size:44px;font-weight:800;line-height:1.08;color:#fff">{fmt(s["title"], "#F2C14E")}</h1></div>
<div style="position:relative;margin:0 28px;flex-grow:1;min-height:380px;border-radius:24px;overflow:hidden"><img src="{img}" style="width:100%;height:100%;object-fit:cover;display:block">{card}</div>
<div style="padding:20px 40px 30px;display:flex;align-items:center;justify-content:space-between">
<span style="font-size:17px;color:#E6EFE9">{html.escape(s.get("footer","La suite sur"))}</span>
<span style="font-family:Poppins,sans-serif;font-size:18px;font-weight:800;color:#F2C14E">paniermalin.site</span></div></div>'''


def batch(s, a, img):
    tag = f'<div style="position:absolute;left:28px;top:28px;background:{a};color:#fff;border-radius:999px;padding:10px 20px;font-family:Poppins,sans-serif;font-size:17px;font-weight:800">{html.escape(s["badge"])}</div>' if s.get("badge") else ""
    return f'''<div style="width:600px;height:900px;background:#FFF6E9;display:flex;flex-direction:column">
<div style="position:relative;height:500px;flex-shrink:0"><img src="{img}" style="width:100%;height:100%;object-fit:cover;display:block">{tag}</div>
<div style="padding:32px 40px 30px;display:flex;flex-direction:column;gap:14px;flex-grow:1">
<h1 style="margin:0;font-family:Poppins,sans-serif;font-size:46px;font-weight:800;line-height:1.08;color:{GREEN}">{fmt(s["title"], a)}</h1>
<p style="margin:0;font-size:19px;color:#4A4A4A">{html.escape(s.get("subtitle",""))}</p>
{footer(s.get("footer","Recettes + liste de courses"), border="#EADFCF")}</div></div>'''


TEMPLATES = {"recette": recette, "menu": menu, "antigaspi": antigaspi, "batch": batch}


async def render(spec, out):
    a = spec.get("accent", "#C8442A")
    img = pathlib.Path(spec["image"]).resolve().as_uri()
    body = TEMPLATES[spec["template"]](spec, a, img)
    page_html = f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>body{{margin:0;font-family:Inter,sans-serif}}</style></head><body>{body}</body></html>'
    tmp = pathlib.Path(out).with_suffix(".html")
    tmp.write_text(page_html, encoding="utf-8")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 600, "height": 900}, device_scale_factor=5 / 3)
        await pg.goto(tmp.resolve().as_uri())
        await pg.wait_for_timeout(400)
        # contrôle : le texte ne doit pas déborder du cadre
        overflow = await pg.evaluate("document.body.scrollHeight > 900 || document.body.scrollWidth > 600")
        await pg.screenshot(path=out, clip={"x": 0, "y": 0, "width": 600, "height": 900})
        await b.close()
    tmp.unlink()
    if overflow:
        print("ATTENTION : le contenu déborde, raccourcis le titre ou les textes", file=sys.stderr)
        sys.exit(2)
    print(out)


if __name__ == "__main__":
    asyncio.run(render(json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2]))
