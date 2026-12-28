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

# ---------- Story C: ¿Cuántas ganas tienes de soñar en grande? (heart meter + slider) ----------
BASE_C = board.board_base()
HEART_BIG = ['   ####     ####   ', '  ######   ######  ', ' ######## ######## ', '###################',
             '###################', '###################', ' ################# ', '  ###############  ',
             '   #############   ', '    ###########    ', '     #########     ', '      #######      ',
             '       #####       ', '        ###        ', '         #         ']
HB = 38; HG = 2
HCELLS = [(x, y) for y in range(len(HEART_BIG)) for x in range(len(HEART_BIG[0])) if HEART_BIG[y][x] == '#']
HCELLS.sort(key=lambda c: (-c[1], abs(c[0]-9)))  # fill from the bottom up, centre first
HRED = bead((215, 38, 61), HB); HGHOST = bead((235, 215, 185), HB)
def frame_c(t):
    im = BASE_C.copy()
    w = len(HEART_BIG[0])*(HB+HG); h = len(HEART_BIG)*(HB+HG)
    lay = Image.new('RGBA', (w, h))
    n = int(len(HCELLS)*min(1, max(0, (t-0.6)/3.0)))
    for k, (x, y) in enumerate(HCELLS):
        lay.alpha_composite(HRED if k < n else HGHOST, (x*(HB+HG), y*(HB+HG)))
    s = 1.0
    if t > 3.7: s = 1 + 0.05*max(0, math.sin((t-3.7)*2*math.pi*1.2))**4  # heartbeat
    if s != 1.0: lay = lay.resize((int(w*s), int(h*s)), Image.BICUBIC)
    if t > 3.6:  # warm glow once full
        g = Image.new('RGBA', (W, H)); al = int(90*ease((t-3.6)/0.6))
        ImageDraw.Draw(g).ellipse((W/2-330, 900-300, W/2+330, 900+300), fill=(255, 160, 150, al))
        from PIL import ImageFilter
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    im.alpha_composite(lay, (int(W/2 - lay.width/2), int(890 - lay.height/2)))
    title(im, t, '¿CUÁNTAS GANAS TIENES', 'de soñar en grande?')
    sparkles(im, t, 3); return im

if __name__ == '__main__':
    print(render('Prismabela_Historia_VB_que_pondrias', frame_a, 6.0))
    print(render('Prismabela_Historia_VB_tu_palabra', frame_b, 7.6))
    print(render('Prismabela_Historia_VB_ganas_de_sonar', frame_c, 6.0))
