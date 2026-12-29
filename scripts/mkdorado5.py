"""Carrusel dorado v5: textos opción B combinando Glacial Indifference (mayúsculas espaciadas) con Cormorant cursiva."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mkdorado import crop45, B
from mkdorado2 import spark, sprig, K, WINE, GOLD
F = B + 'fonts/'
GL = lambda s: ImageFont.truetype(F + 'Glacial-700.ttf', s*K)
CI = lambda s: ImageFont.truetype(F + 'CG-500-italic.ttf', s*K)
def tracked(d, cx, y, t, f, track, **kw):  # centered text with letter spacing
    ws = [d.textlength(c, font=f) for c in t]; tw = sum(ws) + track*K*(len(t)-1); x = cx*K - tw/2
    for c, w in zip(t, ws):
        d.text((x, y*K), c, font=f, anchor='lm', **kw); x += w + track*K
def build(im, lines, cx, y, sw, sp):
    im = im.convert('RGBA'); W, H = im.size
    lay = Image.new('RGBA', (W*K, H*K)); sh = Image.new('RGBA', (W*K, H*K))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    halo = dict(fill=(255, 250, 240, 255), stroke_width=10*K, stroke_fill=(255, 250, 240, 255))
    for t, f, track, dy in lines:
        tracked(ds, cx, y, t, f, track, **halo); tracked(d, cx, y, t, f, track, fill=WINE+(255,)); last = y; y += dy
    if sw: sprig(d, cx, last + 58, sw)
    for (x, yy, r) in sp: spark(d, x, yy, r, GOLD+(255,))
    m = 34; d.rectangle((m*K, m*K, (W-m)*K, (H-m)*K), outline=(212, 175, 95, 235), width=2*K)
    sh = sh.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
    sh.putalpha(sh.split()[3].point(lambda v: int(v*0.75)))
    im.alpha_composite(sh); im.alpha_composite(lay.resize((W, H), Image.LANCZOS)); return im.convert('RGB')
C = lambda t, s=34, g=70: (t, GL(s), 7, g)   # Glacial caps
S = lambda t, s=96, g=0: (t, CI(s), 0, g)    # serif cursiva
slides = [
    ('1758', [C('ANTES DE QUE', 36, 82), S('el año termine', 100)], 745, 140, 220, [(520, 100, 14), (990, 95, 11), (975, 320, 12)]),
    ('1766', [C('GUARDA UN POCO', 36, 82), S('de brillo', 104)], 540, 120, 200, [(190, 110, 13), (895, 175, 11)]),
    ('1797', [C('PARA LOS DÍAS', 28, 70), S('sencillos', 84)], 200, 240, 140, [(95, 150, 11), (330, 400, 12)]),
    ('1835', [C('PARA LOS QUE', 28, 70), S('empiezan', 76, 70), S('de nuevo', 76)], 200, 160, 130, [(80, 90, 11), (335, 390, 10)]),
    ('1709', [C('Y PARA TI, QUE LLEGAS', 27, 50), C('AL 2027 CON ALGO', 27, 78), S('hecho a mano', 92)], 735, 115, 220, [(460, 85, 12), (995, 300, 11)]),
]
if __name__ == '__main__':
    for i, (n, *a) in enumerate(slides):
        build(crop45(n), *a).save(f'/home/user/Prismabela_Carrusel_Dorado_v5_{i+1}.jpg', quality=95)
