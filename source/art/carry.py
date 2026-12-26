
"""Everything that carries, and the banquet table.
R[name]=dict(rows,frames,w,h,dy,f)   f(row) models one row and returns at(t). One small picture per row and frame, pack.py makes the sheets."""
from machines import *
import machines
R={}
def rows(name,n,frames=1,w=2,h=2,dy=0,**k):
    def d(f): R[name]=dict(rows=n,frames=frames,w=w,h=h,dy=dy,f=f,**k); return f
    return d
ANG=dict(E=0,N=PI/2,W=PI,S=-PI/2)
KIND=dict(plain=dict(bed='beltc',slat='beltr',rail='oak',trim='copper',pin='iron'),marble=dict(bed='shade',slat='mslat',rail='wiron',trim='gold',pin='brass'))
CURVES=['WN','WS','EN','ES','SE','SW','NE','NW']; VEC=dict(E=(1,0),W=(-1,0),N=(0,1),S=(0,-1))
SPEC['beltc']=lambda g:cloth(g,(.30,.215,.125),.92,95)
SPEC['beltr']=lambda g:cloth(g,(.235,.165,.092),.92,95)
SPEC['mslat']=lambda g:stone(g,(.335,.325,.300),.26,.16,0,1.1)
SPEC['shade']=lambda g:g.bsdf(Base_Color=(.012,.009,.007),Roughness=1.)
def belt(kind):
    k=KIND[kind]
    def f(row):
        if row<4:
            d='EWNS'[row]; G=Grp(0,0,0); G.__enter__(); boxes([(0,0,.0,3.2,.86,.05)],k['bed'],.004); boxes([(0,e*.405,.05,3.2,.05,.008) for e in(-1,1)],'shade',.0); M=Grp(0,0,0); M.__enter__(); (boxes([(-1.5+.125*i,0,.046,.030,.80,.010) for i in range(26)],k['slat'],.004),boxes([(-1.5+.5*i,0,.048,.085,.80,.014) for i in range(7)],k['slat'],.006),boxes([(-1.5+.5*i+e*.030,-.36+.08*j,.061,.010,.045,.006) for i in range(7) for e in(-1,1) for j in range(10)],'linen',.002)) if kind=='plain' else (boxes([(-1.5+.25*i,0,.050,.205,.80,.026) for i in range(13)],k['slat'],.010),bolts([(-1.5+.5*i,e*.35,.076) for i in range(7) for e in(-1,1)],k['pin'],.018)); M.__exit__(); boxes([(0,e*.455,0,3.2,.085,.115) for e in(-1,1)],k['rail'],.018); boxes([(0,e*.425,.115,3.2,.026,.012) for e in(-1,1)],k['trim'],.004); bolts([(x+.0,e*.462,.118) for x in(-1.25,-.75,-.25,.25,.75,1.25) for e in(-1,1)],k['pin'],.020); G.__exit__(); G.set(r=(0,0,ANG[d])); return lambda t:M.set((.5*t,0,0))
        a,b=CURVES[row-4]; va,vb=VEC[a],VEC[b]; cx,cy=(va[0]+vb[0])*.5,(va[1]+vb[1])*.5; ta,tb=(math.atan2(va[1]*.5-cy,va[0]*.5-cx),math.atan2(vb[1]*.5-cy,vb[0]*.5-cx)); s=1 if ((tb-ta+PI)%TAU-PI)>0 else -1
        def arc(r0,r1,z0,z1,m,n=96,bev=0.):
            V=[];F=[]
            for i in range(n): c_,s_=C(i*TAU/n),S(i*TAU/n); V+=[(cx+c_*r0,cy+s_*r0,z0),(cx+c_*r0,cy+s_*r0,z1),(cx+c_*r1,cy+s_*r1,z1),(cx+c_*r1,cy+s_*r1,z0)]
            for i in range(n): p,q=4*i,4*((i+1)%n); F+=[(p+1,q+1,q+2,p+2),(p,q,q+1,p+1),(p+2,q+2,q+3,p+3)]
            return mesh(V,F,m,bev,30)
        arc(.06,.94,.0,.05,k['bed']); arc(.07,.12,.05,.058,'shade'); arc(.88,.93,.05,.058,'shade'); arc(.0025,.0875,0,.115,k['rail']); arc(.9125,.9975,0,.115,k['rail']); arc(.062,.088,.115,.127,k['trim']); arc(.912,.938,.115,.127,k['trim']); M=Grp(cx,cy,0); M.__enter__()
        def ray(q,r0,r1,h0,h1,z0,z1,m,bev):                  # one bar from the inside to the outside of the curve
            V=[]
            for r_,hw in((r0,h0),(r1,h1)):
                for e in(-1,1): u=q+e*hw/r_*.5; V+=[(cx+C(u)*r_,cy+S(u)*r_,z) for z in(z0,z1)]
            mesh(V,[(1,3,7,5),(0,1,5,4),(2,6,7,3),(4,5,7,6),(0,2,3,1)],m,bev)
        if kind=='plain':
            for i in range(64): ray(ta+i*TAU/64,.10,.90,.006,.030,.046,.056,k['slat'],.002)
            for i in range(8):
                q=ta+i*TAU/8; ray(q,.10,.90,.022,.085,.048,.062,k['slat'],.004); boxes([(cx+C(q)*r_-e*S(q)*.030*(.3+.7*r_),cy+S(q)*r_+e*C(q)*.030*(.3+.7*r_),.061,.045,.010,.006,q) for e in(-1,1) for r_ in np.linspace(.16,.86,9)],'linen',.002)
        else:
            for i in range(16):
                q=ta+i*TAU/16; ray(q,.10,.90,.030,.290,.050,.076,k['slat'],.008)
                if i%2==0: bolts([(cx+C(q)*r_,cy+S(q)*r_,.076) for r_ in(.18,.85)],k['pin'],.018)
        M.__exit__(); return lambda t:M.set(r=(0,0,s*t*PI/4))
    return f
