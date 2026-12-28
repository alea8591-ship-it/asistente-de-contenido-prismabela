"""Animated teaser stories for the Vision Board 2027 reel.
Leaves the lower area free for an Instagram sticker (poll / question box)."""
import math, os, shutil, random
from PIL import Image, ImageDraw
import lib, board
from lib import W, H, FPS, CREAM, WINE, GOLD, M8, SC, run, spark
from board import polaroid, place, beads_bitmap, bead, strip, ease, pop, DIG

OUT = '/home/user/'
board.BY0, board.BY1 = 470, 1300  # board area, sticker space below (1340-1640)

def sparkles(im, t, rnd_seed):
    rnd = random.Random(rnd_seed); d = ImageDraw.Draw(im)
    for _ in range(16):
        x, y = rnd.uniform(40, W-40), rnd.choice([rnd.uniform(220, 300), rnd.uniform(1320, 1700)])
        r, ph = rnd.choice([7, 10, 13]), rnd.uniform(0, 6.28)
        a = 0.5 + 0.5*math.sin(t*3 + ph); spark(d, x, y, r*(0.6+0.5*a), GOLD + (int(110+145*a),))

def title(im, t, top, bottom, y=275):
    p = ease(t/0.6); lay = Image.new('RGBA', (W, 300)); d = ImageDraw.Draw(lay)
    d.text((W/2, 60 + 20*(1-p)), top, font=M8(56), fill=(255, 255, 255, int(255*p)), anchor='mm')
    p2 = ease((t-0.3)/0.6)
    d.text((W/2, 160 + 20*(1-p2)), bottom, font=SC(118), fill=CREAM + (int(255*p2),), anchor='mm')
    im.alpha_composite(lay, (0, y - 60))

def render(name, frame_fn, total):
    d = lib.B + 'vb/' + name; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i in range(int(total*FPS)):
        frame_fn(i/FPS).convert('RGB').save(f'{d}/{i:04d}.jpg', quality=93)
    out = OUT + name + '.mp4'
    run('-framerate', str(FPS), '-i', f'{d}/%04d.jpg', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', out)
    return out

# ---------- Story A: ¿Qué pondrías en tu vision board? ----------
BASE_A = board.board_base()
PA = [(polaroid('plane', 250, 290), 310, 690, -5), (polaroid('beach', 250, 290), 770, 700, 4),
      (polaroid('mountain', 250, 290), 320, 1080, 3), (polaroid('home', 250, 290), 760, 1090, -4)]
def frame_a(t):
    im = BASE_A.copy()
    for j, (sp, cx, cy, rot) in enumerate(PA):
        p = (t - (0.7 + j*0.35))/0.4
        if p > 0: place(im, sp, cx, cy - 30*(1-ease(p)), rot + 14*(1-ease(p)), 'pin', scale=pop(p), alpha=min(1, p*2.5))
    # gentle sway once all are in
    title(im, t, '¿QUÉ PONDRÍAS EN TU', 'vision board?')
    sparkles(im, t, 1); return im

# ---------- Story B: ¿Cuál es tu palabra del 2027? ----------
BASE_B = board.board_base()
rows = [''] * 7
for ch in '2027':
    for i in range(7): rows[i] += DIG[ch][i] + ' '
CELLS = [(x, y) for x in range(len(rows[0])) for y in range(7) if rows[y][x] == '#']  # woven column by column
BS = 30; BEAD = bead((150, 25, 45), BS)
GX = W/2 - len(rows[0])*(BS+1)/2; GY = 600
WORDS = ['PROPÓSITO', 'CALMA', 'CRECER', 'VIAJAR', 'GRATITUD']
WSPR = [strip(w, WINE, CREAM, 96) for w in WORDS]
def frame_b(t):
    im = BASE_B.copy()
    n = int(len(CELLS) * min(1, max(0, (t-0.6)/2.2)))
    for k, (x, y) in enumerate(CELLS[:n + 1]):
        if k == n:
            p = ((t-0.6)/2.2*len(CELLS)) - n
            if n >= len(CELLS) or p <= 0: continue
            s = BEAD.resize((max(1, int(BS*pop(p))),)*2, Image.BICUBIC)
            im.alpha_composite(s, (int(GX + x*(BS+1) + (BS-s.width)/2), int(GY + y*(BS+1) + (BS-s.height)/2)))
        else:
            im.alpha_composite(BEAD, (int(GX + x*(BS+1)), int(GY + y*(BS+1))))
    if t > 3.0:  # rotating word of the year
        k = int((t-3.0)/0.9) % len(WORDS); p = ((t-3.0) % 0.9)/0.35
        place(im, WSPR[k], W/2, 1050, -3 + (k % 2)*5, 'tape', scale=pop(min(1, p)))
    title(im, t, '¿CUÁL ES TU PALABRA', 'del 2027?')
    sparkles(im, t, 2); return im

# ---------- Story C: ¿Qué tan lista estás para tu 2027? (checklist + slider) ----------
from board import CG, M7
BASE_C = board.board_base()
ITEMS_C = ['Elegir mi palabra', 'Buscar mis imágenes', 'Escribir cómo quiero sentirme', 'Armar mi vision board']
NW, NH = 760, 640
def note_c():
    k = 2; im = Image.new('RGBA', (NW*k, NH*k)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, NW*k, NH*k), fill=(255, 248, 215, 255))
    for y in range(150, NH, 110): d.line((30*k, y*k, (NW-30)*k, y*k), fill=(150, 190, 220, 200), width=2*k)
    d.line((90*k, 0, 90*k, NH*k), fill=(230, 120, 130, 200), width=2*k)
    d.text((NW/2*k, 78*k), 'Mi 2027', font=SC(96*k), fill=WINE + (255,), anchor='mm')
    for i, it in enumerate(ITEMS_C):
        y = 205 + i*110
        d.rounded_rectangle((115*k, (y-24)*k, 163*k, (y+24)*k), radius=8*k, outline=WINE + (255,), width=4*k)
        d.text((190*k, y*k), it, font=CG(50*k), fill=(60, 45, 45, 255), anchor='lm')
    return im.resize((NW, NH), Image.LANCZOS)
