import sys,os,math;sys.path.insert(0,os.path.dirname(__file__))
from santas import *
D='/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/santa'
def scene(c):
    # spool on table + santa pulling thread
    ground(c,600,835,120)
    spool(c,560,830,.9)
    ground(c,700,840,60)
    h3=santa(c,700,840,.72,flip=True,armL=(-.2,.6),armR=(.5,.5),seed=7,look=-1)
    # santa on red flower weaving with needle
    ground(c,330,268,55)
    h1=santa(c,330,268,.72,armL=(-.2,.9),armR=(1.0,.0),seed=1,look=1)
    nx,ny=needle(c,h1['R'][0]-6,h1['R'][1]+4,-0.6,80)
    # golden thread from spool -> santa3 hands -> needle eye, with beads strung
    pts=[(560,770),(620,760),(660,740),(h3['L'][0],h3['L'][1]),(h3['L'][0]-60,600),(420,520),(380,430),(360,380),(h1['R'][0]+10,h1['R'][1]+40),(h1['R'][0],h1['R'][1])]
    thread(c,pts,w=3)
    for t,(bx,by) in enumerate([(612,560),(560,538),(505,520),(455,505)]):bead(c,bx,by,9,[GOLD,RED,GOLD,(.95,.93,.88)][t])
    # ladder santa with bead
    ladder(c,1045,770,935,430)
    ground(c,1000,620,40)
    h2=santa(c,990,610,.62,flip=True,armL=(-.5,-1.0),armR=(.6,-1.0),seed=3)
    bead(c,(h2['L'][0]+h2['R'][0])/2,(h2['L'][1]+h2['R'][1])/2-14,22)
    # magnifier santa on lower red flower
    ground(c,170,690,50)
    h4=santa(c,170,690,.66,armL=(-.4,.8),armR=(1.05,-.1),seed=5,look=1)
    magnifier(c,h4['R'][0],h4['R'][1],-.35,1.0)
compose(f'{D}/a.jpg',f'{D}/out_a.jpg',scene,logo='/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/vid/logo.jpg')
