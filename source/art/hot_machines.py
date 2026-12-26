"""Bar and samovar built around the two north ports. All moving parts pivot on their mounts."""
from machines import *
from machines import machine as station
from hot_drinks import pot,beanpile,lamina,bean_,handle
def vapour(g):
    n=g.noise(12,4,.51,g.drift(.18))
    a=g.ramp(n,[(.18,.019),(.43,.147),(.62,.44),(.83,.62)])
    t=g.n('ShaderNodeBsdfTransparent')
    p=g.n('ShaderNodeBsdfDiffuse',{'Color':(.91,.89,.82,1.)})
    f=g.n('ShaderNodeMixShader')
    g.set(f.inputs[0],a)
    for i,o in enumerate([t,p]):g.t.links.new(o.outputs[0],f.inputs[i+1])
    g.t.links.new(f.outputs[0],g.out.inputs[0])
SPEC['steam-wisp']=vapour
def steam_(x,y,z):
    groups=[]
    if not K.idle:
        for j in range(3):
            with Grp(x,y,z) as g:
                ts=np.linspace(0,1,17)
                tube([(x+.031*j+t*(.10+.13*S(6*t+j*2.11)),y+.09*t*C(7*t+j),z+t*.59) for t in ts],
                    [.003,.04,.072,.058,.092,.047,.001],'steam-wisp',7,False)
            groups.append(g)
    def at(t):
        for i,g in enumerate(groups):g.set(r=(0,.18*S(TAU*t+i),0),sc=(1.,1.,.86+.15*S(TAU*t*2+i*2.1)))
    return at
def feed(end):
    for e in [-1,1]:
        tube([(e,1.91,.14),(e,1.59,.14),(.99*e,1.29,.21),(.83*e,1.09,.42),(.53*e,.63,end)],.073,'copperp')
        for y in [1.48,1.62,1.80]:
            ring((e,y,.145),.083,.021,'brass',(0,1,0),20,6)
        boxes([(e,1.571,.053,.26,.089,.068)],'iron',.011)
def base(seed):
    flags(2.84,2.72,n=5,seed=seed)
    for x in (-1.09,1.09):
        for y in (-.92,.92):
            boxes([(x,y,.049,.28,.28,.414)],'dark',.023)
            boxes([(x,y,.076,.31,.31,.083)],'brass',.011)
    boxes([(0,0,.365,2.63,2.27,.142)],'dark',.021)
    boxes([(0,y*.39,.496,2.735,.382,.102) for y in [-3,-2,-1,0,1,2,3]],'oak',.012)
    for e in [-1,1]:
        boxes([(e*1.303,0,.47,.112,2.71,.149)],'iron',.016)
        bolts([(e*1.3,y*.39,.623) for y in (-3,-2,0,2,3)],'brass',.025)
        boxes([(0,e*1.32,.45,2.69,.07,.134)],'copper',.007)
    bolts([(i*.307,-1.36,.519) for i in range(-4,5)],'brass',.023,(0,-1,0))
    feed(.64)
def stream(x,y,z,h,m):
    with Grp(x,y,z) as g:
        tube([(x,y,z),(x+.004,y,z-.35*h),(x-.003,y,z-.69*h),(x,y,z-h)],[.024,.015,.011,.026],m,10)
    def at(a):
        g.hide(a<=.02 or K.idle)
        if a>.02:g.set(sc=(a,a,1))
    return at