NOTE_C = note_c()
def check(im, x, y, p):
    if p <= 0: return
    d = ImageDraw.Draw(im); pts = [(x-14, y+2), (x-3, y+15), (x+22, y-20)]
    seg1 = min(1, p*2); seg2 = max(0, min(1, p*2-1))
    d.line([pts[0], (pts[0][0]+(pts[1][0]-pts[0][0])*seg1, pts[0][1]+(pts[1][1]-pts[0][1])*seg1)], fill=(200, 30, 50, 255), width=9)
    if seg2 > 0: d.line([pts[1], (pts[1][0]+(pts[2][0]-pts[1][0])*seg2, pts[1][1]+(pts[2][1]-pts[1][1])*seg2)], fill=(200, 30, 50, 255), width=9)
def frame_c(t):
    im = BASE_C.copy(); cx, cy = W/2, 885
    p = (t-0.5)/0.45
    if p > 0:
        place(im, NOTE_C, cx, cy - 30*(1-ease(p)), -2 + 10*(1-ease(p)), 'pin', scale=pop(p), alpha=min(1, p*2.5))
    if t > 1.0:
        a = math.radians(-2); x0, y0 = cx - NW/2, cy - NH/2
        for i in range(3):  # first three ticked, the last one waits for you
            lx, ly = x0 + 139, y0 + 205 + i*110
            rx = cx + (lx-cx)*math.cos(a) - (ly-cy)*math.sin(a); ry = cy + (lx-cx)*math.sin(a) + (ly-cy)*math.cos(a)
            check(im, rx, ry, (t - (1.4 + i*0.7))/0.35)
        if t > 3.6:  # last box blinks
            lx, ly = x0 + 139, y0 + 205 + 3*110
            rx = cx + (lx-cx)*math.cos(a) - (ly-cy)*math.sin(a); ry = cy + (lx-cx)*math.sin(a) + (ly-cy)*math.cos(a)
            g = Image.new('RGBA', (W, H)); al = int(120*(0.5+0.5*math.sin(t*6)))
            ImageDraw.Draw(g).rounded_rectangle((rx-32, ry-32, rx+32, ry+32), radius=10, outline=GOLD + (al,), width=6)
            im.alpha_composite(g)
    title(im, t, '¿QUÉ TAN LISTA ESTÁS', 'para tu 2027?')
    sparkles(im, t, 3); return im

if __name__ == '__main__':
    print(render('Prismabela_Historia_VB_que_pondrias', frame_a, 6.0))
    print(render('Prismabela_Historia_VB_tu_palabra', frame_b, 7.6))
    print(render('Prismabela_Historia_VB_que_tan_lista', frame_c, 6.5))
