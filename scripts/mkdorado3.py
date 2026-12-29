"""Carrusel dorado v3: foto a sangre completa, filete dorado fino, letra serif grande con halo suave."""
from PIL import Image, ImageDraw, ImageFilter
from mkdorado import crop45
from mkdorado2 import CG, CGI, M7, spark, sprig, K, WINE, GOLD
def build(im, lines, cx, y, sw, sp):
    im = im.convert('RGBA'); W, H = im.size
    lay = Image.new('RGBA', (W*K, H*K)); sh = Image.new('RGBA', (W*K, H*K))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, f, col, dy in lines:
        ds.text((cx*K, y*K), t, font=f, fill=(255, 250, 240, 255), anchor='mm', stroke_width=10*K, stroke_fill=(255, 250, 240, 255))
        d.text((cx*K, y*K), t, font=f, fill=col+(255,), anchor='mm'); y += dy
    if sw: sprig(d, cx, y - dy + 62, sw)
    for (x, yy, r) in sp: spark(d, x, yy, r, GOLD+(255,))
    m = 34; d.rectangle((m*K, m*K, (W-m)*K, (H-m)*K), outline=(212, 175, 95, 235), width=2*K)  # filete dorado fino
    sh = sh.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
    a = sh.split()[3].point(lambda v: int(v*0.75)); sh.putalpha(a)
    im.alpha_composite(sh); im.alpha_composite(lay.resize((W, H), Image.LANCZOS)); return im.convert('RGB')
f = lambda font, s: font(s*K)
slides = [
    ('1758', [('Brillo dorado', f(CG, 118), WINE, 100), ('para cerrar el año', f(CGI, 74), WINE, 80), ('HECHO A MANO EN MIYUKI', f(M7, 25), WINE, 0)], 745, 150, 230, [(530, 105, 15), (985, 100, 11), (975, 360, 13)]),
    ('1766', [('Para cada brindis', f(CGI, 92), WINE, 0)], 540, 135, 230, [(165, 110, 13), (925, 160, 11)]),
    ('1797', [('Detalles', f(CGI, 76), WINE, 74), ('que brillan', f(CGI, 76), WINE, 0)], 200, 250, 140, [(95, 160, 11), (320, 410, 12)]),
    ('1835', [('Tejidos', f(CGI, 86), WINE, 82), ('con calma', f(CGI, 86), WINE, 0)], 190, 190, 150, [(80, 95, 11), (320, 360, 10)]),
    ('1709', [('Hecho a mano,', f(CGI, 88), WINE, 86), ('cuenta por cuenta', f(CGI, 88), WINE, 0)], 745, 135, 230, [(520, 90, 12), (990, 250, 11)]),
]
if __name__ == '__main__':
    for i, (n, *a) in enumerate(slides):
        build(crop45(n), *a).save(f'/home/user/Prismabela_Carrusel_Dorado_v3_{i+1}.jpg', quality=95)