@station(4.5,5.6,.91)
def samovar():
    base(26)
    x,y=0,.276
    for i in range(4):
        a=PI/4+i*PI/2
        tube([(.61*C(a),y+.61*S(a),.61),(.54*C(a),y+.54*S(a),.71),(.33*C(a),y+.33*S(a),.786)],[.105,.07,.109],'brass')
    lathe([(0,.712),(.555,.72),(.51,.798),(.328,.85),(.299,.947),(.377,.983),(.38,1.103),(.295,1.176),(.503,1.22),(0,1.22)],'brass',(x,y,0),56)
    for i in range(18):
        a=i*TAU/18
        cyl(.36*C(a),y+.36*S(a),1.045,.038,.03,'hole',8,axis=(C(a),S(a),0),bev=0)
    prof=[(.314,1.144),(.50,1.193),(.596,1.259),(.652,1.457),(.776,1.989),(.817,2.239),(.773,2.313),(.71,2.395),(.792,2.51),(.865,2.55)]
    lathe([(0,1.144)]+prof+[(0,2.55)],'copper',(0,y,0),80)
    # Raised flutes are drawn along the tapered wall with arched ends.
    for i in range(24):
        a=i*TAU/24
        v=[]
        for u in np.linspace(0,1,19):
            for b in [-1,-.76,-.34,0,.34,.76,1]:
                z=1.25+u*(.947+.087*math.sqrt(1-b*b))
                r=np.interp(z,[v[1] for v in prof],[v[0] for v in prof])+.053*(1-b*b)*(S(PI*u)**.32)
                v.append((C(a+b*.107)*r,y+S(a+b*.107)*r,z))
        mesh(v,[(i,i+1,i+8,i+7) for i in range(len(v)-7) if i%7!=6],'copperp',0,85)
    for z,r in [(1.237,.582),(1.285,.61),(2.51,.798),(2.561,.847),(2.657,.668)]:
        ring((0,y,z),r,.024,'gold')
    bolts([(.856*C(a),y+.856*S(a),2.543) for a in np.arange(66)*TAU/66],'brass',.023)
    lathe([(0,2.53),(.864,2.53),(.86,2.57),(.77,2.608),(.67,2.68),(.428,2.711),(.293,2.793),(.272,2.844),(.353,2.916),(0,2.916)],'brass',(0,y,0))
    pot((0,y,2.903),.58,'eblue')
    for e in [-1,1]:
        for h in [-.205,.205]:
            tube([(e*.69,y+h,1.939),(e*.897,y+h,1.97),(e*1.016,y+h,2.177),(e*1.196,y+h,2.177)],[.09,.058,.045,.061],'brass')
            ring((e*1.164,y+h,2.19),.09,.019,'copperp',(0,1,0),20,6)
        cyl(e*1.164,y-.261,2.19,.083,.522,'dark',24,axis=(0,1,0))
        bolts([(e*1.164,y-.253,2.19)],'gold',.052,(0,-1,0))
    cyl(0,y-.557,1.49,.156,.164,'gold',32,axis=(0,-1,0))
    tube([(0,y-.608,1.49),(0,-.82,1.49),(0,-1.039,1.45),(0,-1.039,1.308)],[.07,.071,.062,.048],'brass')
    ring((0,-1.039,1.322),.054,.017,'copperp')
    cyl(0,-.786,1.43,.089,.249,'brass')
    with Grp(0,-.786,1.654) as tap:
        cyl(0,-.786,1.606,.052,.247,'steel')
        for e in [-1,1]:ring((e*.083,-.786,1.812),.088,.023,'dark',(0,1,0),22,7)
    pour=stream(0,-1.039,1.308,.358,'oolong')
    plateware((0,-1.032,.604),.313)
    vessel(0,-1.032,.636,[(.127,0),(.182,.27),(.187,.337)],.022,'eblue',36)
    disc(0,-1.032,.957,.162,'oolong')
    handle((0,-1.032,.639),.184,.323,'brass',.026)
    for i in range(2):
        px,py=[(-.87,-.669),(.862,-.633)][i]
        cyl(px,py,.598,.276,.411,'celadon' if i else 'jugd',32)
        for z in [.654,.963,1.018]:ring((px,py,z),.273,.019,'brass')
        if i:
            disc(px,py,1.011,.245,'leafd')
            for j in range(6):lamina((px,py,1.027),.301,j*2.4,.42,'springtip' if j%2 else 'jade',.29,False)
        else:
            cyl(px,py,1.023,.259,.048,'copperp');cyl(px,py,1.07,.06,.059,'brass')
    vap=steam_(.473,y-.18,2.687)
    def at(t):
        a=.5-.5*C(TAU*t)
        tap.set(r=(0,0,a*PI*.56))
        pour(min(1,max(0,(a-.32)*4)))
        vap(t)
    return at
