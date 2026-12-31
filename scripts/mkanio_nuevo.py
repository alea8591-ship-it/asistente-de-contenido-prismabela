"""3 historias de feliz año nuevo (clientas, artesanas, redes): fondo crema, cuentas Miyuki dibujadas, espacio para encuesta."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mkdorado2 import spark, K, WINE, GOLD
from mkdorado5 import tracked, GL, CI
W, H = 1080, 1920
BEAD = {'g': (212, 175, 95), 'c': (245, 236, 214), 'w': (143, 22, 38), 'r': (215, 38, 61)}
def bg():
    g = np.linspace(0, 1, H)[:, None, None]
    a = np.array([251, 244, 232], float)*(1 - 0.045*g) + np.array([0, 0, 0])
    return Image.fromarray(np.repeat(a, W, 1).astype('uint8'))
def bead(d, x, y, c, s=1.0):
    w, h = 30*s*K, 34*s*K; x, y = x*K, y*K
    d.rounded_rectangle((x-w/2, y-h/2, x+w/2, y+h/2), radius=9*s*K, fill=c+(255,), outline=tuple(int(v*0.75) for v in c)+(255,), width=K)
    d.ellipse((x-w/2+5*K, y-h/2+5*K, x-w/2+12*K, y-h/2+12*K), fill=(255, 255, 255, 150))
def garland(d, y0, amp, pattern, n=24, x0=110, x1=970):
    for i in range(n):
        t = i/(n-1); x = x0 + (x1-x0)*t; y = y0 + amp*math.sin(t*math.pi)
        bead(d, x, y, BEAD[pattern[i % len(pattern)]])
def story(lines, small, pattern, sparks, out, amp=70):
    im = bg().convert('RGBA'); lay = Image.new('RGBA', (W*K, H*K)); d = ImageDraw.Draw(lay)
    y = 330
    for t, f, tr, dy in lines:
        tracked(d, 540, y, t, f, tr, fill=WINE+(255,)); y += dy
    d.line(((540-70)*K, (y+10)*K, (540+70)*K, (y+10)*K), fill=GOLD+(255,), width=2*K)
    garland(d, y + 90, amp, pattern)
    for (x, yy, r) in sparks: spark(d, x, yy, r, GOLD+(255,))
    tracked(d, 540, 1640, small, GL(24), 6, fill=WINE+(255,))
    m = 34; d.rectangle((m*K, m*K, (W-m)*K, (H-m)*K), outline=(212, 175, 95, 235), width=2*K)
    im.alpha_composite(lay.resize((W, H), Image.LANCZOS)); im.convert('RGB').save(out, quality=95)
C = lambda t, s=34, g=62: (t, GL(s), 7, g)
S = lambda t, s=104, g=110: (t, CI(s), 0, g)
SP = [(150, 290, 16), (930, 330, 12), (880, 1000, 10), (190, 1050, 13), (540, 1540, 11)]
story([C('PARA TI, QUE NOS ELEGISTE', 32, 92), S('gracias', 120, 118), S('por este año', 104, 70)],
      'FELIZ 2027 · PRISMABELA', 'gcgwgc', SP, '/home/user/Prismabela_Historia_AnoNuevo_Clientas.jpg')
story([C('A LAS MANOS QUE TEJEN', 32, 92), S('cada cuenta', 112, 112), S('de este año', 104, 70)],
      'GRACIAS, ARTESANAS · FELIZ 2027', 'gwcgwc', SP, '/home/user/Prismabela_Historia_AnoNuevo_Artesanas.jpg')
story([C('A QUIENES NOS ACOMPAÑAN', 32, 92), S('feliz', 120, 118), S('año nuevo', 112, 70)],
      '@PRISMABELA.ACCESORIOS', 'grgcgw', SP, '/home/user/Prismabela_Historia_AnoNuevo_Redes.jpg')
