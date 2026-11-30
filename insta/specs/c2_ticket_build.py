import asyncio, os
from playwright.async_api import async_playwright
OUT = os.path.dirname(os.path.abspath(__file__))

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;background:#2F6B4F;font-family:'Poppins',sans-serif}
.wrap{width:1080px;height:1350px;display:flex;align-items:center;justify-content:center;position:relative}
.r{width:960px;background:#FFFDF7;color:#1d1d1d;padding:80px 80px 90px;position:relative;
 box-shadow:0 30px 60px rgba(0,0,0,.35);transform:rotate(-1.2deg)}
.r:after{content:'';position:absolute;left:0;right:0;bottom:-24px;height:24px;
 background:linear-gradient(-45deg,transparent 16px,#FFFDF7 0),linear-gradient(45deg,transparent 16px,#FFFDF7 0);
 background-size:32px 32px;background-position:left bottom}
.mono{font-family:'DejaVu Sans Mono',monospace}
.top{text-align:center;font-family:'DejaVu Sans Mono',monospace;font-size:30px;letter-spacing:4px;color:#666;margin-bottom:26px}
.day{font-weight:800;font-size:52px;letter-spacing:6px;color:#E8553A;text-align:center}
.dish{font-weight:800;font-size:80px;line-height:1.05;text-align:center;margin:14px 0 8px}
.em{font-size:150px;text-align:center;line-height:1.1}
hr{border:none;border-top:4px dashed #bbb;margin:30px 0}
.l{display:flex;font-family:'DejaVu Sans Mono',monospace;font-size:40px;margin:20px 0}
.l .n{white-space:nowrap}
.l .d{flex:1;border-bottom:3px dotted #aaa;margin:0 12px 10px}
.tot{display:flex;justify-content:space-between;font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:56px}
.pp{text-align:center;font-family:'DejaVu Sans Mono',monospace;font-size:32px;color:#666;margin-top:14px}
.badge{position:absolute;top:70px;right:70px;background:#FFC93C;color:#1E3D2F;font-weight:800;font-size:34px;padding:14px 26px;border-radius:40px;transform:rotate(6deg)}
.foot{position:absolute;left:80px;right:80px;bottom:44px;display:flex;justify-content:space-between;color:#FFF6E9;font-weight:700;font-size:28px;opacity:.85}
.h1{font-weight:800;font-size:104px;line-height:1.18;text-align:center;letter-spacing:-1.5px}
.hl{background:#FFC93C;padding:0 12px;border-radius:10px}
.sub{font-size:44px;font-weight:600;text-align:center;margin-top:30px;line-height:1.3}
.swipe{position:absolute;right:80px;top:60px;color:#FFF6E9;font-weight:800;font-size:40px}
"""
N = 9
def page(i, inner, extra=""):
    return f"<html><head><style>{CSS}</style></head><body><div class='wrap'>{extra}<div class='r'>{inner}</div><div class='foot'><span>Panier Malin</span><span>{i}/{N}</span></div></div></body></html>"

def lines(items):
    return "".join(f"<div class='l'><span class='n'>{a}</span><span class='d'></span><span>{b}</span></div>" for a,b in items)

days = [
 ("LUNDI","🍛","Dahl de lentilles corail + riz",[("Lentilles corail 500 g","2,00 €"),("Riz 1 kg","1,20 €"),("Lait de coco","1,40 €"),("Oignon, ail, curry","0,40 €")],"5,00 €"),
 ("MARDI","🥔","Tortilla de pommes de terre + salade",[("Œufs x12","3,20 €"),("Pommes de terre 1 kg","1,30 €"),("Salade","1,00 €"),("Oignon","0,20 €")],"5,70 €"),
 ("MERCREDI","🧀","Gratin de pâtes au thon",[("Pâtes 500 g","0,90 €"),("Thon x2 boîtes","2,80 €"),("Crème fraîche","1,10 €"),("Fromage râpé","1,60 €")],"6,40 €"),
 ("JEUDI","🌶️","Chili sin carne + riz",[("Haricots rouges x2","1,60 €"),("Tomates concassées","0,90 €"),("Maïs","0,80 €"),("Riz (reste lundi)","0,00 €"),("Oignon, poivron","1,30 €")],"4,60 €"),
 ("VENDREDI","🍕","Pizzas maison",[("Farine + levure","0,90 €"),("Sauce tomate","0,90 €"),("Jambon x8 tr.","3,40 €"),("Mozzarella x2","2,20 €")],"7,40 €"),
 ("SAMEDI","🍗","Cuisses de poulet rôties + potatoes",[("Cuisses poulet x4","6,00 €"),("Pommes de terre 1,5 kg","1,80 €"),("Carottes 1 kg","1,10 €")],"8,90 €"),
 ("DIMANCHE","🥪","Soupe de légumes + croque-monsieur",[("Légumes soupe","2,50 €"),("Pain de mie","1,20 €"),("Jambon (reste vendredi)","0,00 €"),("Emmental tranches","1,90 €")],"5,60 €"),
]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1080,"height":1350})
        htmls = []
        htmls.append(page(1, """<div class='top'>*** TICKET DE LA SEMAINE ***</div>
          <div class='h1'>7 dîners pour 4&nbsp;personnes à <span class='hl'>moins de 50&nbsp;€</span></div>
          <div class='sub'>Et non, ce n'est pas pâtes au beurre tous les soirs 😏</div>
          <hr><div class='tot'><span>TOTAL</span><span>43,60 €</span></div>
          <div class='pp'>soit 1,56 € par personne et par repas</div>""",
          "<div class='swipe'>Swipe →</div>"))
        for i,(d,em,dish,it,tot) in enumerate(days, 2):
            htmls.append(page(i, f"""<div class='day'>{d}</div><div class='em'>{em}</div>
              <div class='dish'>{dish}</div><hr>{lines(it)}<hr>
              <div class='tot'><span>TOTAL</span><span>{tot}</span></div>"""))
        htmls.append(page(9, """<div class='top'>*** RÉCAP ***</div>
          <div class='h1' style='font-size:72px'>43,60&nbsp;€ la semaine. <span class='hl'>Zéro gaspi.</span></div>
          <div class='sub' style='font-size:38px'>Le riz de lundi resert jeudi, le jambon de vendredi finit en croque dimanche : rien ne finit à la poubelle.</div><hr>
          <div class='sub' style='font-size:36px'>📲 <b>Panier Malin</b> crée ce plan pour toi selon <b>ton</b> budget et <b>ta</b> famille, avec la liste de courses prête.</div>
          <div class='sub' style='font-size:34px;color:#E8553A'>📌 Enregistre ce post · lien en bio</div>
          <div class='pp'>Prix indicatifs supermarché, hors huile/sel/épices.</div>"""))
        for i,h in enumerate(htmls,1):
            await pg.set_content(h); await pg.wait_for_timeout(150)
            await pg.screenshot(path=f"{OUT}/slide{i:02d}.jpg", type="jpeg", quality=92)
        await b.close()
asyncio.run(main())