@station(4.5,5.6,.91)
def espresso_bar():
    base(43)
    # A worn enamel boiler behind two polished group heads. Relief seams and
    # slotted intake vents break up the panels even in the idle pose.
    boxes([(0,.369,.596,2.37,1.46,1.05)],'cafe',.135)
    boxes([(0,.426,1.396,2.44,1.45,.76)],'emint',.19)
    boxes([(0,.443,2.075,2.34,1.36,.139)],'copper',.068)
    boxes([(0,-.33,.811,2.26,.099,.949)],'copper',.036)
    for e in [-1,1]:
        boxes([(e*1.14,.324,.665,.157,1.54,1.392)],'emint',.069)
        boxes([(e*1.17,.29,.718,.108,1.57,.071),(e*1.17,.319,1.83,.108,1.49,.068)],'brass',.022)
        for j in range(7):
            boxes([(e*1.221,.11,.905+j*.108,.016,.791,.052)],'hole',.008)
        bolts([(e*1.14,-.453,z) for z in [.879,1.44,1.901]],'gold',.021,(0,-1,0))
    bolts([(.147*i,-.363,1.742) for i in range(-7,8)],'steel',.017,(0,-1,0))
    boxes([(0,-.83,.60,2.275,.92,.149)],'copperp',.028)
    boxes([(0,-.836,.74,2.174,.78,.039)],'hole',.012)
    boxes([(.069*i,-.84,.77,.033,.75,.037) for i in range(-15,16)],'steel',.007)
    for y in (-1.219,-.462):boxes([(0,y,.767,2.18,.043,.042)],'brass',.008)
    gauge((0,-.33,1.781),.194,(0,-1,.4),-.506)
    for h in (.23,.75):
        tube([(-.945,h,2.2),(-.945,h,2.335),(.349,h,2.335),(.349,h,2.2)],.022,'brass',8,False)
    for j in range(3):
        x=-.743+j*.431
        lathe([(0,0),(.19,0),(.185,.139),(.099,.21),(.115,.249),(0,.249)],'china',(x,.535,2.208),30)
        ring((x,.396,2.343),.076,.018,'china',(1,0,0),22,6)
    # Glass hopper with roasting levels, ribbed brass burr housing and drive shaft.
    hx,hy=.783,.54
    cyl(hx,hy,2.21,.277,.255,'iron')
    for z in np.linspace(2.26,2.44,5):ring((hx,hy,z),.282,.018,'brass')
    lathe([(.161,0),(.394,.294),(.397,.622),(.361,.656),(.359,.299),(.137,.03)],'clear',(hx,hy,2.463))
    lathe([(0,0),(.156,.023),(.357,.302),(.35,.415),(0,.417)],'roast',(hx,hy,2.476))
    beanpile((hx,hy,2.89),.345,N=28)
    cyl(hx,hy,3.101,.392,.061,'copperp')
    cyl(hx,hy,3.162,.071,.062,'dark')
    groups=[]
    for e in [-1,1]:
        x=.489*e
        y=-.663
        cyl(x,-.265,1.688,.183,.412,'steel',28,axis=(0,-1,0))
        lathe([(0,1.288),(.074,1.288),(.079,1.339),(.191,1.366),(.224,1.413),(.184,1.527),(.19,1.89),(.211,1.961),(.175,2.101),(.15,2.147),(0,2.147)],'steel',(x,y,0),36)
        for r,z in [(.219,1.431),(.193,1.53),(.19,1.86),(.211,1.936),(.161,2.093)]:ring((x,y,z),r,.023,'brass')
        for t0 in range(3):bolts([(x+.167*S(t0-1),y-.168*C(t0-1),1.728)],'iron',.024,(0,-1,0))
        tube([(x,y,1.46),(x+.15*e,-.858,1.46),(x+.354*e,-1.181,1.46)],[.051,.041,.042],'steel')
        tube([(x+.17*e,-.89,1.46),(x+.361*e,-1.194,1.46)],[.068,.084],'dark')
        # Hinge pin through two fork ears. The short end drives a slotted piston.
        for offset in [-.115,.115]:
            boxes([(x+offset,y,2.097,.052,.153,.277)],'copperp',.024)
        cyl(x-.172,y,2.293,.057,.344,'iron',18,axis=(1,0,0))
        with Grp(x,y,2.293) as beam:
            tube([(x,y+.14,2.293),(x,y-.794,2.293)],[.054,.035],'steel',12)
            cyl(x,y-.675,2.293,.073,.367,'dark',24,axis=(0,-1,0))
            for q in [.694,.993]:ring((x,y-q,2.293),.068,.013,'gold',(0,1,0),20,6)
            ring((x,y,2.293),.075,.026,'brass',(1,0,0),22)
        with Grp(x,y,2.118) as piston:
            cyl(x,y+.066,1.991,.048,.308,'brass')
            boxes([(x,y+.066,2.262,.128,.173,.042)],'steel',.009)
        vessel(x,y,.812,[(.119,0),(.155,.043),(.201,.267),(.19,.301)],.018,'china',36)
        handle((x,y,.82),.181,.291,'china',.024)
        disc(x,y,1.089,.176,'shot')
        ring((x,y,1.09),.16,.011,'crema')
        groups.append((beam,piston,stream(x,y,1.294,.204,'shot')))
        tube([(e*.937,-.322,1.864),(e*1.053,-.566,1.762),(e*1.063,-.713,1.315),(e*.921,-.743,1.082)],.029,'steel')
        cyl(e*.943,-.373,1.857,.086,.114,'dark',10,axis=(0,-1,0))
    vap=steam_(.933,-.745,1.083)
    def at(t):
        for i,(b,p,flow) in enumerate(groups):
            u=(t+.5*i)%1
            a=-.644+.697*C(TAU*u)
            b.set(r=(a,0,.275*(2*i-1)))
            p.set(m=(0,0,.121*S(a)))
            flow(max(0,S(TAU*u))**.52)
        vap(t)
    return at

