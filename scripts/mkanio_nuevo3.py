"""3 historias animadas de feliz año nuevo, distintas entre sí y sin stickers:
clientas (corazón de Miyuki que se llena y late), artesanas (hilo dorado que ensarta cuentas), redes (2027 tejido + lluvia de cuentas)."""
import math, os, shutil, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'v2'))
from board import bead, DIG
from mkdorado import B
from mkdorado2 import K, WINE, GOLD
from mkdorado5 import tracked, GL, CI
W, H, FPS, T = 1080, 1920, 30, 7.0
CREAM = (251, 244, 232); RED = (215, 38, 61); CHAMP = (245, 236, 214)
ease = lambda p: 1 - (1 - max(0, min(1, p)))**3
def pop(p): p = max(0, min(1, p)); return 1 + 0.25*math.sin(p*math.pi) if p < 1 else 1
def star(d, x, y, r, c):
    d.polygon([(x, y-r), (x+r*.22, y-r*.22), (x+r, y), (x+r*.22, y+r*.22), (x, y+r), (x-r*.22, y+r*.22), (x-r, y), (x-r*.22, y-r*.22)], fill=c)
def grad(top, bot, radial=False):
    yy, xx = np.mgrid[0:H, 0:W]
    if radial: t = np.clip(np.sqrt(((xx-W/2)/W)**2 + ((yy-H*0.45)/H)**2)*1.6, 0, 1)
    else: t = yy/H
    a = np.array(top, float)*(1-t[..., None]) + np.array(bot, float)*t[..., None]
    return Image.fromarray(a.astype('uint8')).convert('RGBA')
def frame_line(im, col):
    lay = Image.new('RGBA', (W*K, H*K)); m = 34
    ImageDraw.Draw(lay).rectangle((m*K, m*K, (W-m)*K, (H-m)*K), outline=col+(235,), width=2*K)
    im.alpha_composite(lay.resize((W, H), Image.LANCZOS)); return im
def texts(spec, col):  # spec: [(text, font, tracking, y)] -> one layer per line
    out = []
    for t, f, tr, y in spec:
        lay = Image.new('RGBA', (W*K, H*K)); tracked(ImageDraw.Draw(lay), 540, y, t, f, tr, fill=col+(255,))
        out.append(lay.resize((W, H), Image.LANCZOS))
    return out
def fade(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v*a))); return im
def show_texts(im, layers, t, t0, step=0.35):
    for i, l in enumerate(layers):
        p = ease((t - t0 - i*step)/0.6)
        if p > 0: im.alpha_composite(fade(l, p), (0, int(18*(1-p))))
def twinkle(im, pts, t, col):
    d = ImageDraw.Draw(im)
    for (x, y, r, ph) in pts:
        a = 0.5 + 0.5*math.sin(t*3.2 + ph); star(d, x, y, r*(0.55+0.6*a), col + (int(90+165*a),))
def render(name, fn):
    d0 = B + 'an3/' + name; shutil.rmtree(d0, ignore_errors=True); os.makedirs(d0)
    for i in range(int(T*FPS)): fn(i/FPS).convert('RGB').save(f'{d0}/{i:04d}.jpg', quality=93)
    out = f'/home/user/{name}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{d0}/%04d.jpg', '-f', 'lavfi', '-i',
                    'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', out], check=True)
    shutil.copy(f'{d0}/{int(T*FPS)-1:04d}.jpg', B + f'an3/{name}_last.jpg'); return out
rnd = random.Random(7)
# ---------- 1. Clientas: corazón de Miyuki ----------
HEART = ['   ####     ####   ', '  ######   ######  ', ' ######## ######## ', '###################', '###################',
         '###################', ' ################# ', '  ###############  ', '   #############   ', '    ###########    ',
         '     #########     ', '      #######      ', '       #####       ', '        ###        ', '         #         ']
