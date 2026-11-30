import asyncio, os
from playwright.async_api import async_playwright

OUT = os.path.dirname(os.path.abspath(__file__))

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;font-family:'Poppins',sans-serif;overflow:hidden}
.s{width:1080px;height:1350px;padding:110px 96px;position:relative;display:flex;flex-direction:column;justify-content:center}
.cream{background:#FFF6E9;color:#1E3D2F}
.green{background:#1E3D2F;color:#FFF6E9}
.yellow{background:#FFC93C;color:#1E3D2F}
.tag{font-weight:700;font-size:34px;letter-spacing:2px;text-transform:uppercase;opacity:.75;margin-bottom:36px}
h1{font-weight:800;font-size:112px;line-height:1.02;letter-spacing:-2px}
h2{font-weight:800;font-size:86px;line-height:1.05;letter-spacing:-1.5px}
p{font-weight:500;font-size:46px;line-height:1.3;margin-top:44px}
.hl{background:#FFC93C;color:#1E3D2F;padding:0 14px;border-radius:12px}
.hlc{color:#FF6B4A}
.num{font-weight:800;font-size:230px;line-height:.9;color:#FF6B4A;margin-bottom:10px}
.foot{position:absolute;left:96px;right:96px;bottom:70px;display:flex;justify-content:space-between;font-weight:700;font-size:30px;opacity:.8}
.swipe{position:absolute;right:96px;bottom:150px;font-weight:800;font-size:44px}
ul{list-style:none;margin-top:40px}
li{font-weight:600;font-size:44px;line-height:1.25;margin:26px 0;padding-left:70px;position:relative}
li:before{content:'✓';position:absolute;left:0;top:-2px;width:50px;height:50px;border-radius:50%;background:#FFC93C;color:#1E3D2F;font-size:32px;font-weight:800;display:flex;align-items:center;justify-content:center}
.emoji{font-size:120px;margin-bottom:30px}
.cta{margin-top:60px;display:inline-block;background:#1E3D2F;color:#FFC93C;font-weight:800;font-size:50px;padding:28px 44px;border-radius:24px;align-self:flex-start}
"""

def foot(i, n, dark=False):
    return f'<div class="foot"><span>Panier Malin</span><span>{i}/{n}</span></div>'

N = 8
slides = [
 ("cream", f"""<div class="tag">Panier Malin</div>
 <h1>5 erreurs qui font <span class="hl">exploser</span> ton budget courses</h1>
 <p>(la n°3, tu la fais chaque semaine 👀)</p>
 <div class="swipe">Swipe →</div>"""),
 ("green", """<div class="num">1</div>
 <h2>Faire tes courses sans savoir quoi cuisiner</h2>
 <p>Tu prends des trucs «&nbsp;au cas où&nbsp;»… et la moitié finit à la poubelle.</p>"""),
 ("cream", """<div class="num">2</div>
 <h2>Oublier ce qu'il reste dans ton frigo</h2>
 <p>Résultat&nbsp;: tu rachètes ce que tu as déjà. <span class="hlc">Deux fois.</span></p>"""),
 ("green", """<div class="num">3</div>
 <h2>Le «&nbsp;petit truc en plus&nbsp;» à la caisse</h2>
 <p>Un paquet de gâteaux par-ci, une boisson par-là… Ça semble rien. Sur un an, ça fait mal.</p>"""),
 ("cream", """<div class="num">4</div>
 <h2>Laisser passer les dates de péremption</h2>
 <p>Le yaourt oublié au fond du frigo, c'est de l'argent que tu jettes.</p>"""),
 ("green", """<div class="num">5</div>
 <h2>Ne jamais relire ton ticket de caisse</h2>
 <p>Tu ne sais pas où part ton argent… donc tu ne peux pas l'arrêter.</p>"""),
 ("yellow", """<div class="tag">La solution</div>
 <h2>Panier Malin s'occupe de tout ça pour toi</h2>
 <ul>
  <li>Des recettes selon <b>ton budget</b></li>
  <li>Ta liste de courses <b>déjà prête</b></li>
  <li>Ton frigo scanné + <b>alertes péremption</b></li>
  <li>Ton ticket scanné&nbsp;: tes <b>dépenses inutiles</b> révélées</li>
 </ul>"""),
 ("cream", """<div class="emoji">📌</div>
 <h1>Enregistre ce post pour tes prochaines courses</h1>
 <p>Et envoie-le à la personne qui fait toujours «&nbsp;juste un petit tour&nbsp;» au supermarché 😅</p>
 <div class="cta">paniermalin.site · lien en bio</div>"""),
]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1080,"height":1350})
        for i,(cls,body) in enumerate(slides,1):
            html = f"<html><head><style>{CSS}</style></head><body><div class='s {cls}'>{body}{foot(i,N)}</div></body></html>"
            await pg.set_content(html)
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=f"{OUT}/slide{i:02d}.jpg", type="jpeg", quality=92)
        await b.close()
asyncio.run(main())
