"""Reel « téléphone 3D » style vidéo virale (fond crème, texte mot par mot en haut,
téléphone incliné au centre qui montre l'appli, cartes qui sortent de l'écran).

Usage : python3 insta/reel.py spec.json dossier [contact]
  -> dossier/reel.mp4 (1080x1920, 30 fps, musique synthétisée + bruitages) et dossier/cover.jpg
  avec « contact » : seulement dossier/contact.jpg (planche de contrôle, 1 image par scène)

spec = {"scenes": [{"lines": [["texte", taille_px], ...], "hl": "mot ou groupe surligné en jaune",
                    "tag": "PETIT BANDEAU (optionnel)", "screen": "<écran>", "dur": secondes}, ...],
        "cover": index de la scène pour la couverture (défaut 0)}
Écrans disponibles : frigo, lock, notifs, scan, recettes, reglages, ticket, accueil, logo, cta
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/truetype/google-fonts/"
BOLD, MED, REG = FD + "Poppins-Bold.ttf", FD + "Poppins-Medium.ttf", FD + "Poppins-Regular.ttf"
CREAM = (245, 238, 226); INK = (24, 30, 26); GREEN = (30, 61, 47); YEL = (255, 201, 60)
CORAL = (255, 107, 74); RED = (220, 60, 50); ORANGE = (240, 150, 40); OK = (52, 168, 100)
_fc = {}
def F(path, s):
    k = (path, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(s))
    return _fc[k]
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0.0, min(1.0, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- écran du téléphone (SW x SH) ----------------
SW, SH = 560, 1200
def status(d, dark=False, time="19:20"):
    c = (255, 255, 255) if dark else INK
    d.text((60, 30), time, font=F(BOLD, 26), fill=c)
    d.rounded_rectangle([SW - 110, 36, SW - 62, 58], 6, outline=c, width=3)
    d.rectangle([SW - 106, 40, SW - 72, 54], fill=c)
    for i in range(4): d.rectangle([SW - 160 + i * 9, 56 - i * 6, SW - 154 + i * 9, 58], fill=c)

def app_header(d, title, sub=None):
    d.text((36, 96), title, font=F(BOLD, 46), fill=INK)
    if sub: d.text((38, 156), sub, font=F(REG, 22), fill=(120, 120, 110))

def pill(d, x, y, txt, col, size=20):
    w = d.textlength(txt, font=F(BOLD, size)) + 28
    d.rounded_rectangle([x - w, y, x, y + size + 18], (size + 18) // 2, fill=col)
    d.text((x - w + 14, y + 6), txt, font=F(BOLD, size), fill="white")

def food_icon(d, x, y, col, r=30):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    d.ellipse([x - r * .45, y - r * .55, x + r * .05, y - r * .1], fill=(255, 255, 255, 90))

FRIGO = [("Yaourts nature", "périmés hier", RED, (230, 230, 240)), ("Salade", "à jeter", RED, (120, 190, 90)),
         ("Crème fraîche", "périmée", RED, (245, 240, 220)), ("Jambon", "demain", ORANGE, (240, 160, 170)),
         ("Carottes", "2 jours", ORANGE, (240, 140, 50)), ("Œufs x6", "8 jours", OK, (235, 210, 170))]

def scr_frigo(t, bad=True):
    im = Image.new("RGB", (SW, SH), (250, 247, 240)); d = ImageDraw.Draw(im, "RGBA")
    status(d); app_header(d, "Mon frigo", "6 produits")
    for i, (n, s, c, ic) in enumerate(FRIGO):
        y = 210 + i * 150
        a = ease((t - i * .08) / .3)
        x0 = int((1 - a) * 80)
        d.rounded_rectangle([24 + x0, y, SW - 24 + x0, y + 128], 26, fill=(255, 255, 255))
        food_icon(d, 84 + x0, y + 64, ic + (255,))
        d.text((134 + x0, y + 26), n, font=F(BOLD, 27), fill=INK)
        d.text((134 + x0, y + 68), "dans le frigo", font=F(REG, 20), fill=(140, 140, 130))
        pill(d, SW - 44 + x0, y + 44, s, c if bad else OK)
    return im

def lock_bg(t, time="19:20", date="lundi 30 novembre"):
    y = np.linspace(0, 1, SH)[:, None]
    top, bot = np.array([16, 22, 52]), np.array([44, 40, 92])
    arr = (top + (bot - top) * y[..., None]).astype(np.uint8).repeat(SW, 1)
    im = Image.fromarray(arr); d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(3)
    for sx, sy in rng.integers(0, [SW, SH], (40, 2)):
        tw = 120 + 100 * math.sin(t * 3 + sx)
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255, int(tw)))
    d.ellipse([340, 760, 470, 890], fill=(235, 225, 200)); d.ellipse([310, 735, 440, 865], fill=tuple(int(v) for v in arr[800, 0]))
    status(d, True, "")
    tw = d.textlength(date, font=F(MED, 26)); d.text(((SW - tw) / 2, 120), date, font=F(MED, 26), fill=(230, 230, 245))
    tw = d.textlength(time, font=F(BOLD, 150)); d.text(((SW - tw) / 2, 150), time, font=F(BOLD, 150), fill="white")
    return im

def scr_lock(t): return lock_bg(t)

def scr_scan(t):
    im = Image.new("RGB", (SW, SH), (40, 44, 48)); d = ImageDraw.Draw(im, "RGBA")
    # intérieur du frigo
    d.rectangle([0, 0, SW, SH], fill=(225, 232, 236))
    for sy in (330, 620, 910): d.rectangle([0, sy, SW, sy + 14], fill=(190, 200, 206))
    items = [(120, 330, 70, 150, (245, 245, 250)), (250, 330, 60, 110, (240, 140, 50)), (380, 330, 90, 90, (250, 220, 120)),
             (110, 620, 110, 80, (120, 190, 90)), (300, 620, 70, 130, (230, 230, 240)), (440, 620, 70, 70, (240, 160, 170)),
             (160, 910, 140, 90, (235, 210, 170)), (380, 910, 90, 120, (200, 60, 60))]
    for x, yb, w, h, c in items: d.rounded_rectangle([x - w / 2, yb - h, x + w / 2, yb], 18, fill=c)
    d.rectangle([0, 0, SW, SH], fill=(0, 0, 0, 60))
    # viseur + ligne de scan
    m = 40; L = 70; c = (255, 255, 255)
    for (x, y, dx, dy) in [(m, 160, 1, 1), (SW - m, 160, -1, 1), (m, 1060, 1, -1), (SW - m, 1060, -1, -1)]:
        d.line([x, y, x + dx * L, y], fill=c, width=8); d.line([x, y, x, y + dy * L], fill=c, width=8)
    sy = 170 + (math.sin(t * 2.6 - 1.5) * .5 + .5) * 880
    d.rectangle([m + 10, sy - 3, SW - m - 10, sy + 3], fill=YEL + (255,))
    d.rectangle([m + 10, sy - 40, SW - m - 10, sy], fill=YEL + (40,))
    status(d, True)
    d.rounded_rectangle([SW / 2 - 140, 1100, SW / 2 + 140, 1160], 30, fill=(0, 0, 0, 150))
    txt = "Scan du frigo…"; tw = d.textlength(txt, font=F(BOLD, 24)); d.text((SW / 2 - tw / 2, 1114), txt, font=F(BOLD, 24), fill="white")
    return im

def scr_recettes(t):
    im = Image.new("RGB", (SW, SH), (250, 247, 240)); d = ImageDraw.Draw(im, "RGBA")
    status(d); app_header(d, "À cuisiner", "avec ce qu'il te reste")
    for i, (n, m, c) in enumerate([("Gratin de carottes", "25 min", (240, 150, 60)), ("Omelette au jambon", "10 min", (250, 210, 90)),
                                   ("Soupe de carottes", "30 min", (230, 120, 60))]):
        y = 220 + i * 320
        d.rounded_rectangle([24, y, SW - 24, y + 290], 30, fill="white")
        d.rounded_rectangle([24, y, SW - 24, y + 190], 30, fill=c)
        d.rectangle([24, y + 160, SW - 24, y + 190], fill=c)
        d.ellipse([SW / 2 - 70, y + 40, SW / 2 + 70, y + 160], fill=(255, 255, 255, 70))
        d.text((48, y + 206), n, font=F(BOLD, 28), fill=INK); d.text((48, y + 246), m + " · anti-gaspi", font=F(REG, 21), fill=(130, 130, 120))
    return im

def toggle(d, x, y, on):
    d.rounded_rectangle([x, y, x + 96, y + 54], 27, fill=OK if on > .5 else (200, 200, 195))
    kx = x + 4 + on * 42; d.ellipse([kx, y + 4, kx + 46, y + 50], fill="white")

REGL = ["Alertes péremption", "Recettes avec mes restes", "Liste de courses auto"]
def scr_reglages(t):
    im = Image.new("RGB", (SW, SH), (250, 247, 240)); d = ImageDraw.Draw(im, "RGBA")
    status(d); app_header(d, "Réglages")
    for i, n in enumerate(REGL):
        y = 220 + i * 130
        d.rounded_rectangle([24, y, SW - 24, y + 110], 26, fill="white")
        d.text((48, y + 36), n, font=F(BOLD, 25), fill=INK)
        toggle(d, SW - 140, y + 28, ease((t - .35 - i * .3) / .25))
    return im

TICKET = [("Pâtes 500 g", 0.89, 0), ("Lait 1 L", 1.15, 0), ("Soda 1,5 L", 1.79, 1), ("Chips", 1.49, 1),
          ("Carottes 1 kg", 1.29, 0), ("Plat préparé", 3.49, 1)]
def eur(v): return f"{v:.2f}".replace(".", ",") + " €"
def scr_ticket(t):
    im = Image.new("RGB", (SW, SH), (236, 232, 224)); d = ImageDraw.Draw(im, "RGBA")
    status(d); app_header(d, "Mon ticket", "prix indicatifs")
    d.rectangle([40, 210, SW - 40, 1110], fill="white")
    for i in range(0, SW - 80, 24): d.polygon([(40 + i, 1110), (52 + i, 1124), (64 + i, 1110)], fill="white")
    for i, (n, p, bad) in enumerate(TICKET):
        y = 260 + i * 100; hl = ease((t - .4 - i * .12) / .25) if bad else 0
        if hl: d.rounded_rectangle([56, y - 12, 56 + (SW - 112) * hl, y + 58], 12, fill=(255, 107, 74, 60))
        d.text((76, y), n, font=F(MED, 26), fill=INK)
        s = eur(p); d.text((SW - 76 - d.textlength(s, font=F(MED, 26)), y), s, font=F(MED, 26), fill=INK)
        if bad and hl > .9: d.text((76, y + 32), "inutile ?", font=F(BOLD, 18), fill=CORAL)
    tot = round(sum(p for _, p, _ in TICKET), 2)
    d.line([70, 880, SW - 70, 880], fill=INK, width=2)
    d.text((76, 905), "TOTAL", font=F(BOLD, 30), fill=INK)
    s = eur(tot); d.text((SW - 76 - d.textlength(s, font=F(BOLD, 30)), 905), s, font=F(BOLD, 30), fill=INK)
    return im

def scr_accueil(t):
    im = Image.new("RGB", (SW, SH), (250, 247, 240)); d = ImageDraw.Draw(im, "RGBA")
    status(d)
    d.rounded_rectangle([SW / 2 - 90, 330, SW / 2 + 90, 510], 44, fill=GREEN)
    basket(d, SW / 2, 420, 1.0)
    for i, l in enumerate(["Panier", "Malin"]):
        tw = d.textlength(l, font=F(BOLD, 64)); d.text((SW / 2 - tw / 2, 550 + i * 76), l, font=F(BOLD, 64), fill=INK)
    for i, n in enumerate(["Scanner mon frigo", "Mes recettes", "Ma liste de courses"]):
        y = 790 + i * 110; d.rounded_rectangle([60, y, SW - 60, y + 86], 43, fill=GREEN if i == 0 else "white")
        tw = d.textlength(n, font=F(BOLD, 25)); d.text((SW / 2 - tw / 2, y + 26), n, font=F(BOLD, 25), fill="white" if i == 0 else INK)
    return im

def basket(d, cx, cy, s):
    d.arc([cx - 46 * s, cy - 62 * s, cx + 46 * s, cy + 20 * s], 180, 360, fill=YEL, width=int(10 * s))
    d.polygon([(cx - 64 * s, cy - 14 * s), (cx + 64 * s, cy - 14 * s), (cx + 48 * s, cy + 52 * s), (cx - 48 * s, cy + 52 * s)], fill=YEL)
    for k in (-26, 0, 26): d.line([cx + k * s, cy, cx + k * s * .8, cy + 40 * s], fill=GREEN, width=int(7 * s))

SCREENS = {"frigo": scr_frigo, "lock": scr_lock, "notifs": scr_lock, "scan": scr_scan, "recettes": scr_recettes,
           "reglages": scr_reglages, "ticket": scr_ticket, "accueil": scr_accueil, "logo": scr_accueil, "cta": scr_accueil}

# ---------------- téléphone en perspective ----------------
PW, PH, BZ = SW + 44, SH + 44, 22
_mask = Image.new("L", (PW, PH), 0); ImageDraw.Draw(_mask).rounded_rectangle([0, 0, PW - 1, PH - 1], 82, fill=255)
_smask = Image.new("L", (SW, SH), 0); ImageDraw.Draw(_smask).rounded_rectangle([0, 0, SW - 1, SH - 1], 62, fill=255)

def phone_img(screen):
    p = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    body = Image.new("RGBA", (PW, PH), (18, 18, 20, 255)); p.paste(body, (0, 0), _mask)
    ImageDraw.Draw(p).rounded_rectangle([3, 3, PW - 4, PH - 4], 80, outline=(70, 70, 76), width=3)
    p.paste(screen, (BZ, BZ), _smask)
    ImageDraw.Draw(p).rounded_rectangle([PW / 2 - 80, BZ + 14, PW / 2 + 80, BZ + 52], 19, fill=(0, 0, 0))
    return p

def coeffs(src, dst):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def quad(T, sc=0.80, cx=540, cy=1240):
    yaw = -0.16 + 0.05 * math.sin(T * 0.7); pitch = 0.10 + 0.03 * math.sin(T * 0.53 + 1)
    roll = -0.05 + 0.015 * math.sin(T * 0.9); f = 2600
    pts = []
    for x, y in [(-PW / 2, -PH / 2), (PW / 2, -PH / 2), (PW / 2, PH / 2), (-PW / 2, PH / 2)]:
        x, y = x * sc, y * sc
        x, y = x * math.cos(roll) - y * math.sin(roll), x * math.sin(roll) + y * math.cos(roll)
        z = x * math.sin(yaw); x = x * math.cos(yaw)
        y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
        k = f / (f + z); pts.append((cx + x * k, cy + y * k + 6 * math.sin(T * 1.3)))
    return pts

def place_phone(canvas, screen, T, sc=0.80, cy=1240):
    p = phone_img(screen); q = quad(T, sc, cy=cy)
    xs = [a for a, _ in q]; ys = [b for _, b in q]
    x0, y0 = int(min(xs)) - 2, int(min(ys)) - 2; x1, y1 = int(max(xs)) + 2, int(max(ys)) + 2
    dst = [(a - x0, b - y0) for a, b in q]
    warped = p.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, coeffs([(0, 0), (PW, 0), (PW, PH), (0, PH)], dst), Image.BICUBIC)
    pad = 90; sh = Image.new("L", (warped.width + 2 * pad, warped.height + 2 * pad), 0)
    sh.paste(warped.getchannel("A").point(lambda v: int(v * 0.40)), (pad, pad))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    shl = Image.new("RGBA", sh.size, (60, 45, 30, 0)); shl.putalpha(sh)
    canvas.alpha_composite(shl, (max(0, x0 + 30 - pad), max(0, y0 + 40 - pad)))
    canvas.alpha_composite(warped, (x0, y0))
    return q

# ---------------- cartes qui sortent de l'écran ----------------
def card(canvas, x, y, w, h, a, draw_fn, r=34):
    if a <= 0.01: return
    s = 0.6 + 0.4 * back(a)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([0, 0, w - 1, h - 1], r, fill=(255, 255, 255, 250)); draw_fn(d, w, h)
    im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    if a < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * min(1, a * 1.6))))
    sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 50, 40 + im.width, 50 + im.height], r, fill=(40, 30, 20, int(70 * min(1, a))))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    cx, cy = x + w / 2, y + h / 2
    canvas.alpha_composite(sh, (int(cx - im.width / 2 - 40), int(cy - im.height / 2 - 40)))
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

NOTIFS = [("Lait", "À finir avant jeudi", (230, 230, 240)), ("Carottes", "Encore 2 jours : gratin ce soir ?", (240, 140, 50)),
          ("Emmental", "Expire demain", (250, 220, 120))]
def overlays(canvas, scr, t, q):
    if scr == "notifs":
        for i, (n, m, c) in enumerate(NOTIFS):
            def fn(d, w, h, n=n, m=m, c=c):
                d.rounded_rectangle([22, 24, 92, 94], 20, fill=GREEN); basket(d, 57, 62, .42)
                d.text((112, 22), "Panier Malin · " + n, font=F(BOLD, 26), fill=INK)
                d.text((112, 60), m, font=F(REG, 24), fill=(80, 80, 80))
                d.text((w - 150, 24), "à l'instant", font=F(REG, 20), fill=(150, 150, 150))
            card(canvas, 170 + i * 8, 980 + i * 135, 760, 118, ease((t - .25 - i * .35) / .35), fn, 28)
    if scr == "scan":
        for i, (n, x, y) in enumerate([("Lait", 300, 930), ("Carottes", 560, 1010), ("Salade", 290, 1170), ("Jambon", 600, 1230), ("Œufs", 360, 1430)]):
            def fn(d, w, h, n=n):
                d.ellipse([18, h / 2 - 12, 42, h / 2 + 12], fill=OK); d.text((54, h / 2 - 19), n, font=F(BOLD, 28), fill=INK)
            card(canvas, x, y, 90 + int(F(BOLD, 28).getlength(n)), 66, ease((t - .3 - i * .22) / .3), fn, 33)
    if scr == "recettes" and t > 0.3:
        for i, (n, c, ang) in enumerate([("Gratin", (240, 150, 60), 8), ("Omelette", (250, 210, 90), 0), ("Soupe", (230, 120, 60), -8)]):
            a = ease((t - .3 - i * .2) / .35)
            if a <= 0: continue
            im = Image.new("RGBA", (300, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, 299, 379], 30, fill="white"); d.rounded_rectangle([12, 12, 287, 280], 22, fill=c)
            d.ellipse([90, 80, 210, 210], fill=(255, 255, 255, 90))
            d.text((24, 300), n, font=F(BOLD, 34), fill=INK)
            im = im.rotate(ang * a, expand=True, resample=Image.BICUBIC)
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
            canvas.alpha_composite(im, (int(150 + i * 230 - (1 - a) * (i - 1) * 120), int(1150 - a * 120 + abs(i - 1) * 40)))
    if scr == "ticket":
        ev = round(sum(p for _, p, b in TICKET if b), 2)
        def fn(d, w, h):
            d.text((30, 20), "Dépenses évitables", font=F(MED, 26), fill=(90, 90, 90))
            d.text((30, 56), eur(ev), font=F(BOLD, 52), fill=CORAL)
        card(canvas, 560, 1460, 420, 140, ease((t - 1.2) / .35), fn, 30)
    if scr == "reglages":
        def fn(d, w, h):
            d.text((30, 24), "Alertes péremption", font=F(BOLD, 30), fill=INK); toggle(d, w - 130, 22, ease((t - .35) / .25))
        card(canvas, 150, 1050, 640, 100, ease((t - .1) / .3), fn, 50)
    if scr == "frigo" and t > 0.8:
        def fn(d, w, h):
            d.text((34, 22), "3 produits à jeter", font=F(BOLD, 34), fill=RED)
        card(canvas, 140, 1520, 480, 92, ease((t - .8) / .3), fn, 46)

# ---------------- texte du haut ----------------
def text_block(canvas, sc, t):
    d = ImageDraw.Draw(canvas, "RGBA"); x0, y = 64, 200
    if sc.get("tag"):
        tg = sc["tag"]; f = F(BOLD, 26); w = d.textlength(tg, font=f)
        d.rounded_rectangle([x0, y, x0 + w + 28, y + 46], 8, fill=YEL); d.text((x0 + 14, y + 6), tg, font=f, fill=INK); y += 64
    hl = sc.get("hl", ""); k = 0
    for line, size in sc["lines"]:
        f = F(BOLD, size); x = x0
        lw = d.textlength(line, font=f); lh = int(size * 1.12)
        if hl and hl == line:
            a = ease((t - .15 - k * .07) / .35)
            if a > 0: d.rectangle([x0 - 10, y + size * .30, x0 - 10 + (lw + 20) * a, y + size * 1.12], fill=YEL)
        for wd in line.split(" "):
            ww = d.textlength(wd, font=f); a = ease((t - k * .07) / .22)
            if a > 0:
                im = Image.new("RGBA", (int(ww + 40), int(size * 1.5)), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((20, 0), wd, font=f, fill=INK + (int(255 * a),))
                if a < 1: im = im.filter(ImageFilter.GaussianBlur((1 - a) * 10))
                canvas.alpha_composite(im, (int(x - 20), int(y + (1 - a) * 20)))
            x += ww + d.textlength(" ", font=f); k += 1
        y += lh

# ---------------- rendu ----------------
def frame(spec, T):
    acc = 0
    for i, sc in enumerate(spec["scenes"]):
        if T < acc + sc["dur"] or i == len(spec["scenes"]) - 1: break
        acc += sc["dur"]
    t = T - acc
    canvas = Image.new("RGBA", (W, H), CREAM + (255,))
    scr = sc["screen"]
    # légère poussée de zoom à chaque changement de scène
    push = 1 + 0.03 * (1 - ease(t / .4))
    cy = 1250 if scr not in ("logo", "cta") else 1300
    q = place_phone(canvas, SCREENS[scr](t), T, 0.88 * push, cy)
    overlays(canvas, scr, t, q)
    text_block(canvas, sc, t)
    return canvas.convert("RGB")

def audio(spec, total, path):
    sr = 44100; n = int(total * sr); out = np.zeros(n); tt = np.arange(n) / sr
    bpm = 104; beat = 60 / bpm
    chords = [[261.6, 329.6, 392.0, 493.9], [220.0, 261.6, 329.6, 392.0], [174.6, 220.0, 261.6, 329.6], [196.0, 246.9, 293.7, 392.0]]
    bar = beat * 4
    for b in range(int(total / bar) + 1):
        s0 = int(b * bar * sr); s1 = min(n, int((b + 1) * bar * sr))
        if s0 >= n: break
        seg = tt[s0:s1] - b * bar; env = np.minimum(1, seg / .3) * np.exp(-seg * .35)
        for fr in chords[b % 4]: out[s0:s1] += 0.035 * env * (np.sin(2 * np.pi * fr * seg) + .3 * np.sin(4 * np.pi * fr * seg))
    for k in range(int(total / beat) + 1):
        s0 = int(k * beat * sr)
        if s0 >= n: break
        L = min(n - s0, int(.25 * sr)); seg = np.arange(L) / sr
        if k % 2 == 0: out[s0:s0 + L] += .35 * np.sin(2 * np.pi * (50 + 90 * np.exp(-seg * 30)) * seg) * np.exp(-seg * 14)
        else: out[s0:s0 + L] += .10 * np.random.default_rng(k).standard_normal(L) * np.exp(-seg * 40)
        h0 = int((k + .5) * beat * sr)
        if h0 < n:
            L2 = min(n - h0, int(.05 * sr)); out[h0:h0 + L2] += .05 * np.random.default_rng(k + 99).standard_normal(L2) * np.exp(-np.arange(L2) / sr * 90)
    acc = 0
    for sc in spec["scenes"]:
        s0 = int(acc * sr); L = min(n - s0, int(.35 * sr))
        if L > 0:
            seg = np.arange(L) / sr; nz = np.random.default_rng(int(acc * 10)).standard_normal(L)
            out[s0:s0 + L] += .12 * nz * np.sin(np.pi * seg / .35) * np.exp(-seg * 6)
        k = 0
        for line, _ in sc["lines"]:
            for _w in line.split(" "):
                p0 = int((acc + k * .07) * sr); L = min(n - p0, int(.06 * sr))
                if L > 0:
                    seg = np.arange(L) / sr; out[p0:p0 + L] += .06 * np.sin(2 * np.pi * 1300 * seg) * np.exp(-seg * 80)
                k += 1
        acc += sc["dur"]
    fade = np.minimum(1, (total - tt) / 1.0); out *= fade
    out = np.clip(out / max(1e-6, np.abs(out).max()) * .8, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 3 and sys.argv[3] == "contact":
        ims = []; acc = 0
        for sc in spec["scenes"]:
            ims.append(frame(spec, acc + sc["dur"] * .85).resize((270, 480))); acc += sc["dur"]
        cols = 6; rows = math.ceil(len(ims) / cols); sheet = Image.new("RGB", (cols * 270, rows * 480), "white")
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(f"{out}/contact.jpg", quality=88); print(f"{out}/contact.jpg"); return
    total = sum(s["dur"] for s in spec["scenes"])
    audio(spec, total, f"{out}/audio.wav")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", f"{out}/audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", f"{out}/reel.mp4"], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)): p.stdin.write(frame(spec, i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(f"{out}/audio.wav")
    ci = spec.get("cover", 0); acc = sum(s["dur"] for s in spec["scenes"][:ci])
    frame(spec, acc + spec["scenes"][ci]["dur"] * .9).save(f"{out}/cover.jpg", quality=92)
    print(f"{out}/reel.mp4")

if __name__ == "__main__":
    main()