def clientas():
    base = frame_line(grad(CREAM, (243, 232, 214)), (212, 175, 95))
    TX = texts([('PARA TI, QUE NOS ELEGISTE', GL(32), 7, 330), ('gracias', CI(124), 0, 450), ('por este año', CI(100), 0, 565)], WINE)
    BT = texts([('Gracias por confiar', CI(66), 0, 1430), ('en lo hecho a mano', CI(66), 0, 1502), ('y por quedarte con nosotras.', CI(66), 0, 1574), ('FELIZ 2027 · PRISMABELA', GL(23), 6, 1665)], WINE)
    HB, HG = 40, 2; cells = [(x, y) for y in range(15) for x in range(19) if HEART[y][x] == '#']
    cells.sort(key=lambda c: (-c[1], abs(c[0]-9)))
    full, ghost = bead(RED, HB), bead((236, 220, 196), HB)
    pal = [bead(c, HB) for c in (RED, RED, (190, 28, 50), (212, 175, 95))]
    hw, hh = 19*(HB+HG), 15*(HB+HG)
    sp = [(rnd.uniform(90, 990), rnd.choice([rnd.uniform(230, 290), rnd.uniform(700, 1400)]), rnd.choice([9, 12, 15]), rnd.uniform(0, 6)) for _ in range(12)]
    sp = [s for s in sp if not (190 < s[0] < 890 and 690 < s[1] < 1400)] + [(150, 760, 14, 1), (930, 820, 11, 2), (180, 1330, 10, 3), (900, 1360, 13, 4)]
    def f(t):
        im = base.copy(); show_texts(im, TX, t, 0.2)
        n = int(len(cells)*min(1, max(0, (t-1.0)/2.8)))
        lay = Image.new('RGBA', (hw, hh))
        for k, (x, y) in enumerate(cells): lay.alpha_composite(pal[k % 4] if k < n else ghost, (x*(HB+HG), y*(HB+HG)))
        s = 1 + (0.05*max(0, math.sin((t-4.0)*2*math.pi*1.1))**4 if t > 4.0 else 0)
        if s != 1: lay = lay.resize((int(hw*s), int(hh*s)), Image.BICUBIC)
        im.alpha_composite(lay, (int(W/2 - lay.width/2), int(1050 - lay.height/2)))
        show_texts(im, BT, t, 3.6, 0.3); twinkle(im, sp, t, GOLD); return im
    return f
# ---------- 2. Artesanas: hilo dorado que ensarta cuentas ----------
def artesanas():
    base = frame_line(grad((160, 30, 48), (110, 14, 30), radial=True), (222, 190, 120))
    TX = texts([('A NUESTRAS ARTESANAS', GL(32), 7, 340), ('gracias por tanto', CI(110), 0, 455), ('este año', CI(110), 0, 570)], CHAMP)
    BT = texts([('Sus manos le dan vida', CI(76), 0, 1360), ('a cada pulsera que tejemos.', CI(76), 0, 1442), ('FELIZ AÑO NUEVO, CON TODO NUESTRO CARIÑO', GL(22), 6, 1560)], (240, 215, 160))
    path = [(90 + 900*u, 1000 + 120*math.sin(u*2*math.pi*1.25 + 0.4)) for u in np.linspace(0, 1, 400)]
    cols = [CHAMP, (212, 175, 95), RED, CHAMP, (212, 175, 95), (245, 200, 120)]
    BS = 38; beads = [bead(cols[i % len(cols)], BS) for i in range(22)]
    sp = [(rnd.uniform(80, 1000), rnd.choice([rnd.uniform(240, 290), rnd.uniform(720, 820), rnd.uniform(1170, 1330)]), rnd.choice([9, 12, 15]), rnd.uniform(0, 6)) for _ in range(16)]
    def f(t):
        im = base.copy(); show_texts(im, TX, t, 0.2)
        u = min(1, max(0, (t-0.9)/1.6)); n = int(u*(len(path)-1))
        if n > 1:
            lay = Image.new('RGBA', (W*K, H*K))
            ImageDraw.Draw(lay).line([(x*K, y*K) for x, y in path[:n+1]], fill=(222, 190, 120, 255), width=3*K, joint='curve')
            im.alpha_composite(lay.resize((W, H), Image.LANCZOS))
            if u < 1:  # aguja en la punta
                x, y = path[n]; x0, y0 = path[max(0, n-6)]; a = math.atan2(y-y0, x-x0)
                d = ImageDraw.Draw(im); L = 70
                d.line((x - L*math.cos(a)*0.3, y - L*math.sin(a)*0.3, x + L*math.cos(a)*0.7, y + L*math.sin(a)*0.7), fill=(235, 235, 240), width=5)
        # cuentas que se deslizan por el hilo desde la derecha y se acomodan de izquierda a derecha
        for i, b in enumerate(beads):
            p = (t - 2.4 - i*0.09)/0.45
            if p <= 0: continue
            tgt = 0.06 + i*0.04; cur = tgt + (1 - ease(p))*(1 - tgt)
            x, y = path[min(len(path)-1, int(cur*(len(path)-1)))]
            sz = int(BS*pop(p)); s = b.resize((sz, sz), Image.BICUBIC)
            im.alpha_composite(s, (int(x - sz/2), int(y - sz/2)))
        show_texts(im, BT, t, 3.9, 0.35); twinkle(im, sp, t, (240, 205, 130)); return im
    return f
