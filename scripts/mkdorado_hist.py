"""Historias del carrusel dorado: 1) encuesta sobre foto real 1762, 2) caja de preguntas sobre crema con fila de cuentas Miyuki dibujada."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mkdorado import fix, B
from mkdorado2 import spark, K, WINE, GOLD
from mkdorado5 import tracked, GL, CI
def text_block(im, lines, cx, y, halo=True):
    im = im.convert('RGBA'); W, H = im.size
    lay = Image.new('RGBA', (W*K, H*K)); sh = Image.new('RGBA', (W*K, H*K))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    hk = dict(fill=(255, 250, 240, 255), stroke_width=10*K, stroke_fill=(255, 250, 240, 255))
    for t, f, tr, dy in lines:
        if halo: tracked(ds, cx, y, t, f, tr, **hk)
        tracked(d, cx, y, t, f, tr, fill=WINE+(255,)); last = y; y += dy
    d.line(((cx-70)*K, (last+62)*K, (cx+70)*K, (last+62)*K), fill=GOLD+(255,), width=2*K)
    m = 34; d.rectangle((m*K, m*K, (W-m)*K, (H-m)*K), outline=(212, 175, 95, 235), width=2*K)
    sh = sh.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
    sh.putalpha(sh.split()[3].point(lambda v: int(v*0.75)))
    im.alpha_composite(sh); im.alpha_composite(lay.resize((W, H), Image.LANCZOS)); return im
C = lambda t, s=36, g=70: (t, GL(s), 7, g)
S = lambda t, s=100, g=0: (t, CI(s), 0, g)
# 1) Encuesta sobre foto real
src = Image.open(B + 'dic15/1762.jpg').convert('RGB'); w = src.height*9//16; x0 = (src.width - w)//2
im = fix(src.crop((x0, 0, x0+w, src.height)).resize((1080, 1920), Image.LANCZOS))
text_block(im, [C('¿CON CUÁL BRILLO', 38, 84), S('cierras el año?', 104)], 540, 300).convert('RGB').save('/home/user/Prismabela_Historia_Dorado_1_encuesta.jpg', quality=95)
# 2) Caja de preguntas sobre crema con cuentas Miyuki dibujadas
bg = Image.new('RGB', (1080, 1920), (251, 244, 232))
g = np.linspace(0, 1, 1920)[:, None]; a = np.asarray(bg).astype(float)
a = a*(1 - 0.05*g[..., None]); bg = Image.fromarray(a.astype('uint8'))
im = text_block(bg, [C('¿QUÉ TE GUSTARÍA', 38, 60), C('LLEVAR AL 2027', 38, 84), S('hecho a mano?', 100)], 540, 380, halo=False)
d = ImageDraw.Draw(im)
cols = [(214, 178, 98), (240, 228, 205), (143, 22, 38), (214, 178, 98), (196, 160, 82)]
for row, y in enumerate((1440, 1478)):
    for i in range(22):
        x = 145 + i*36 + (9 if row else -9); c = cols[(i + row*2) % 5]
        d.rounded_rectangle((x, y, x+32, y+34), radius=9, fill=c, outline=(170, 135, 70), width=1)
lay = Image.new('RGBA', (1080*K, 1920*K)); dl = ImageDraw.Draw(lay)
for (x, y, r) in [(200, 330, 16), (880, 360, 12), (930, 1380, 14), (160, 1580, 11)]: spark(dl, x, y, r, GOLD+(255,))
im.alpha_composite(lay.resize((1080, 1920), Image.LANCZOS))
im.convert('RGB').save('/home/user/Prismabela_Historia_Dorado_2_pregunta.jpg', quality=95)
