"""Carrusel dorado v2: letra serif (Cormorant) + Montserrat, destellos y ramita dorada, frase en cada foto."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mkdorado import crop45, B
F = B + 'fonts/'; WINE = (143, 22, 38); GOLD = (201, 158, 70)
CG = lambda s: ImageFont.truetype(F + 'CG-500-normal.ttf', s)
CGI = lambda s: ImageFont.truetype(F + 'CG-500-italic.ttf', s)
M7 = lambda s: ImageFont.truetype(F + 'Montserrat-700.ttf', s)
K = 2
def spark(d, x, y, r, c):
    x, y, r = x*K, y*K, r*K
    d.polygon([(x, y-r), (x+r*.2, y-r*.2), (x+r, y), (x+r*.2, y+r*.2), (x, y+r), (x-r*.2, y+r*.2), (x-r, y), (x-r*.2, y-r*.2)], fill=c)
def sprig(d, cx, y, w):
    pts = [(cx - w/2 + w*t, y + 10*math.sin(t*math.pi*2)) for t in [i/60 for i in range(61)]]
    d.line([(a*K, b*K) for a, b in pts], fill=GOLD+(255,), width=3*K)
    for i in range(6, 60, 9):
        x, yy = pts[i]; side = 1 if (i//9) % 2 else -1
        ex, ey = x + 16, yy + side*16
        d.ellipse(((ex-9)*K, (ey-5)*K, (ex+9)*K, (ey+5)*K), outline=GOLD+(255,), width=2*K)
        d.line((x*K, yy*K, ex*K, ey*K), fill=GOLD+(255,), width=2*K)
    for s in (-1, 1):
        x = cx + s*(w/2 + 14); d.ellipse(((x-5)*K, (y-5)*K, (x+5)*K, (y+5)*K), fill=GOLD+(255,))
def deco(im, lines, cx, y, sprig_w=0, sparks=()):
    im = im.convert('RGBA'); W, H = im.size
    lay = Image.new('RGBA', (W*K, H*K)); sh = Image.new('RGBA', (W*K, H*K))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, f, col, dy in lines:
        ds.text((cx*K, y*K), t, font=f(K), fill=(255, 255, 255, 210), anchor='mm')
        d.text((cx*K, y*K), t, font=f(K), fill=col+(255,), anchor='mm'); y += dy
    if sprig_w: sprig(d, cx, y + 52, sprig_w)
    for (x, yy, r) in sparks: spark(d, x, yy, r, GOLD+(255,))
    sh = sh.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
    im.alpha_composite(sh); im.alpha_composite(lay.resize((W, H), Image.LANCZOS)); return im.convert('RGB')
T = lambda font, size: (lambda k: font(size*k))
slides = [
    ('1758', [('Brillo dorado', T(CG, 96), WINE, 88), ('para cerrar el año', T(CGI, 64), WINE, 78), ('HECHO A MANO EN MIYUKI', T(M7, 22), WINE, 0)],
     760, 140, 230, [(560, 115, 16), (975, 90, 11), (990, 330, 14), (530, 360, 9)]),
    ('1766', [('Para cada brindis', T(CGI, 70), WINE, 0)], 540, 130, 200, [(250, 110, 13), (840, 150, 10), (300, 190, 8)]),
    ('1797', [('Detalles', T(CGI, 66), WINE, 66), ('que brillan', T(CGI, 66), WINE, 0)], 160, 260, 150, [(60, 170, 10), (270, 420, 12)]),
    ('1835', [('Tejidos', T(CGI, 66), WINE, 66), ('con calma', T(CGI, 66), WINE, 0)], 185, 210, 150, [(80, 120, 11), (300, 330, 9)]),
    ('1709', [('Hecho a mano,', T(CGI, 72), WINE, 74), ('cuenta por cuenta', T(CGI, 72), WINE, 0)], 770, 130, 230, [(560, 95, 12), (985, 230, 10), (600, 300, 8)]),
]
if __name__ == '__main__':
    for i, (n, lines, cx, y, sw, sp) in enumerate(slides):
        deco(crop45(n), lines, cx, y, sw, sp).save(f'/home/user/Prismabela_Carrusel_Dorado_v2_{i+1}.jpg', quality=95)