rows('belt',12,16,1.25,1.25,crop='tile')(belt('plain')); rows('belt-marble',12,16,1.25,1.25,crop='tile')(belt('marble'))
def splitter(kind):
    k=KIND[kind]
    def f(row):
        G=Grp(0,0,0); G.__enter__(); fr,top=('oak','copperp') if kind=='plain' else('wiron','gold')          # modelled for a belt that runs north: two lanes side by side
        boxes([(x,0,.0,.12,.52,.50) for x in(-.95,.95)]+[(0,0,.0,.10,.30,.50)],fr,.02); n=14; V=[]
        for x in(-1.02,1.02):
            for i in range(n): a=PI*i/(n-1); V.append((x,C(a)*.30,.44+S(a)*.17))
        o=mesh(V,[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[tuple(range(n)),tuple(range(n,2*n))],top if kind=='plain' else 'emint',.0,40); [tube([(x,C(a)*.31,.44+S(a)*.18) for a in np.linspace(0,PI,11)],.022,'brass',6) for x in(-.98,-.34,.34,.98)]; bolts([(x,e*.29,.50) for x in(-.8,-.52,.52,.8) for e in(-1,1)],'brass',.022,(0,0,1)); boxes([(x,e*.27,.36,.78,.02,.10) for x in(-.48,.48) for e in(-1,1)],'leather',.004)
        G.__exit__(); G.set(r=(0,0,(0,-PI/2,PI,PI/2)[row]))
        # The roof spans the grid. The round gear and shaft turn about their own axis.
        with rigid():
            with Grp(0,0,.62) as W: gear((0,0,.64),.20,12,.05,'brass' if kind=='plain' else 'gold',(0,0,1),4)
            cyl(0,0,.58,.05,.14,'iron',14)
        return lambda t:W.set(r=(0,0,-t*TAU/4*2))
    return f
rows('splitter',4,16,3,3,0,shadow=True,long=True)(splitter('plain')); rows('splitter-marble',4,16,3,3,0,shadow=True,long=True)(splitter('marble'))
def chute(kind):
    def f(row):
        out,d=divmod(row,4); G=Grp(0,0,0); G.__enter__(); fr,rf,tr=('oak','dark','copperp') if kind=='plain' else('wiron','emint','gold'); s=1. if not out else -1.          # the belt runs north. going in: the hood stands on the north half and opens to the south
        boxes([(e*.46,s*.22,.0,.11,.56,.44) for e in(-1,1)]+[(0,s*.47,.0,.84,.08,.44)],fr,.02); boxes([(0,s*.24,.0,.80,.44,.012)],'hole',.0); boxes([(0,s*.16,.01,.80,.30,.02,0,-s*.55)],'shade',.0); planks(0,s*.22,.45,1.06,.62,.055,4,rf); boxes([(0,s*(-.10),.41,1.08,.07,.10)],tr,.016); bolts([(e*.44,s*(-.135),.46) for e in(-1,1)],'brass',.026,(0,-s,0)); boxes([(e*.30,s*.22,.505,.05,.56,.018) for e in(-1,1)],'iron',.005); bolts([(e*.30,s*y,.523) for e in(-1,1) for y in(.02,.42)],'brass',.02); ring((0,s*.10,.515),.055,.014,'iron',(0,0,1),18,6); boxes([((i-2)*.155,s*(-.075),.20,.14,.014,.23) for i in range(5)],'canvas' if kind=='plain' else 'linen',.003); G.__exit__(); G.set(r=(0,0,(0,-PI/2,PI,PI/2)[d])); return None
    return f
rows('chute',8,1,3,3,0,shadow=True)(chute('plain')); rows('chute-marble',8,1,3,3,0,shadow=True)(chute('marble'))
# ---- arms: drawn from straight above, pointing up. row 0 upper arm, 1 open hand, 2 closed hand
def arm(kind):
    c=dict(tongs=('oak','copperp','brass'),ladle=('oak','iron','copperp'),quick=('ered','steel','gold'))[kind]
    def f(row):
        K.root.scale=(1,1,1); K.rest={K.root:Matrix()}; w,h=.8,(1.30 if row==0 else 1.55); lo,hi=-h/2+.14,h/2-.14
        # The flat camera looks along -Z. Factorio holds items at the top of
        # the open and closed sprites and joins the elbow at the bottom.
        if row: K.root.rotation_euler.z=PI
        if row==0:
            if kind=='ladle': [tube([(e*.12,lo,.14),(e*.055,hi,.14)],.030,'oak',8) for e in(-1,1)]; [tube([(-.11+.02*i,lo+.17*i,.15),(.10-.012*i,lo+.17*i+.16,.15)],.014,'iron',6) for i in range(6)]; boxes([(0,lo+.02,.05,.36,.16,.16)],'iron',.03)
            else: boxes([(0,0,.08,.135,hi-lo,.10)],c[0],.03); boxes([(0,0,.18,.045,hi-lo-.25,.02)],c[2],.006)
            if kind=='quick': tube([(.115+.045*C(a),lo+.22+a*.0125,.17+.045*S(a)) for a in np.linspace(0,TAU*8,130)],.012,'steel',5,False)
            [lathe([(0,0),(.115,0),(.115,.10),(.085,.13),(0,.13)],c[1],(0,y,.10),24) for y in(lo,hi)]; bolts([(0,lo,.24),(0,hi,.24)],c[2],.05); boxes([(0,y,.075,.165,.045,.115) for y in(lo+.26,hi-.26)],c[2],.01)
        elif kind=='ladle':                                    # a deep copper bowl on a hooked handle. empty: the whole bowl. full: only the rim, so the food shows inside
            lathe([(0,0),(.10,0),(.10,.10),(0,.12)],c[1],(0,lo,.08),24); bolts([(0,lo,.20)],c[2],.045); tube([(0,lo,.12),(0,lo+.35,.12),(0,lo+.70,.13),(0,hi-.44,.16),(0,hi-.34,.17)],[.050,.042,.034,.030,.030],'iron',10); boxes([(0,lo+.30,.07,.12,.22,.11)],'linen',.03); lathe([(0,0),(.055,0),(.055,.12),(0,.14)],'brass',(0,hi-.40,.10),18)
            by=hi-.065; [tube([(0,hi-.38,.17),(e*.12,hi-.36,.17),(e*.185,by+.02,.15)],[.026,.022,.020],'iron',8) for e in(-1,1)]; [lathe([(0,0),(.035,0),(.035,.05),(0,.06)],'brass',(e*.19,by,.15),12,(e,0,0)) for e in(-1,1)]
            if row==1: lathe([(0,-.10),(.08,-.095),(.135,-.05),(.165,.03),(.172,.08),(.158,.08),(.125,-.03),(.07,-.075),(0,-.08)],'copperp',(0,by,.10),40)
            else: lathe([(.135,.05),(.165,.03),(.176,.08),(.158,.09),(.135,.05)],'copperp',(0,by,.10),40); lathe([(.10,-.02),(.15,0),(.168,.07),(.145,.05)],'copperp',(0,by,.10),24,arc=(-2.4,-.74))
        else:
            op=.17 if row==1 else .055; lathe([(0,0),(.10,0),(.10,.10),(0,.12)],c[1],(0,lo,.08),24); bolts([(0,lo,.20)],c[2],.045); boxes([(0,lo+.27,.08,.10,.50,.09)],c[0],.025); boxes([(0,lo+.30,.07,.135,.16,.115)],'linen' if kind!='quick' else 'gold',.03); lathe([(0,0),(.075,0),(.075,.10),(0,.12)],c[2],(0,lo+.58,.08),20)
            for e in(-1,1):
                m='pale' if kind=='tongs' else 'steel'; tube([(0,lo+.56,.13),(e*(op+.05),lo+.80,.13),(e*(op+.035),lo+1.05,.13),(e*op*.72,hi-.06,.12)],[.042,.045,.045,.040],m,9); blob((e*op*.72,hi-.02,.12),(.055,.10,.045),'copperp' if kind!='quick' else 'steel',.0,1,3)
        return None
    return f
for q in('tongs','ladle','quick'): rows('arm-'+q,3,1,.8,1.6,0,flat=True)(arm(q))
def armbase(row):
    m=('oak','oak','ered')[row]; lathe([(0,0),(.40,0),(.40,.07),(.33,.12),(.30,.24),(0,.24)],m,(0,0,0),40,(0,0,1),.01); gear((0,0,.13),.355,22,.05,'iron',(0,0,1),0); lathe([(0,0),(.22,0),(.22,.05),(.15,.11),(0,.12)],('copperp','iron','steel')[row],(0,0,.24),32); bolts(around(4,.355,0,0,.10,.78),'brass',.03)
    if row==1: boxes([(0,-.26,.10,.24,.16,.18)],'iron',.03)
    if row==2: lathe([(0,0),(.09,0),(.10,.02),(.09,.05),(0,.05)],'copperp',(.36,0,.18),20,(1,0,0))
    return None
rows('arm-base',3,1,2,2,0,shadow=True)(armbase)
# ---- pipes: tube 36 px, collar 48 px, middle at z=.10 so it sits in the middle of its tile
PR,PZ=.275,.10
# Lay only the centreline out in grid coordinates. Stretching a finished pipe would
# also stretch the horizontal pipe's cross section and the hubs at the junctions.
def route(p): x,y,z=p; return x,y*SY,z
def tubeb(P,m='copperp',r=PR): return tube([route(p) for p in P],r,m,32)
def collar(d,at=.5,r=PR,m='brass'): x,y=VEC[d]; lathe([(r*.98,-.055),(r+.055,-.05),(r+.095,-.025),(r+.095,.025),(r+.055,.05),(r*.98,.055)],m,route((x*at,y*at,PZ)),36,(x,y,0))
SETS=['','N','NS','EW','NE','NW','SE','SW','NEW','SEW','NSE','NSW','NESW','S','E','W']            # which sides are joined; the names are in PIPES
PIPES=['straight_vertical_single','ending_up','straight_vertical','straight_horizontal','corner_up_right','corner_up_left','corner_down_right','corner_down_left','t_up','t_down','t_right','t_left','cross','ending_down','ending_right','ending_left','straight_vertical_window','straight_horizontal_window']
def pipe(row):
    with rigid(): _pipe(row)
def _pipe(row):
    win=row>15; s=SETS[row] if not win else ('NS','EW')[row-16]
    if len(s)==2 and s not in('NS','EW'):
        (ax,ay),(bx,by)=VEC[s[0]],VEC[s[1]]; tubeb([(ax*.52,ay*.52,PZ),(ax*.40,ay*.40,PZ),(ax*.25+bx*.02,ay*.25+by*.02,PZ),(ax*.10+bx*.10,ay*.10+by*.10,PZ),(bx*.25+ax*.02,by*.25+ay*.02,PZ),(bx*.40,by*.40,PZ),(bx*.52,by*.52,PZ)]); [ring(route((d[0]*.30,d[1]*.30,PZ)),PR+.005,.022,'copper',(d[0],d[1],0),32,8) for d in((ax,ay),(bx,by))]
    else:
        for d in s: x,y=VEC[d]; tubeb([(0,0,PZ),(x*.25,y*.25,PZ),(x*.52,y*.52,PZ)])
        if s in('NS','EW'):
            d=(0,1,0) if s=='NS' else(1,0,0)
            if win: lathe([(PR+.004,-.20),(PR+.03,-.19),(PR+.03,.19),(PR+.004,.20)],'brass',(0,0,PZ),36,d)
            else: ring((0,0,PZ),PR+.004,.024,'copper',d,32,8)
        else:
            blob((0,0,PZ),PR+.055,'copperp',0,1,4)
            if len(s)>2 or not s: lathe([(0,0),(.15,0),(.15,.05),(.11,.08),(0,.09)],'brass',(0,0,PZ+PR+.02),28); bolts(around(6,.11,0,0,PZ+PR+.08),'copper',.018)
            if len(s)==1: x,y=VEC[s]; lathe([(0,.0),(PR+.06,0),(PR+.07,.05),(PR*.7,.14),(0,.17)],'brass',(-x*.10,-y*.10,PZ),32,(-x,-y,0))
    [collar(d) for d in s]; return None
rows('pipe',18,1,2,2,0,shadow=True)(pipe)
def socket(row):
    with rigid(): _socket(row)
def _socket(row,reach=.98):
    """On the neighbour tile, NESW. Rows 0–3 fixed, 4–7 capped, 8–11 capped through paving."""
    lid,d=divmod(row,4); x,y=VEC['NESW'[d]]; a=lambda q:(-x*q,-y*q,PZ)
    if not lid: tubeb([a(.5),a(.7),a(reach)]); lathe([(PR*.98,-.055),(PR+.095,-.03),(PR+.095,.03),(PR*.98,.055)],'brass',route(a(.53)),36,(x,y,0)); lathe([(0,0),(PR+.11,0),(PR+.11,.05),(PR*.98,.07)],'iron',route(a(reach)),32,(x,y,0)); bolts([(-x*(reach-.05)+(-y)*C(q)*(PR+.06),-y*reach*SY+y*.05+x*C(q)*(PR+.06),PZ+S(q)*(PR+.06)) for q in np.arange(6)*TAU/6+.3],'brass',.022,(x,y,0))
    else:
        # A blind flange carries its own neck. A recessed foundation can hide
        # all of the fixed stub. The longer neck clears it without moving the
        # shared joint, which is still exactly half a tile from either centre.
        axis=(x,y,0)
        end=.5-((.38,.25,.32,.25)[d] if lid==2 else .095)
        tubeb([a(.54),a(end)],'copperp')
        lathe([(.268,-.045),(.31,-.04),(.345,-.018),(.345,.025),(.30,.045),(.268,.05)],
              'iron',route(a(.50)),40,axis)
        blind_flange(route(a(end)),axis)
    return None
rows('socket',12,1,3,3,0,shadow=True)(socket)
def blind_flange(p,axis):
    # Closed back, bevelled brass lip, dark seating ring and copper dome.
    x,y,z=axis
    def point(h,u=0,v=0):
        if z: return p[0]+u,p[1]+v,p[2]+h
        return p[0]+x*h-y*u,p[1]+y*h+x*u,p[2]+v
    lathe([(0,-.055),(.285,-.055),(.34,-.045),(.365,-.018),(.365,.027),
           (.337,.055),(.263,.055),(.25,.041),(0,.041)],'brass',p,48,axis)
    ring(point(.047),.245,.017,'iron',axis,40,8)
    lathe([(0,.035),(.24,.035),(.225,.063),(.16,.089),(.09,.10),(0,.10)],'copper',p,40,axis)
    bolts([point(.052,C(t)*.30,S(t)*.30) for t in np.arange(8)*TAU/8+PI/8],'iron',.027,axis)
    bolts([point(.095)],'brass',.071,axis)

@rows('socket-riser',4,1,6,6,0,shadow=True)
def riser(row):
    # Removable upright ends for north ports under an overhang. Bend up
    # behind the building, keeping the connection itself at pipe height.
    h=(1.10,2.13,2.95,1.54)[row]
    with rigid():
        tubeb([(0,-.54,PZ),(0,-.40,PZ),(0,-.25,.15),(0,-.15,.28),
               (0,-.12,.48),(0,-.12,h)],'copperp')
        ring(route((0,-.12,h-.09)),PR,.029,'iron')
        blind_flange(route((0,-.12,h)),(0,0,1))
def inset_socket(row):
    # The mixer, cake platform and other inset bases sit further inside their tile.
    # Extend the copper tube itself, keeping its flange on the same tile boundary.
    if row<4:
        with rigid(): _socket(row,1.36)
        return
    # Curve the corner inlets under the round cake table in both rotations.
    with rigid():
        d=row%4; x,y=VEC['NESW'[d]]; sign=1 if row<8 else -1
        def at(t,shift): return (-x*t+sign*y*shift,-y*t-sign*x*shift,PZ)
        tubeb([at(.50,0),at(.74,0),at(.90,.045),at(1.08,.18),at(1.30,.46),at(1.48,.68),at(1.65,.76),at(1.83,.76)])
        lathe([(PR*.98,-.055),(PR+.095,-.03),(PR+.095,.03),(PR*.98,.055)],'brass',route(at(.53,0)),36,(x,y,0))
        ring(route(at(.76,0)),PR+.008,.019,'brass',(x,y,0),32,6)
rows('socket-inset',12,1,5,5,0,shadow=True)(inset_socket)
def cellarpipe(row):
    with rigid(): _cellarpipe(row)
def _cellarpipe(row):
    x,y=VEC['NESW'[row]]; tubeb([(x*.52,y*.52,PZ),(x*.35,y*.35,PZ),(x*.18,y*.18,PZ+.01),(x*.04,y*.04,PZ-.03),(-x*.03,-y*.03,-.045)]) ; collar('NESW'[row]); lathe([(0,.012),(.30,.012)],'hole',(-x*.06,-y*.06*SY,0),36); lathe([(.30,0),(.30,.10),(.34,.13),(.42,.13),(.45,.09),(.45,0)],'iron',(-x*.06,-y*.06*SY,0),44); bolts([(-x*.06+C(a)*.385,-y*.06*SY+S(a)*.385,.13) for a in np.arange(8)*TAU/8+PI/8],'brass',.026); return None
rows('cellar-pipe',4,1,2,2,0,shadow=True)(cellarpipe)
# ---- storage, line, light: modelled like the machines
@machine(4,5,.55)
def copper_vat():
    flags(2.5,2.5,n=5); [tube([(sx*.72,sy*.62,.40),(sx*.82,sy*.72,.05)],.075,'iron',8) for sx in(-1,1) for sy in(-1,1)]; lathe([(0,.24),(.80,.24),(1.08,.40),(1.14,.62),(1.14,1.22),(1.08,1.36),(.72,1.58),(.30,1.68),(0,1.70)],'copper',(0,0,0),72); [ring((0,0,z),q,.042,'brass',n=72,k=8,sq=1.4) for z,q in((.50,1.125),(.93,1.15),(1.32,1.115))]; [bolts([(C(a)*(q+.03),S(a)*(q+.03),z) for a in np.linspace(-PI,0,17)],'copperp',.026,(0,-1,.2)) for z,q in((.50,1.125),(.93,1.15),(1.32,1.115))]
    lathe([(0,0),(.34,0),(.36,.05),(.32,.10),(0,.15)],'copperp',(-.10,.05,1.66),36); tube([(-.24,.05,1.78),(-.10,.05,1.90),(.04,.05,1.78)],.028,'iron',8); boxes([(.24,.05,1.70,.14,.12,.06)],'brass',.01); lathe([(0,0),(.07,0),(.07,.62),(0,.62)],'glass',(0,-1.22,.60),18); cyl(0,-1.22,.60,.052,.40,'creamy',14); [lathe([(0,0),(.10,0),(.10,.06),(0,.06)],'brass',(0,-1.22,z),18) for z in(.55,1.20)]; blob((0,-1.22,1.0),(.05,.05,.03),'ered',0,1,2)
    # The corner risers join the fluid sockets to the underside of the vessel.
    # They sit on the same tile centres in either orientation of the tank.
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*.96,sy*.96*SY
            tube([(sx*.58,sy*.76,.39),(sx*.78,sy*1.1,.23),(x,y,.16)],.175,'copperp',20)
            cyl(x,y,.055,.21,.21,'iron',24)
            cyl(x,y,.255,.18,.04,'brass',24)
            bolts(around(5,.14,x,y,.295),'iron',.018)
    # Four straps over the head and a bolted inspection cover.
    for i in range(4):
        a=PI/4+i*PI/2
        tube([(r*C(a),r*S(a),z) for r,z in ((.22,1.69),(.32,1.68),(.72,1.582),(1.08,1.366),(1.116,1.315))],.016,'brass',10,False)
    ring((-.10,.05,1.683),.36,.020,'brass',n=48,k=8)
    bolts(around(10,.334,-.10,.05,1.735,.16),'iron',.018)
    # Both ladder rails and the rungs follow the same incline, outside the shell.
    def ladder(u,z):
        r=1.38-.105*z
        return (r*.80-u*.60,r*.60+u*.80,z)
    for u in (-.13,.13):
        tube([ladder(u,.06),ladder(u,1.57)],.021,'iron',8)
        for z in (.50,1.32):
            x,y,_=ladder(u,z)
            tube([(x,y,z),(x-.19,y-.1425,z)],.022,'iron',8)
    for z in (.30,.54,.78,1.02,1.26,1.50):
        tube([ladder(-.13,z),ladder(.13,z)],.018,'iron',8)
    return None
@machine(3,4,1.0)
def line_post():
    [boxes([(x,y,0,.17,.15,.12,z)],'stone',.03) for x,y,z in((-.17,-.10,.2),(.16,-.13,-.3),(.03,.17,.8),(-.05,-.21,.1))]; boxes([(0,0,.0,.17,.17,2.15)],'oak',.03); boxes([(0,0,1.86,.95,.12,.11)],'oak',.02); [boxes([(e*.22,0,1.62,.055,.07,.42,0,0,-e*.80)],'iron',.01) for e in(-1,1)]; boxes([(0,0,1.80,.205,.205,.05),(0,0,.55,.205,.205,.05)],'iron',.01); lathe([(0,0),(.12,0),(.09,.10),(0,.14)],'copperp',(0,0,2.14),16)
    for e in(-1,1): lathe([(0,-.045),(.13,-.045),(.095,0),(.13,.045),(0,.045)],'copperp',(e*.38,0,2.06),24,(0,1,0)); boxes([(e*.38,0,1.95,.05,.12,.12)],'iron',.008); bolts([(e*.38,-.055,2.06)],'brass',.032,(0,-1,0))
    return None
@machine(3,4,.8)
def lantern():
    [boxes([(x,y,0,.15,.13,.10,z)],'stone',.03) for x,y,z in((-.13,-.06,.2),(.13,-.09,-.3),(.02,.13,.8))]; tube([(0,0,0),(0,0,1.35),(.02,0,1.52),(.14,0,1.60),(.26,0,1.52)],[.045,.04,.035,.030,.022],'iron',10); lathe([(0,0),(.10,0),(.06,.10),(0,.10)],'copper',(0,0,.06),16); ring((.26,0,1.46),.05,.014,'iron',(0,1,0),16,6); lathe([(0,0),(.04,.0),(.08,-.07),(.15,-.13),(.15,-.16),(0,-.16)],'copperp',(.26,0,1.42),24); lathe([(.14,0),(.23,.08),(.26,.22),(.22,.36),(.13,.42)],'glass',(.26,0,.84),28); lathe([(0,0),(.24,0),(.25,.05),(.17,.10),(0,.10)],'copperp',(.26,0,.75),28); lathe([(.24,.03),(.27,.05),(.24,.07)],'brass',(.26,0,.75),28); blob((.26,0,1.03),(.115,.115,.17),'lampg',0,1,3); [tube([(.26+C(a)*.23,S(a)*.23,.84),(.26+C(a)*.285,S(a)*.285,1.05),(.26+C(a)*.16,S(a)*.16,1.27)],.013,'iron',5) for a in np.arange(5)*TAU/5+.6]; return None
@machine(3,3.6,.6)
def pantry_cupboard():
    boxes([(sx*.36,sy*.25,0,.10,.10,.10) for sx in(-1,1) for sy in(-1,1)],'oak',.02); boxes([(0,0,.08,.88,.64,.98)],'oak',.03); boxes([(0,0,1.05,1.0,.76,.07)],'oak',.025); boxes([(0,0,1.10,.90,.66,.03)],'pale',.01); boxes([(e*.215,-.335,.15,.40,.04,.84) for e in(-1,1)],'cream',.015); boxes([(e*.215,-.358,.50,.27,.012,.40) for e in(-1,1)],'hole',.0); boxes([(e*.215,-.360,.21,.27,.012,.20) for e in(-1,1)],'pale',.004); [tube([(e*.215-.135+.054*i,-.368,.50),(e*.215-.135+.054*i,-.368,.90)],.005,'iron',4,False) for e in(-1,1) for i in range(6)]; [tube([(e*.215-.135,-.368,.50+.08*i),(e*.215+.135,-.368,.50+.08*i)],.005,'iron',4,False) for e in(-1,1) for i in range(6)]; bolts([(e*.045,-.37,.44) for e in(-1,1)],'brass',.030,(0,-1,0)); [lathe([(0,0),(.075,0),(.085,.02),(.085,.13),(.06,.16),(0,.16)],m,(x,-.02,1.13),18) for x,m in((-.28,'jam'),(-.06,'caramel'),(.16,'creamy'))]; [lathe([(0,0),(.072,0),(.072,.035),(0,.045)],m,(x,-.02,1.28),18) for x,m in((-.28,'ecream'),(-.06,'ered'),(.16,'copperp'))]; loaf((.32,.0,1.13),.12,True,2,3); return None
# ================================================================= the Grand Banquet
def chair(x,y,a,m,s=1.):
    with rigid(y): _chair(x,y,a,m,s)
def _chair(x,y,a,m,s):
    g=Grp(x,y,0); g.__enter__(); [boxes([(x+sx*.15*s,y+sy*.14*s,.06,.05,.05,.40)],m,.008) for sx in(-1,1) for sy in(-1,1)]; boxes([(x,y,.44,.40*s,.38*s,.05)],m,.02); boxes([(x,y,.485,.32*s,.30*s,.035)],'cred' if (int(abs(x*7+y*3))%3) else 'linen',.015); boxes([(x+e*.165*s,y-.17*s,.46,.05,.05,.52) for e in(-1,1)]+[(x,y-.17*s,.86,.38*s,.045,.10),(x,y-.17*s,.66,.30*s,.035,.06)],m,.012); g.__exit__(); g.set(r=(0,0,a))
def clothtable(x,y,w,d,h=.66,seed=0):
    n=150; per=2*(w+d); V=[]; 
    def edge(s,o):
        s=s%per; r=.10
        if s<w: return (x-w/2+s,y-d/2-o)
        if s<w+d: return (x+w/2+o,y-d/2+s-w)
        if s<2*w+d: return (x+w/2-(s-w-d),y+d/2+o)
        return (x-w/2-o,y+d/2-(s-2*w-d))
    for z,o,k in((h,0,0),(h-.03,.03,0),(h-.28,.05,.6),(.10,.07,1.)):
        for i in range(n): s=i*per/n; f=.030*k*S(s*7+seed)+.018*k*S(s*13.3+2*seed); a=edge(s,o+f); V.append((*a,z))
    mesh(V,[tuple(range(n))]+[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(3) for i in range(n)],'linen',0,50); boxes([(x,y,h,w*(.34 if d>w else 1.),d*(.34 if w>=d else 1.),.008)],'cred',.002); # Woven border to either side of the runner.
    for e in (-1,1):
        if d>w: boxes([(x+e*w*.14,y,h+.008,.016,d,.003)],'cream2',.001)
        else: boxes([(x,y+e*d*.14,h+.008,w,.016,.003)],'cream2',.001)
def setting(x,y,z,angle=0,s=.17):
    with rigid(y):
        with Grp(x,y,z) as g:
            plateware((x,y,z),s)
            boxes([(x+e*s*1.25,y,z,.022,s*1.5,.012) for e in (-1,1)],'steel',.004)
        g.set(r=(0,0,angle))
def candle(x,y,z,L):
    with rigid(y): _candle(x,y,z,L)
def _candle(x,y,z,L):
    lathe([(0,0),(.07,0),(.08,.02),(.025,.04),(.02,.16),(.05,.19),(0,.20)],'gold',(x,y,z),18); cyl(x,y,z+.19,.022,.20,'linen',10); g=Grp(x,y,z+.40); g.__enter__(); blob((x,y,z+.435),(.022,.022,.05),'lampg',0,1,2); g.__exit__(); L.append((g,x*3+y*5))
@machine(10,11.4,.9)
def grand_banquet():
    H=4.32; boxes([(0,0,0,2*H,2*H,.06)],'dark',.02); planks(0,0,.05,2*H-.1,2*H-.1,.05,22,'pale'); boxes([(0,e*(H-.06),.0,2*H,.14,.16) for e in(-1,1)]+[(e*(H-.06),0,.0,.14,2*H,.16) for e in(-1,1)],'oak',.02); boxes([(0,-.95,.10,5.0,5.6,.012)],'cred',.006); boxes([(0,-.95,.112,4.72,5.32,.004)],'cream2',.001)
    # Inset rug. Keep the layers at distinct heights to avoid coplanar flicker.
    boxes([(0,-.95,.116,4.6,5.2,.004)],'cred',.001)
    boxes([(0,-.95,.12,4.52,5.12,.004)],'cream2',.001)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*1.64,-.95+sy*1.87
            boxes([(x,y,.124,.40,.40,.004,PI/4)],'cred',.001)
            boxes([(x,y,.128,.27,.27,.004,PI/4)],'cream2',.001)
            boxes([(x,y,.132,.16,.16,.004,PI/4)],'cred',.001)
    T=[(0,2.35,7.0,1.25),(-3.0,-1.05,1.25,4.4),(3.0,-1.05,1.25,4.4)]; [clothtable(*q,seed=i) for i,q in enumerate(T)]; h=.67
    with rigid(-1.0):
        cyl(0,-1.0,0,.30,.61,'oak',20)
        cyl(0,-1.0,.60,1.21,.06,'oak',72)
        lathe([(0,.665),(1.22,.665),(1.27,.60),(1.30,.30),(1.33,.14)],'linen',(0,-1.0,0),90,wob=.02); [ring((0,-1.0,.672),q,.012,'gold',n=72,k=6) for q in(1.12,1.06)]
    L=[]; r=random.Random(8); WM=['oak','red','blue','cream','pale','green']
    for i,x in enumerate(np.linspace(-3.1,3.1,9)): chair(x+r.uniform(-.05,.05),3.38+(.12 if i in(2,7) else 0),PI+r.uniform(-.12,.12),WM[i%6]); setting(x,2.78,h)
    for i,x in enumerate(np.linspace(-1.9,1.9,6)): chair(x,1.38,r.uniform(-.12,.12),WM[(i*2+1)%6]); setting(x,1.94,h)
    for sx in(-1,1):
        for i,y in enumerate(np.linspace(-2.9,.75,6)): chair(sx*(3.97+(.0 if i!=2 else .06)),y,(PI/2 if sx>0 else -PI/2)+r.uniform(-.1,.1),WM[(i+(sx>0)*2)%6],.92); setting(sx*3.42,y,h,sx*PI/2)
        for i,y in enumerate(np.linspace(-2.7,.5,5)): chair(sx*2.02,y,(-PI/2 if sx>0 else PI/2)+r.uniform(-.15,.15),WM[(i*3+1)%6],.92); setting(sx*2.58,y,h,-sx*PI/2)
    [candle(x,2.35,h,L) for x in(-2.75,-.95,.95,2.75)]; [candle(sx*2.78,y,h,L) for sx in(-1,1) for y in(-2.26,.98)]
    for x,y in((-1.85,2.35),(1.85,2.35),(-3.0,-.68),(3.0,-.68)):
        with rigid(y): lathe([(0,0),(.07,0),(.09,.10),(.06,.17),(.075,.20),(0,.18)],'eblue',(x,y,h),18); bot.bouquet((x,y,h+.175),.176,int(x*7+60))
    P=[(-4.1,4.1),(0,4.1),(4.1,4.1),(-4.1,-4.1),(4.1,-4.1),(-4.1,.2),(4.1,.2)]; posts(P,2.55,.12,'cream',.05); LN=[]
    for x,y in P:
        with rigid(y): blob((x,y,2.68),.09,'gold',0,1,2)
    def garland(a,b,sag,n):
        A,B_=np.array([*P[a],2.5]),np.array([*P[b],2.5]); q=lambda u:A+(B_-A)*u-np.array([0,0,sag*4*u*(1-u)]); tube([tuple(q(u)) for u in np.linspace(0,1,13)],.018,'rope',6); rr=random.Random(a*9+b)
        for k in range(int(n*7)): u=(k+.5)/(n*7); p=q(u); blades([tuple(p+np.array([rr.uniform(-.03,.03),0,-.02])) for _ in range(3)],.14,.05,'leaf',1.6,k+a*31)
        for k in range(1,n):
            u=k/n; p=q(u)
            with rigid(p[1]): g=Grp(*p); g.__enter__(); x,y,z=p; tube([(x,y,z),(x,y,z-.13)],.007,'iron',5,False); lathe([(0,0),(.05,-.02),(.10,-.06),(0,-.06)],'copperp',(x,y,z-.12),16); blob((x,y,z-.25),(.085,.085,.10),'lampg',.0,1,3); lathe([(0,0),(.06,0),(.05,.03),(0,.03)],'copperp',(x,y,z-.37),14); g.__exit__(); LN.append((g,a*1.7+k*1.1))
    garland(0,1,.42,4); garland(1,2,.42,4); garland(0,5,.40,3); garland(2,6,.40,3); garland(5,3,.42,4); garland(6,4,.42,4)
    boxes([(0,-4.05,.05,1.5,.42,.07),(0,-4.32,.0,1.6,.36,.06)],'oak',.02); boxes([(0,-3.75,.124,1.2,1.1,.01)],'cred',.003)
    def at(t):
        for g,o in L: g.set(sc=(1+.10*S(t*TAU*3+o),1,1+.20*S(t*TAU*4+o*2)),r=(.10*S(t*TAU*2+o),0,0))
        for g,o in LN: g.set(r=(.05*S(t*TAU+o),.09*S(t*TAU+o*.7),0))
    return at
