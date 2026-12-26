"""A roofless bakehouse and cast brass achievement frames. Run via playtest.py."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from world import *
from resources_guard import ROOT,status
def ruins(hd):
    r=random.Random(37)
    def place(x,y,f,angle=0,scale=1):
        with Grp() as g:f()
        g.set((x,y,0),(0,0,angle),scale)
    place(-1.48,.69,lambda:oldoven(0),-.14,1.08)
    place(2.25,-1.62,lambda:cart(0),-.31,1.03)
    place(-2.86,-1.43,lambda:flowerbed(2),-.22,1.37)
    place(-1.7,-1.9,lambda:flowerbed(1),.08,1.07)
    # Staggered courses on two broken returns. The old lintel has fallen into the doorway.
    def wall(x,y,n,angle):
        for i,height in enumerate(n):
            for j in range(height):
                u=i*.55+.24*(j%2)
                a=x+u*C(angle); b=y+u*S(angle)
                box(a,b,j*.235,.532+r.uniform(-.02,.012),r.uniform(.36,.42),.23,r.choice(['paving','moss','moss','stone']),.035,angle+r.uniform(-.038,.038),r.uniform(-.048,.048))
            if hd and height>=3 and (i%3==0 or i==10):
                A=bot.Garden(i+44+int(10*abs(y)))
                bot.trail(A,x+.54*i*C(angle),y+.54*i*S(angle)-.18,height*.235,.27+.08*(i%4))
                A.draw()
    wall(-3.42,2.24,[6,6,4,3,2,1,1,0,1,2,4,5,3],0)
    wall(-3.45,1.8,[5,4,3,1,2,1,0],-PI/2)
    wall(3.45,1.76,[3,2,1,1],-PI/2)
    wall(-3.32,-2.78,[2,2,1,0,1],0)
    # The cracked threshold, stones displaced by roots.
    for i in range(7):
        for j in range(3):
            if (j,i) in [(0,1),(2,4),(0,6)]:continue
            box(-.57+j*.56-.15*S(i)+r.uniform(-.04,.04),.45-.61*i,-.055,.53,.57,r.uniform(.095,.15),'paving',.036,r.uniform(-.09,.09),r.uniform(-.08,.08))
    for i in range(32):
        x,y=r.choice([(-3.5,-2.65),(-2.37,-2.77),(2.84,1.36),(1.05,2.34),(-3.51,1.12)])
        x+=r.uniform(-.68,.62);y+=r.uniform(-.55,.47)
        box(x,y,.0,r.uniform(.14,.42),r.uniform(.14,.29),r.uniform(.1,.23),r.choice(['brick','moss','granite']),.035,r.random()*6,.25*r.random(),.3*r.random())
    for i,(x,y) in enumerate([(1.53,.45),(2.06,.31),(1.21,-.12),(2.47,.69),(.97,.76),(-.72,-.66)]):
        place(x,y,lambda:p_pots(0,0,r,i),.22,1.45)
    box(1.62,1.41,.19,2.49,.33,.2,'dark',.028,-.31,0,.15)
    box(-2.58,-.58,.07,1.8,.19,.12,'oak',.02,-.22,.11,.02)
    if hd:
        for j in (-.97,-.81,.55,.81):
            cyl(1.62+j*.95,1.41-j*.305,.378-j*.15,.041,.02,'iron',8)
        for j in range(7):
            box(1.62+.96*j/7,1.41-.31*j/7,.391-.15*j/7,.15,.017,.011,'iron',.003,-.31)
        for x,y in [(-3.32,2.38),(-3.32,1.24),(2.32,2.06),(2.9,1.17),(-2.72,-2.47),(-1.21,-1.4),(-2.5,-.56),(1.55,1.27)]:
            for k in range(3):bot.bouquet((x+r.uniform(-.29,.29),y+r.uniform(-.28,.28),.1),r.uniform(.16,.27),r.randrange(99))
        for x,y in [(2.62,1.83),(-2.82,2.1),(-.28,2.32),(-1.23,-.37),(-3.1,-2.67),(-1.75,-2.47),(2.71,.6),(1.34,-.17),(.63,-2.78),(-.83,-2.27)]:
            blades([(x+r.uniform(-.74,.74),y+r.uniform(-.38,.38),0) for i in range(190)],.42,.033,'grass',.92,r.randrange(100))
        for x,y in [(-1.22,-.6),(1.4,1.17),(2.44,-.45)]:
            straw(67,x,y,.83,.63,0,17,.14)
def medal(hd):
    # Rotate the whole mount towards the camera. A cast rim with fluted, alternating leaves.
    with Grp() as g:
        for e in (-1,1):
            with Grp() as ribbon:
                plate([[(-.23,.38),(.23,.38),(.23,-.48),(0,-.31),(-.23,-.48)]],.05,'cred')
                for s in (-1,1):box(s*.177,.005,.054,.025,.79,.012,'gold',.004)
            ribbon.set((.32*e,-.57,0),(0,0,e*.39))
        lathe([(0,0),(.87,0),(.89,.09),(.87,.15),(.81,.18),(.77,.12),(0,.12)],'brass',(0,.15,.07),96)
        cyl(0,.15,.18,.78,.05,'slate',96)
        for R in [.88,.65]:ring((0,.15,.245),R,.028,'gold',n=96)
        if hd:
            for i in range(64):
                a=TAU*i/64
                x,y=.756*C(a),.15+.756*S(a)
                lathe([(0,0),(.032,.067),(.028,.092),(0,.139)],'gold',(x-.063*C(a+.21),y-.063*S(a+.21),.241),10,(C(a+.21),S(a+.21),.05))
        for i in range(4):
            a=i*PI/2;box(.767*C(a),.15+.767*S(a),.236,.136,.136,.064,'copperp',.02,.785)
    g.set((0,0,0),(PI/4,0,0))
hd='hd' in sys.argv
out=ROOT/'renders/playtest'/('hd' if hd else 'draft')
out.mkdir(exist_ok=True)
for key in ['kitchen','medal']:
    path=out/(key+'.png')
    if path.exists():continue
    reset(48 if hd else 6)
    world((.62,.70,.86),.7); sun(SUN,4.6,(1,.93,.80))
    if key=='kitchen':
        camera(10,8,0,1.5 if hd else .75);ruins(hd);catcher()
    else:
        camera(2.5,2.5,0,3 if hd else 1.5);medal(hd)
    bpy.context.view_layer.update()  # One continuous model, no grid compensation.
    render(str(path))
    status('Rendered '+out.name+' '+key+' with the 45 degree camera.')



