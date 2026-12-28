"""Animated vision board cards for the Vision Board 2027 video.
The board builds up tip by tip: items of earlier tips stay pinned, new ones pop in."""
import math, random, os, wave, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from lib import W, H, FPS, CREAM, WINE, GOLD, RED, M8, SC, F, run, wrap, bg, spark

CG = lambda s: ImageFont.truetype(F + 'CG-500-italic.ttf', s)
M7 = lambda s: ImageFont.truetype(F + 'Montserrat-700.ttf', s)
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
def pop(x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return (1 - (1 - x) ** 3) * (1 + 0.22 * math.sin(math.pi * x))

SS = 2  # supersampling
BX0, BY0, BX1, BY1 = 70, 270, 1010, 1390  # board rect

# ---------- helpers ----------
def canvas(w, h): return Image.new('RGBA', (w * SS, h * SS)), SS
def done(im): return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)

def bead(col, s):
    n = s * 4; im = Image.new('RGBA', (n, n)); d = ImageDraw.Draw(im); c = np.array(col, float)
    d.rounded_rectangle((n*.06, n*.10, n*.94, n*.90), radius=n*.30, fill=tuple(int(v*.62) for v in c)+(255,))
    d.rounded_rectangle((n*.10, n*.12, n*.90, n*.84), radius=n*.28, fill=tuple(int(v) for v in c)+(255,))
    d.rounded_rectangle((n*.20, n*.18, n*.62, n*.40), radius=n*.12, fill=tuple(int(min(255, v*.5+150)) for v in c)+(170,))
    d.ellipse((n*.40, n*.40, n*.60, n*.60), fill=tuple(int(v*.45) for v in c)+(255,))
    return im.resize((s, s), Image.LANCZOS)

def pin(col=(200, 30, 50)):
    s = 34; im, k = canvas(s, s); d = ImageDraw.Draw(im)
    d.ellipse((4*k, 4*k, 30*k, 30*k), fill=tuple(int(v*.7) for v in col)+(255,))
    d.ellipse((5*k, 3*k, 29*k, 27*k), fill=col+(255,))
    d.ellipse((10*k, 7*k, 17*k, 13*k), fill=(255, 255, 255, 150))
    return done(im)