# ---------- 3. Redes: 2027 tejido + lluvia suave de cuentas ----------
def redes():
    base = frame_line(grad((250, 241, 224), (236, 220, 190)), (200, 160, 85))
    TX = texts([('GRACIAS POR ACOMPAÑARNOS', GL(32), 7, 320), ('¡Feliz', CI(140), 0, 455), ('año nuevo!', CI(132), 0, 590)], WINE)
    BT = texts([('Gracias por estar en cada historia', CI(64), 0, 1340), ('y hacer parte de esta familia.', CI(64), 0, 1412), ('@PRISMABELA.ACCESORIOS', GL(26), 7, 1540)], WINE)
    rows = [''] * 7
    for ch in '2027':
        for i in range(7): rows[i] += DIG[ch][i] + ' '
    cells = [(x, y) for x in range(len(rows[0])) for y in range(7) if rows[y][x] == '#']
    BS = 40; pal = [bead(c, BS) for c in ((212, 175, 95), (190, 150, 70), WINE)]
    ncol = len(rows[0]) - 1; GX = W/2 - (ncol-1)*(BS+3)/2; GY = 900
    conf = [(rnd.uniform(60, 1020), rnd.uniform(-1900, 0), rnd.uniform(140, 260), rnd.choice([16, 20, 24]),
             rnd.choice([(212, 175, 95), RED, WINE, (245, 236, 214)]), rnd.uniform(0, 6)) for _ in range(34)]
    cb = {(c, s): bead(c, s) for (_, _, _, s, c, _) in conf}
    def f(t):
        im = base.copy()
        for (x, y0, v, s, c, ph) in conf:  # lluvia suave detrás de todo
            y = (y0 + v*t) % (H + 200) - 100; xx = x + 18*math.sin(t*1.5 + ph)
            im.alpha_composite(fade(cb[(c, s)], 0.55), (int(xx), int(y)))
        show_texts(im, TX, t, 0.2)
        for k, (x, y) in enumerate(cells):
            p = (t - 1.2 - k*2.4/len(cells))/0.22
            if p <= 0: continue
            sz = int(BS*pop(p)); s = pal[(x + y) % 3].resize((sz, sz), Image.BICUBIC)
            cy = GY + y*(BS+3) + (-7*math.sin((t-4.0)*3 + x*0.35) if t > 4.0 else 0)
            im.alpha_composite(s, (int(GX + x*(BS+3) - sz/2), int(cy - sz/2)))
        show_texts(im, BT, t, 3.6, 0.3); return im
    return f
if __name__ == '__main__':
    k = sys.argv[1]
    print(render({'c': 'Prismabela_Historia_AnoNuevo_Clientas', 'a': 'Prismabela_Historia_AnoNuevo_Artesanas', 'r': 'Prismabela_Historia_AnoNuevo_Redes'}[k],
                 {'c': clientas, 'a': artesanas, 'r': redes}[k]()))
