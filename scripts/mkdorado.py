"""Carrusel 'Brillo dorado para cerrar el año': fotos reales del 15 de diciembre (sin repetir las ya usadas)."""
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
B = '/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/'
F = B + 'fonts/'; WINE = (143, 22, 38)
SC = lambda s: ImageFont.truetype(F + 'Parisienne-Regular.ttf', s)
M7 = lambda s: ImageFont.truetype(F + 'Montserrat-700.ttf', s)
def fix(im):
    a = np.asarray(im).astype(float)/255; lo = np.percentile(a, 0.3); hi = np.percentile(a, 99.5)
    a = np.clip((a-lo)/(hi-lo), 0, 1)**0.82
    im = Image.fromarray((a*255).astype('uint8'))
    im = ImageEnhance.Brightness(im).enhance(1.06); im = ImageEnhance.Color(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=60, threshold=2))
def crop45(n):
    im = Image.open(B + f'dic15/{n}.jpg').convert('RGB'); W = im.width; H = W*5//4; y0 = (im.height-H)//2
    return fix(im.crop((0, y0, W, y0+H)).resize((1080, 1350), Image.LANCZOS))
def txt(im, lines, cx, y):  # wine text on the satin, never over the accessories
    im = im.convert('RGBA'); lay = Image.new('RGBA', im.size); sh = Image.new('RGBA', im.size)
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, f, dy in lines:
        ds.text((cx, y), t, font=f, fill=(255, 255, 255, 200), anchor='mm'); d.text((cx, y), t, font=f, fill=WINE+(255,), anchor='mm'); y += dy
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); im.alpha_composite(lay); return im.convert('RGB')
if __name__ == '__main__':
  order = ['1758', '1766', '1797', '1835', '1709']
  for i, n in enumerate(order):
    im = crop45(n)
    if i == 0: im = txt(im, [('Brillo dorado', SC(104), 100), ('para cerrar el año', SC(72), 88), ('HECHO A MANO EN MIYUKI', M7(24), 0)], 750, 150)
    if i == 4: im = txt(im, [('Hecho a mano,', SC(84), 80), ('cuenta por cuenta', SC(84), 0)], 780, 140)
    im.save(f'/home/user/Prismabela_Carrusel_Dorado_{i+1}.jpg', quality=95)