def tape(w=120, h=34, col=(240, 200, 120)):
    im, k = canvas(w, h); d = ImageDraw.Draw(im)
    pts = [(0, 3*k)] + [(i*k, (0 if (i//6) % 2 else 3)*k) for i in range(0, w, 6)] + [(w*k, 3*k), (w*k, (h-3)*k)] + \
          [(i*k, (h - (0 if (i//6) % 2 else 3))*k) for i in range(w, 0, -6)] + [(0, (h-3)*k)]
    d.polygon(pts, fill=col+(175,))
    for x in range(0, w, 14): d.line((x*k, 0, (x+8)*k, h*k), fill=(255, 255, 255, 50), width=3*k)
    return done(im)

def sky(d, w, h, top, bot, k):
    for y in range(h*k):
        t = y/(h*k); c = tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
        d.line((0, y, w*k, y), fill=c+(255,))

def polaroid(kind, w=260, h=300):
    im, k = canvas(w, h); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w*k, h*k), fill=(253, 251, 246, 255))
    pw, ph = w-28, h-80; ph_im = Image.new('RGBA', (pw*k, ph*k)); p = ImageDraw.Draw(ph_im)
    if kind == 'plane':
        sky(p, pw, ph, (120, 185, 235), (205, 230, 250), k)
        p.ellipse((pw*.68*k, ph*.12*k, pw*.88*k, ph*.32*k), fill=(255, 225, 120, 255))
        for cx, cy, r in [(.25, .62, 22), (.36, .58, 28), (.48, .63, 20), (.70, .78, 18), (.80, .75, 24)]:
            p.ellipse(((cx*pw-r)*k, (cy*ph-r*.7)*k, (cx*pw+r)*k, (cy*ph+r*.7)*k), fill=(255, 255, 255, 235))
        for i in range(7):  # dashed path
            x = pw*(.08+i*.07); y = ph*(.78-i*.06)
            p.line((x*k, y*k, (x+9)*k, (y-5)*k), fill=(255, 255, 255, 230), width=3*k)
        cx, cy = pw*.66, ph*.36; a = -0.45; c, s = math.cos(a), math.sin(a)
        def R(x, y): return ((cx + x*c - y*s)*k, (cy + x*s + y*c)*k)
        p.polygon([R(-44, -5), R(40, -6), R(50, 0), R(40, 6), R(-44, 5)], fill=(245, 245, 250, 255))
        p.polygon([R(-6, -4), R(10, -4), R(-12, -40), R(-22, -40)], fill=(215, 38, 61, 255))
        p.polygon([R(-6, 4), R(10, 4), R(-12, 40), R(-22, 40)], fill=(215, 38, 61, 255))
        p.polygon([R(-44, -4), R(-34, -4), R(-46, -20), R(-52, -20)], fill=(215, 38, 61, 255))
        label = 'viajar'
    elif kind == 'beach':
        sky(p, pw, ph, (255, 190, 150), (255, 225, 190), k)
        p.ellipse((pw*.55*k, ph*.30*k, pw*.85*k, ph*.60*k), fill=(255, 140, 90, 255))
        p.rectangle((0, ph*.55*k, pw*k, ph*.78*k), fill=(70, 165, 190, 255))
        for i in range(4): p.line((pw*(.1+i*.22)*k, ph*(.62+i % 2*.06)*k, pw*(.22+i*.22)*k, ph*(.62+i % 2*.06)*k), fill=(255, 255, 255, 160), width=2*k)
        p.rectangle((0, ph*.76*k, pw*k, ph*k), fill=(240, 210, 160, 255))
        tx, ty = pw*.22, ph*.86  # palm trunk
        pts = [(tx + 26*math.sin(t*1.2) - 4, ty - t*ph*.55) for t in np.linspace(0, 1, 12)]
        p.line([(x*k, y*k) for x, y in pts], fill=(120, 80, 45, 255), width=7*k)
        hx, hy = pts[-1]
        for ang in [-2.6, -2.0, -1.2, -0.5, 0.2]:
            ex, ey = hx + 48*math.cos(ang), hy + 48*math.sin(ang) + 18
            p.line((hx*k, hy*k, ((hx+ex)/2)*k, ((hy+ey)/2 - 10)*k, ex*k, ey*k), fill=(40, 130, 70, 255), width=8*k, joint='curve')
        label = 'el mar'
    elif kind == 'mountain':
        sky(p, pw, ph, (190, 160, 220), (255, 205, 190), k)
        p.ellipse((pw*.15*k, ph*.18*k, pw*.33*k, ph*.36*k), fill=(255, 240, 200, 255))
        p.polygon([(0, ph*k), (pw*.38*k, ph*.30*k), (pw*.75*k, ph*k)], fill=(110, 90, 150, 255))
        p.polygon([(pw*.38*k, ph*.30*k), (pw*.30*k, ph*.45*k), (pw*.36*k, ph*.42*k), (pw*.42*k, ph*.47*k), (pw*.47*k, ph*.44*k)], fill=(255, 255, 255, 255))
        p.polygon([(pw*.35*k, ph*k), (pw*.72*k, ph*.42*k), (pw*k, ph*.8*k), (pw*k, ph*k)], fill=(80, 70, 125, 255))
        p.polygon([(pw*.72*k, ph*.42*k), (pw*.66*k, ph*.52*k), (pw*.72*k, ph*.50*k), (pw*.78*k, ph*.53*k)], fill=(255, 255, 255, 255))
        p.rectangle((0, ph*.88*k, pw*k, ph*k), fill=(70, 120, 85, 255))
        label = 'aventuras'
    else:  # home
        sky(p, pw, ph, (250, 225, 175), (255, 245, 220), k)
        p.rectangle((0, ph*.80*k, pw*k, ph*k), fill=(120, 170, 100, 255))
        hx0, hx1, hy0 = pw*.25, pw*.75, ph*.46
        p.rectangle((hx0*k, hy0*k, hx1*k, ph*.82*k), fill=(250, 240, 225, 255))
        p.polygon([((hx0-14)*k, hy0*k), (pw*.5*k, ph*.20*k), ((hx1+14)*k, hy0*k)], fill=(143, 22, 38, 255))
        p.rectangle((pw*.45*k, ph*.62*k, pw*.56*k, ph*.82*k), fill=(150, 95, 60, 255))
        p.rectangle((pw*.31*k, ph*.53*k, pw*.41*k, ph*.63*k), fill=(255, 215, 120, 255))
        p.rectangle((pw*.60*k, ph*.53*k, pw*.70*k, ph*.63*k), fill=(255, 215, 120, 255))
        label = 'hogar'
    im.paste(ph_im, (14*k, 14*k))
    d.text((w/2*k, (h-34)*k), label, font=CG(34*k), fill=(90, 60, 60, 255), anchor='mm')
    return done(im)

def note(lines, w=360, h=310, col=(255, 246, 205)):
    im, k = canvas(w, h); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w*k, h*k), fill=col+(255,))
    for y in range(78, h, 46): d.line((18*k, y*k, (w-18)*k, y*k), fill=(150, 190, 220, 200), width=2*k)
    d.line((48*k, 0, 48*k, h*k), fill=(230, 120, 130, 200), width=2*k)
    d.text((w/2*k, 42*k), lines[0], font=M7(30*k), fill=WINE+(255,), anchor='mm')
    for i, l in enumerate(lines[1:]):
        y = 78 + 46*i + 26
        d.text((64*k, y*k), '♥', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26*k), fill=RED+(255,), anchor='lm')
        d.text((98*k, y*k), l, font=CG(40*k), fill=(60, 45, 45, 255), anchor='lm')
    return done(im)

def strip(text, bgc=(255, 255, 255), fg=(30, 30, 30), size=36):
    f = M8(size*SS); tw = int(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(text, font=f))
    w, h = tw + 30*SS, int(size*1.6)*SS; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.polygon([(0, 3*SS), (w, 0), (w-2*SS, h), (2*SS, h-2*SS)], fill=bgc+(255,))
    d.text((w/2, h/2), text, font=f, fill=fg+(255,), anchor='mm')
    return done(im)

def beads_bitmap(rows, col, s=18, gap=1):
    h = len(rows); w = max(len(r) for r in rows); bs = bead(col, s)
    im = Image.new('RGBA', (w*(s+gap), h*(s+gap)))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '#': im.alpha_composite(bs, (x*(s+gap), y*(s+gap)))
    return im

HEART = [' ##   ## ', '#### ####', '#########', '#########', ' ####### ', '  #####  ', '   ###   ', '    #    ']
DIG = {'2': ['####', '   #', '   #', '####', '#   ', '#   ', '####'],
       '0': ['####', '#  #', '#  #', '#  #', '#  #', '#  #', '####'],
       '7': ['####', '   #', '   #', '  # ', '  # ', ' #  ', ' #  ']}
def year_beads():
    rows = [''] * 7
    for ch in '2027':
        for i in range(7): rows[i] += DIG[ch][i] + ' '
    return beads_bitmap(rows, (150, 25, 45), s=17)

def candle():
    w, h = 130, 210; im, k = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30*k, 80*k, 100*k, 200*k), radius=8*k, fill=(250, 238, 215, 255))
    d.rectangle((30*k, 120*k, 100*k, 140*k), fill=WINE+(255,))
    d.line((65*k, 80*k, 65*k, 66*k), fill=(60, 40, 30, 255), width=3*k)
    return done(im)
def flame(t):
    w, h = 130, 210; im, k = canvas(w, h); d = ImageDraw.Draw(im)
    sw = 1 + 0.08*math.sin(t*13) + 0.05*math.sin(t*7.3); dx = 3*math.sin(t*5.1)
    d.ellipse(((65-11*sw+dx)*k, (34-6*sw)*k, (65+11*sw+dx)*k, 68*k), fill=(255, 190, 70, 255))
    d.ellipse(((65-5+dx)*k, 48*k, (65+5+dx)*k, 66*k), fill=(255, 245, 200, 255))
    return done(im)

def shadow(sp, blur=7, off=(6, 9), a=0.35):
    sh = Image.new('RGBA', (sp.width + 40, sp.height + 40))
    m = sp.split()[3].point(lambda v: int(v*a))
    sh.paste((40, 10, 15, 255), (20 + off[0], 20 + off[1]), m)
    return sh.filter(ImageFilter.GaussianBlur(blur))

# ---------- board items: (tip, sprite, cx, cy, rot, pin/tape) ----------
def build_items():
    it = []
    it.append((1, beads_bitmap(HEART, (215, 38, 61), s=22), 850, 400, -6, None))
    it.append((1, candle(), 205, 1235, 0, None))
    it.append((2, note(['Cómo quiero sentirme', 'en calma', 'agradecida', 'feliz y libre']), 300, 510, -4, 'pin'))
    it.append((3, polaroid('plane'), 645, 590, 6, 'pin'))
    it.append((3, polaroid('beach', 270, 310), 255, 870, -6, 'tape'))
    it.append((3, polaroid('mountain', 240, 290), 870, 780, 4, 'pin'))
    it.append((4, year_beads(), 590, 905, -2, None))
    it.append((4, strip('CONFÍO EN MÍ', (255, 255, 255), WINE), 580, 1035, -3, None))
    it.append((4, strip('SUEÑO EN GRANDE', (20, 20, 20), CREAM, 32), 470, 1140, 4, None))
    it.append((4, strip('PROPÓSITO', WINE, CREAM, 52), 600, 1275, -2, 'tape'))
    it.append((5, polaroid('home', 200, 240), 885, 1240, -5, 'pin'))
    return it

def board_base():
    im = bg(); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle((BX0+8, BY0+14, BX1+8, BY1+14), radius=18, fill=(20, 0, 5, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    rnd = np.random.default_rng(3)
    bw, bh = BX1-BX0, BY1-BY0
    base = np.array([214, 178, 132], float)[None, None, :] * (0.94 + 0.08*rnd.random((bh, bw, 1)))
    cork = Image.fromarray(np.clip(base, 0, 255).astype('uint8')).convert('RGBA').filter(ImageFilter.GaussianBlur(0.6))
    dd = ImageDraw.Draw(cork)
    for _ in range(900):
        x, y = rnd.integers(0, bw), rnd.integers(0, bh); r = rnd.integers(1, 3)
        c = int(rnd.uniform(140, 200)); dd.ellipse((x-r, y-r, x+r, y+r), fill=(c, int(c*.78), int(c*.55), 255))
    m = Image.new('L', (bw, bh)); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), radius=16, fill=255)
    im.paste(cork, (BX0, BY0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((BX0, BY0, BX1, BY1), radius=16, outline=(240, 200, 110, 255), width=10)
    d.rounded_rectangle((BX0+10, BY0+10, BX1-10, BY1-10), radius=10, outline=(120, 70, 40, 140), width=2)
    return im

PIN, TAPE = pin(), tape()
def place(im, sp, cx, cy, rot, fix, scale=1.0, alpha=1.0):
    if scale <= 0.02: return
    s = sp if scale == 1 else sp.resize((max(1, int(sp.width*scale)), max(1, int(sp.height*scale))), Image.BICUBIC)
    r = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = shadow(r)
    if alpha < 1:
        a = np.array(r); a[..., 3] = (a[..., 3]*alpha).astype('uint8'); r = Image.fromarray(a)
    im.alpha_composite(sh, (int(cx - sh.width/2 + 4), int(cy - sh.height/2 + 6)))
    im.alpha_composite(r, (int(cx - r.width/2), int(cy - r.height/2)))
    if fix and scale > 0.9:
        top = cy - s.height/2*math.cos(math.radians(rot)) + 6
        if fix == 'pin': im.alpha_composite(PIN, (int(cx - 17 + math.sin(math.radians(-rot))*0), int(top - 14)))
        else: im.alpha_composite(TAPE.rotate(rot+8, expand=True, resample=Image.BICUBIC), (int(cx - 66), int(top - 24)))

def lights(im, t, on):
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    pts = [(x, BY0 + 26 + 46*math.sin(math.pi*((x-BX0)/(BX1-BX0)))) for x in np.linspace(BX0+10, BX1-10, 60)]
    d.line(pts, fill=(60, 45, 30, 255), width=3)
    glow = Image.new('RGBA', (W, H)); g = ImageDraw.Draw(glow)
    for i, x in enumerate(np.linspace(BX0+50, BX1-50, 13)):
        y = BY0 + 26 + 46*math.sin(math.pi*((x-BX0)/(BX1-BX0))) + 12
        k = on * (0.55 + 0.45*math.sin(t*4 + i*1.3))
        col = [(255, 210, 110), (255, 140, 140), (255, 245, 220)][i % 3]
        d.rounded_rectangle((x-7, y-10, x+7, y+12), radius=6, fill=tuple(int(c*(0.55+0.45*k)) for c in col)+(255,))
        g.ellipse((x-26, y-26, x+26, y+30), fill=col+(int(170*k),))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(lay)

BASE = None; ITEMS = None
def bcard(name, tip, label, q, total=4.8, type_dur=2.2, seed=1):
    global BASE, ITEMS
    if BASE is None: BASE = board_base(); ITEMS = build_items()
    rnd = random.Random(seed)
    prev = BASE.copy()
    for (tp, sp, cx, cy, rot, fix) in ITEMS:
        if tp < tip: place(prev, sp, cx, cy, rot, fix)
    new = [x for x in ITEMS if x[0] == tip]
    sparks = [(rnd.uniform(40, W-40), rnd.choice([rnd.uniform(60, 230), rnd.uniform(1420, 1880)]), rnd.choice([7, 10, 13]), rnd.uniform(0, 6.28)) for _ in range(14)]
    f = M8(56); d0 = ImageDraw.Draw(prev); lines = wrap(d0, q.upper(), f, 900); lh = 74
    top = 1530 - (len(lines)-1)*lh/2; n = sum(len(l) for l in lines)
    T0 = 0.75  # typing start
    import shutil; shutil.rmtree(name, ignore_errors=True)
    os.makedirs(name, exist_ok=True); nf = int(round(total*FPS)); pops = []
    for i in range(nf):
        t = i/FPS; im = prev.copy()
        has_candle = tip >= 1
        if has_candle:  # flame always alive
            im.alpha_composite(flame(t), (205-65, 1235-105))
            gl = Image.new('RGBA', (220, 220)); ImageDraw.Draw(gl).ellipse((40, 30, 180, 170), fill=(255, 200, 100, int(70+25*math.sin(t*9))))
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)), (205-110, 1235-175))
        for j, (tp, sp, cx, cy, rot, fix) in enumerate(new):
            t0 = 0.12 + j*0.16
            if i == int(t0*FPS): pops.append(t0)
            p = (t - t0)/0.34
            if p <= 0: continue
            place(im, sp, cx, cy - 30*(1-ease(p)), rot + 14*(1-ease(p)), fix, scale=pop(p), alpha=min(1, p*2.5))
        if tip == 5: lights(im, t, ease((t-0.5)/0.6))
        d = ImageDraw.Draw(im)
        for (x, y, r, ph) in sparks:
            a = 0.5 + 0.5*math.sin(t*3 + ph); spark(d, x, y, r*(0.6+0.5*a), GOLD+(int(110+145*a),))
        pl = ease(t/0.5)
        lt = Image.new('RGBA', (W, 260)); ImageDraw.Draw(lt).text((W/2, 150 + 20*(1-pl)), label, font=SC(104), fill=CREAM+(int(255*pl),), anchor='mm')
        im.alpha_composite(lt, (0, 0))
        k = min(n, max(0, int(n*(t-T0)/type_dur))); rem = k; last = None
        for j, l in enumerate(lines):
            s = l[:max(0, rem)]; rem -= len(l)
            x0 = W/2 - d.textlength(l, font=f)/2; y = top + j*lh
            d.text((x0, y), s, font=f, fill=(255, 255, 255), anchor='lm')
            if s or last is None: last = (x0 + d.textlength(s, font=f), y)
        if t > T0 - 0.3 and ((i//12) % 2 == 0 or 0 < k < n): d.rectangle((last[0]+6, last[1]-30, last[0]+12, last[1]+30), fill=GOLD)
        im.convert('RGB').save(f'{name}/{i:04d}.jpg', quality=92)
    # audio: soft pops + typing clicks
    sr = 48000; a = np.zeros(int(total*sr)); rng = np.random.default_rng(seed)
    for t0 in pops:
        L = int(0.09*sr); tt = np.arange(L)/sr
        blip = np.sin(2*np.pi*(520 - 1800*tt)*tt) * np.exp(-tt*45) * 0.10
        p = int(t0*sr); a[p:p+L] += blip[:len(a[p:p+L])]
    chars = ''.join(lines); L = int(0.010*sr); win = np.hanning(9); win /= win.sum()
    for c in range(n):
        if chars[c] == ' ': continue
        p = int((T0 + c*type_dur/n + rng.uniform(-0.012, 0.012))*sr); p = max(p, 0)
        click = np.convolve(rng.normal(0, 1, L), win, 'same')*np.exp(-np.linspace(0, 7, L))*rng.uniform(0.05, 0.08)
        a[p:p+L] += click[:len(a[p:p+L])]
    s = (np.clip(a, -1, 1)*32767).astype(np.int16); s = np.repeat(s[:, None], 2, 1)
    w = wave.open(f'{name}.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes()); w.close()
    run('-framerate', str(FPS), '-i', f'{name}/%04d.jpg', '-i', f'{name}.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-t', str(nf/FPS), f'{name}.mov')
    return f'{name}.mov'
