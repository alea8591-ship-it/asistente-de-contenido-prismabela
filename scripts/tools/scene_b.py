import sys,os,math;sys.path.insert(0,os.path.dirname(__file__))
from santas import *
D='/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/santa'
def scene(c):
    # santa pulling a long string of Miyuki beads across the table
    ground(c,930,640,55)
    h=santa(c,930,640,.7,armL=(-.95,.35),armR=(-.4,.7),seed=11,look=-1)
    hx,hy=h['L']
    pts=[]
    for i in range(16):
        t=i/15;x=hx-t*300;y=hy+math.sin(t*3.1)*40+t*60;pts.append((x,y))
    c.set_source_rgb(.93,.78,.35);c.set_line_width(2.5);c.move_to(*pts[0])
    for p in pts[1:]:c.line_to(*p)
    c.stroke()
    cols=[GOLD,RED,GOLD,(.95,.93,.88),GOLD,RED]
    for i,(x,y) in enumerate(pts[1:]):bead(c,x,y,10,cols[i%6])
    # santa wrapping a gift
    ground(c,960,900,70)
    giftbox(c,880,880,1.1)
    santa(c,985,905,.7,armL=(-.9,.75),armR=(-.25,.95),seed=13,look=-1)
    # santa on red flower with needle sewing a petal
    ground(c,370,330,55)
    h1=santa(c,370,330,.68,armL=(-.3,.8),armR=(1.0,.4),seed=15,look=1)
    needle(c,h1['R'][0]-4,h1['R'][1]+2,.35,70)
    c.set_source_rgb(.93,.78,.35);c.set_line_width(2.5);c.move_to(h1['R'][0],h1['R'][1]);c.curve_to(h1['R'][0]+60,h1['R'][1]+70,h1['R'][0]+20,h1['R'][1]+110,h1['R'][0]-30,h1['R'][1]+120);c.stroke()
    # santa on lower red flower carrying a bead on shoulder
    ground(c,170,560,50)
    h2=santa(c,170,560,.64,armL=(.55,.75),armR=(-.55,.75),seed=17)
    bead(c,(h2['L'][0]+h2['R'][0])/2,(h2['L'][1]+h2['R'][1])/2-6,24)
compose(f'{D}/b.jpg',f'{D}/out_b.jpg',scene,logo='/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/vid/logo.jpg')
