"""Ground boroughs. Local façades face -Y. Dimensions are in metres."""
from atelier import *
import dressing as kit
from collections import Counter

ROOTS='40 • Skyroot | Crown wards'
QUAY='41 • Bridgewater | two banks'
COLLEGE='42 • Observatory hill'
MILLS='43 • Mill lane'
EAST='44 • East gate'
PAVE='45 • Market streets'
DETAILS='46 • Flags & gardens'
catalogue={}
placed=[]
O=at(0,0,0)
def register(name,b,r):
    catalogue[name]=(b.data(name),r)
def window(b,p,a,w,h,style='abbey'):
    d=xy(a)
    s=xy(a+pi/2,w/2)
    b.q(p-s,p+s,p+s+Z*h,p-s+Z*h,style)
    b.box(p-Z*.14,.46,w+.33,.22,'rim',a)
def arch(b,p,a,w,h,stone='chalk',filled=False):
    # Open arcade, including the curved intrados and projecting keystone.
    d=xy(a)
    s=xy(a+pi/2)
    r=w*.45
    for sign in (-1,1):
        foot=p+s*(w*.5*sign)
        b.box(foot,.94,.18*w,h,stone,a)
        for height in [0,h-.3]:b.box(foot+Z*height,1.24,w*.27,.36,'rim',a)
    if filled:b.box(p-d*.035,.085,w*.88,h,'dark',a)
    center=p+Z*h
    for i in range(11):
        t=i*pi/10
        inner=center+s*(cos(t)*r)+Z*sin(t)*r
        outer=center+s*(cos(t)*r)+Z*(r+.48)
        if i:
            for sign in (-1,1):
                off=d*(sign*.36)
                b.q(last+off,inner+off,outer+off,prev+off,stone)
            b.q(last-d*.36,inner-d*.36,inner+d*.36,last+d*.36,'grey')
            b.bar(last+d*.39,inner+d*.39,.22,'rim',.28)
            if filled:b.face((last,inner,center),'dark')
        last=inner;prev=outer
    b.box(center+Z*(r-.17)+d*.48,.36,.51,.62,'rim',a)
def dial(b,p,a,r):
    n=xy(a);side=xy(a+pi/2)
    b.pole(p,p+n*.29,r*1.12,r*1.12,'rim',32)
    b.pole(p+n*.3,p+n*.58,r,r,'brass',32)
    p+=n*.60
    b.pole(p,p+n*.11,r*.9,r*.9,'dark',32)
    p+=n*.15
    for k in range(12):
        v=side*cos(k*pi/6)+Z*sin(k*pi/6)
        b.bar(p+v*.67*r,p+v*.83*r,.095,'brass')
    for t,l in [(1.21,.73),(2.8,.51)]:b.bar(p+n*.16,p+n*.16+(side*cos(t)+Z*sin(t))*r*l,.162,'brass')
def pennant(b,p,a,cloth='wine',length=5):
    b.pole(p,p+Z*length,.105,.073,'brass',7)
    for i in range(9):
        t=i/8
        v=p+Z*length*(.94-.12*t)+xy(a,length*.92*t)+xy(a+pi/2,sin(7*t)*.48,.24*sin(t*10))
        if i:
            b.q(pos-Z*height,v-Z*(length*.41*(1-.7*t)),v,pos,cloth)
            b.bar(pos,v,.077,'brass')
        pos=v;height=length*.41*(1-.7*t)
def tall_house(k):
    b=Mesh()
    w=[8,10,12,9.4,11.6,8.4,10.1,13.4][k]
    d=10+k%3*1.8
    roof=['tile','blue','sea','rust','night','rust','blue','sea'][k]
    wall=['side','side','country','side','ochre','house','side','plaster'][k]
    trim='beam' if k%3 else 'oak'
    b.box((0,0,-5),w+.6,d+.55,5.32,'grey',0,5)
    b.box(O,w,d,5.9,'chalk',0,5)
    for i in range(3):
        arch(b,at((i-1)*w*.315,-d/2-.79,0),-pi/2,w*.31,3.42,'chalk',True)
    b.box((0,-d/2-.68,5.08),w+1.17,2.74,.7,'rim')
    for s in [-1,1]:
        window(b,at(s*(w/2+.02),0,1.08),0 if s>0 else pi,4.1,3.4,'abbey')
    z=5.58
    for level in range([2,3,2,1,3,2,3,2][k]):
        wid=w+.44*level+.5
        depth=d+.6+.41*level
        b.box((0,0,z),wid+.56,depth+.55,.43,trim)
        b.box((0,0,z+.38),wid,depth,5.95,wall)
        if k in (4,7):
            for j in range(4):
                a=j*pi/2
                for u in [-.265,0,.265]:
                    window(b,xy(a,(wid if j%2==0 else depth)*.5+.05,z+1.25)+xy(a+pi/2,u*wid),a,2.26,3.87)
        for s in [-1,1]:
            for u in [-1,1]:b.box((s*wid*.5,u*depth*.5,z),.29,.31,6.41,trim)
        if level==1 or k==3:
            b.box((0,-depth*.5-.65,z),wid*.87,1.74,.32,trim)
            for i in range(12):b.box(((i/11-.5)*wid*.84,-depth*.5-1.43,z+.32),.11,.1,1.12,'oak')
            b.box((0,-depth*.5-1.43,z+1.41),wid*.88,.16,.14,trim)
        z+=6.28
    b.box((0,0,z-.08),wid+.55,depth+.59,.38,trim)
    rot=pi/2 if k in (1,4,6) else 0
    rw,rd=(depth,wid) if rot else (wid,depth)
    rh=rw*(.72 if k%2 else .88)
    gable(b,Z*z,rw,rd,rh,roof,rot,'plaster',trim)
    for s in [-1,1]:
        p=Z*z+xy(rot+pi/2,s*(rd/2+.053))
        b.box(p,.33,.36,rh,trim,rot)
        for i in [-1,1]:
            b.bar(p+xy(rot,i*rw*.43),p+Z*rh*.74,.26,trim)
        b.box(p+Z*rh*.21,rw*.61,.32,.27,trim,rot)
        window(b,p+Z*.49+xy(rot+pi/2,s*.17),rot+s*pi/2,2.1,2.71,'dark')
    if k%2:
        for i in [-1,1]:
            p=Z*(z+rh*.25)+xy(rot,rw*.308)+xy(rot+pi/2,i*rd*.21)
            b.box(p,2.34,2.55,rh*.32,'plaster',rot)
            window(b,p+Z*.52+xy(rot,1.19),rot,1.12,1.55,'dark')
            gable(b,p+Z*rh*.32,2.68,2.73,2.25,roof,rot+pi/2)
    b.box((w*.24,d*.28,z),1.2,1.4,rh*.92,'chalk',0,4)
    b.box((w*.24,d*.28,z+rh*.91),1.56,1.8,.49,'grey')
    if k in (2,5,6):
        tower(b,at(-w*.49,-d*.32,3.25),1.87,z*.87,roof)
    register('Arcade house %02d'%k,b,max(d,w)*.65+1)
def campanile():
    b=Mesh()
    b.box((0,0,-8),14,14,12,'grey',0,4)
    b.box(O,11.4,11.4,43.6,'chalk',0,6)
    for z,w in [(1,13.9),(5,13.2),(17.3,12.5),(29.6,12.5),(32.5,14),(43,15.3),(54,15.5),(55,15)]:
        b.box((0,0,z),w,w,.84,'rim',0,4.8)
    for i in range(4):
        a=i*pi/2
        d=xy(a);s=xy(a+pi/2)
        b.box(d*5.46+s*5.46,1.12,1.12,43.35,'grey',a,4)
        for z in (7,19):window(b,d*5.73+Z*z,a,5.24,8.35)
        dial(b,d*5.74+Z*38,a,3.92)
        for j in [-1,1]:arch(b,d*6.36+s*j*3.15+Z*43.5,a,6.3,7.66)
        b.box(d*6.2+s*6.2+Z*43,1.63,1.63,13,'chalk',a,3)
        spire(b,d*6.2+s*6.2+Z*55.6,1.5,9.4,'night')
        b.box(d*6.06+s*4.12+Z*25,.34,1.36,5.8,'wine',a)
    b.pole((0,0,47),(0,0,51.4),2.56,.86,'brass',14)
    b.bar((-6,0,51),(6,0,51),.85,'oak')
    spire(b,Z*55.6,9.75,22.6,'night',8)
    pennant(b,Z*78.4,.21,'wine',6.2)
    register('Bell tower of Hours',b,10)
def dome():
    b=Mesh()
    b.pole(-Z*11,Z*6,17.7,17.7,'grey',24,6)
    b.pole(Z*5,Z*27,14.9,14.9,'chalk',24,6)
    b.pole(Z*27,Z*37,11.6,11.6,'chalk',24,6)
    for z,r in [(5,18.2),(8,15.6),(19,15.7),(26,16.4),(27.2,16.1),(36,12.7),(37,13.4)]:
        b.pole(Z*z,Z*(z+.76),r,r+.19,'rim',24,6)
    for i in range(12):
        a=tau*(i+.25)/12
        d=xy(a)
        window(b,d*14.94+Z*9,a,4.68,8.59)
        window(b,d*11.64+Z*28.58,a,3.7,6.18)
        b.pole(d*16.5+Z*5,d*16.5+Z*22,1.14,.83,'rim',8,5)
        b.bar(d*16.52+Z*21,d*13.48+Z*26,1.59,'rim',2.23)
        if i%3==0:
            tower(b,d*16.79-Z*5,3.15,27,'sea')
        for j in range(10):
            t=j*pi/18
            p=d*(13.1*cos(t))+Z*(37.7+sin(t)*13.68)
            if j:b.bar(q,p,.214,'brass')
            q=p
    b.tube([Z*(37.7+13.5*sin(j*pi/24)) for j in range(13)],[13*cos(j*pi/24)+.02 for j in range(13)],'copper',32,7)
    b.pole(Z*49,Z*55,2.47,2.47,'chalk',12,4)
    spire(b,Z*55,2.7,6.54,'copper')
    for i in range(3):
        u=xy(i*pi/3)
        for j in range(25):
            p=Z*62+(3.61*u*cos(tau*j/24)+Z*3.61*sin(tau*j/24))
            if j:b.bar(q,p,.18,'brass')
            q=p
    register('Meridian observatory',b,21)
def guildhall():
    b=Mesh()
    b.box((0,0,-6),32,15,12.3,'grey',0,5)
    b.box((0,0,.3),31,16,20.6,'chalk',0,6)
    for i in range(6):
        x=(i-2.5)*5.1
        arch(b,at(x,-10.22,.12),-pi/2,5.1,5.57)
        for side in (-1,1):
            window(b,at(side*15.54,x*.448,10),0 if side>0 else pi,1.75,8.67)
            if i%2==0:window(b,at(side*15.54,x*.448,1.4),0 if side>0 else pi,1.74,5.9)
        window(b,at(x,-8.04,10),-pi/2,3.37,8.5)
        window(b,at(x,8.04,10),pi/2,3.37,8.5)
        b.box((x-2.36,-8.47,8.27),.69,.86,12.7,'rim')
        b.box((x,-10,.1),4.92,4.6,.61,'path')
        b.box((x,-8.26,1),2.85,.64,5.2,'oak')
        b.box((x,-8.64,5.8),3.02,.26,.46,'brass')
    b.box((0,-9.08,8.14),32,4.16,1.28,'rim',0,5)
    b.box((0,0,20.35),32.25,16.8,1.08,'rim',0,5)
    gable(b,Z*21,16.7,32,11.3,'rust',pi/2,'ochre','oak')
    for x in [-10,0,10]:
        p=at(x,-6.21,20.65)
        b.box(p,5.83,5.6,7,'plaster')
        gable(b,p+Z*6.95,6,5.84,5.8,'rust')
        window(b,p-EY*2.86+Z*.45,-pi/2,3.58,5.42)
    for s in [-1,1]:
        dial(b,at(s*16.16,0,24.2),0 if s==1 else pi,2.17)
        for j in [-1,1]:
            b.box((s*15.58,j*7.8,-5.23),1.7,1.71,27.7,'rim',0,4)
            spire(b,at(s*15.58,j*7.8,22.4),1.6,7.25,'blue')
    tower(b,at(14.54,-5.67,-5.7),3.28,33,'night')
    register('Wool exchange',b,19)
def gate():
    b=Mesh()
    for i in (-1,1):
        p=at(9.7*i,0,-8)
        tower(b,p,4.85,34,'blue')
        b.box((i*9.72,-4.96,10),1.95,.25,10,'wine')
        pennant(b,p+Z*57,.32,'wine',5.6)
    for y in [-3.4,3.4]:arch(b,at(0,y,-2.55),-pi/2,13.83,11.42)
    b.box((0,0,14.96),16.47,8.26,6.1,'side')
    b.box((0,0,14.64),17.24,8.98,.68,'rim')
    gable(b,Z*21,8.56,16.86,7.24,'night',pi/2)
    dial(b,at(0,-4.18,18),-pi/2,1.8)
    register('East tollgate',b,15)
def mill():
    global WINDMILL_SAILS
    b=Mesh()
    b.pole(-Z*6,Z*17,5.2,3.42,'chalk',12,5)
    for z in [0,10.2,17]:b.pole(Z*z,Z*(z+.56),4.56,4.56,'oak',12)
    spire(b,Z*17.4,4.72,8.55,'rust',12)
    for i in range(4):
        t=i*pi/2+.58
        window(b,xy(t,4.26,4.38),t,1.41,3.22)
    # Build sails in local YZ plane around hub (0,0,0) with axle along local +X
    # pointing outward so UE Roll (Rotation.X) spins them cleanly without gimbal lock.
    sails=Mesh()
    sails.pole(at(-3.8,0,0),at(1.0,0,0),.72,.81,'oak')
    for i in range(4):
        t=i*pi/2+.58
        d=at(0,cos(t),sin(t));s=at(0,-sin(t),cos(t))
        sails.bar(V(),d*11.72,.39,'oak')
        sails.q(d*2,d*11.51,d*11.51+s*2.36,d*2+s*1.63,'linen')
        for j in range(6):sails.bar(d*(j*1.85+2),d*(j*1.85+2)+s*(1.68+j*.14),.13,'beam')
    WINDMILL_SAILS=sails.data('Windmill sails')
    register('Windmill',b,10)
def library():
    mat('wine',None,(.37,.024,.028))
    mat('linen','plaster.webp',(1.16,1.06,.84))
    mat('ochre','plaster.webp',(.94,.61,.34))
    mat('night','blue.webp',(.26,.36,.58))
    mat('copper','blue.webp',(.57,1.32,.89))
    for k in range(8):tall_house(k)
    campanile();dome();guildhall();gate();mill()
BELL='Bell tower of Hours'
OBS='Meridian observatory'
HALL='Wool exchange'
GATE='East tollgate'
MILL='Windmill'
def road(x):
    return -188-.22*x+33*sin(x*.013)
def angle(x):
    return atan(-.22+.429*cos(x*.013))
def position(x,lateral):
    return at(x,road(x),0)+xy(angle(x)+pi/2,lateral)
def occupies_forest(x,y):
    return (abs(y-road(x))<100 and 100<x<1420) or (hypot(x-945,y+216)<125) or hypot(x,y)<370
def site(kind,g,x,y,a=0,s=1,mandatory=False):
    if type(kind)==int:kind='Arcade house %02d'%kind
    data,r=catalogue[kind]
    r*=s
    if not mandatory:
        if abs(x-river(y))<r+59:return
        if any(hypot(x-u,y-v)<r+other+.82 for u,v,other,_ in placed):return
    p=at(x,y,grassland(x,y)+.19)
    placed.append((x,y,r,kind))
    o=obj(kind,data,g,p,a,s)
    o['borough']=g[5:]
    o['building_type']=kind
    if kind==MILL:
        hub=p+(Matrix.Rotation(a,3,'Z')@at(0,-6.23,15))*s
        obj('Windmill sails',WINDMILL_SAILS,g,hub,a-pi/2,s)
    return o
def byroad(kind,g,x,t,s=1,mandatory=False):
    p=position(x,t)
    rot=angle(x)+(pi if t<0 else 0)
    if kind==GATE:rot-=pi/2
    return site(kind,g,p.x,p.y,rot,s,mandatory)
def ward():
    # Frame the central axis from the south without blocking the first helix.
    for args in [
        (BELL,-58,-220,-.31,1.12),(OBS,62,-231,.35,1.13),(HALL,-34,-258,.24,.84),
        (HALL,84,-156,.37,.91),(BELL,159,-108,.36,1.19),(MILL,-153,-185,-.14,1.15),
        (4,40,-273,-.32,.96),(6,-37,-289,.18,.83),(5,23,-248,.51,.8),
        (1,-16,-215,-.1,.89),(2,7,-191,.26,.95),(0,-27,-178,.22,.86),
        (4,33,-202,-.3,.82),(2,-64,-259,.21,.83),(3,17,-287,.16,.88)]:
        k,x,y,a,s=args
        site(k,ROOTS,x,y,a,s,True)
    for x,t,kind,s in [(178,0,GATE,1.2),(230,28,HALL,1.07),(275,-36,BELL,.84),(329,46,MILL,.89),
                         (501,0,GATE,1.04),(474,30,BELL,1.14),(464,-31,HALL,1.1),
                         (715,27,OBS,.91),(729,-28,BELL,.82),(786,-40,HALL,.96),
                         (961,0,GATE,1.18),(1060,-34,BELL,1.03),(1094,27,HALL,1.14),
                         (1234,-29,MILL,1.09),(1351,21,MILL,.88),(1393,-32,HALL,.87)]:
        g=ROOTS if x<380 else QUAY if x<878 else COLLEGE if x<1180 else EAST
        byroad(kind,g,x,t,s,True)
    for index,(x,y) in enumerate([(948,-215),(948,-177),(909,-208),(974,-258)]):
        site([OBS,BELL,HALL,HALL][index],COLLEGE,x,y,.22*index,[1.26,.9,.88,1.03][index],True)
    # Low mills beside the fields. The tall outer buildings are beyond the wheat.
    for kind,x,v,rot,s in [(MILL,-47,159,.21,1.06),(MILL,52,179,-.34,.82),(HALL,-46,207,.4,.82),
                              (BELL,-102,259,.19,.76),(GATE,-104,204,.12,.92),(OBS,172,266,-.24,.96)]:
        site(kind,MILLS,X+x,Y+v,rot,s,True)
    for i in range(122):
        a=i*2.39996
        r=U(174,269)
        x,y=cos(a)*r,sin(a)*r
        if y<-110 and (abs(x)<46 or abs(x-25*sin(y*.026))<15):continue
        if x>0 and abs(y-road(x))<15:continue
        k=random.randrange(8)
        if i%29==0:k=HALL
        if i in (8,57):k=BELL
        site(k,ROOTS,x,y,a+pi/2+U(-.16,.16),U(.74,1.16))
    for low,high,g in [(125,375,ROOTS),(389,530,QUAY),(681,857,QUAY),(886,1138,COLLEGE),(1260,1437,EAST)]:
        for side in [-1,1]:
            for line in range(3):
                for x in range(low+random.randrange(17),high,19+line*2):
                    if line==2 and U(0,1)<.3:continue
                    byroad(random.randrange(8),g,x,side*(16+line*24+U(-2.4,2.4)),U(.75,1.07))
    for i in range(75):
        a=U(0,tau);r=U(36,103)
        p=xy(a,r)+at(945,-216,0)
        site(random.randrange(8),COLLEGE,p.x,p.y,a+pi/2,U(.78,1.12))
    for i in range(76):
        p=xy(U(0,tau),U(24,85))+pick([at(1434,-513,0),at(1715,-465,0)])
        if p.x>X-61 and p.x<X+144:continue
        if abs(p.y-road(p.x))<15:continue
        site(random.randrange(8),EAST,p.x,p.y,U(-.58,.5),U(.69,.96))
def groundworks():
    # Keep individual frontages accessible and clear older scatter inside new footprints.
    gone=[]
    for key in (BASIN,LINK,PLANT,FARM):
        for ob in list(layer(key).objects):
            if not ob.name.startswith(('Watchtower','Oak','Gabled house')):continue
            x,y,_=ob.location
            if key==LINK and abs(y-road(x))<10:gone.append(ob);continue
            if any(hypot(u-x,v-y)<r+(4.25 if ob.name.startswith('Gabled house') else 2.8) for u,v,r,k in placed):gone.append(ob)
    for ob in gone:bpy.data.objects.remove(ob,do_unlink=True)
    b=Mesh()
    for x,y,r,k in placed:
        if k==GATE:continue
        z=grassland(x,y)
        ext=r*.8
        low=min(grassland(x+cos(t)*ext,y+sin(t)*ext) for t in np.arange(0,tau,pi/6))
        if z-low>2.12:
            b.pole((x,y,low-1.25),(x,y,z+.04),ext+.69,ext+.29,'grey',14,5)
            b.pole((x,y,z-.47),(x,y,z+.07),ext+.51,ext+.57,'rim',14,5)
    b.make('Hillside plinths',PAVE)
    for low,high in [(159,510),(702,857),(881,1140),(1260,1438)]:
        for t in [-28,28]:
            trail('Cobbled lane',PAVE,[position(x,t) for x in range(low,high)],5.4,'path',.52)
        for x in range(low+23,high,65):
            trail('Market crossing',PAVE,[position(x,t) for t in range(-57,58)],4,'loam',.47)
    for r in [169,219]:
        trail('Ring lane',PAVE,[xy(a,r) for a in np.arange(-pi,pi+.011,.009)],6.2,'loam',.53)
    b=Mesh()
    for x in range(149,1430,17):
        if 509<x<697:continue
        for d in [-1,1]:
            p=position(x,d*5.1)
            p.z=grassland(p.x,p.y)
            a=angle(x)
            if x%3==0:
                b.pole(p,p+Z*6.28,.17,.094,'oak',7,2)
                pennant(b,p+Z*5.29,.37,'wine' if d==1 else 'night',2.94)
            else:
                b.pole(p,p+Z*3.36,.159,.106,'oak',7,2)
                b.pole(p+Z*3.2,p+Z*3.88,.24,.31,'linen',6)
                b.pole(p+Z*3.88,p+Z*4.25,.42,.08,'brass',6)
                kit.bush(b,p,1.19)
    b.make('Lanterns and pennants',DETAILS)
def cameras():
    views=[('04  •  Skyroot wards / 树下城区',(154,-436,101),(1,-157,51),43),
           ('05  •  Bridgewater / 双岸市镇',(703,-458,78),(527,-252,32),50),
           ('06  •  Hours / 市集街头',(439,road(439),grassland(439,road(439))+5.1),(488,road(488)+3,17),58)]
    for index,(label,p,q,fov) in enumerate(views,4):
        c=cam(label,p,0,fov)
        c.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
        sc.timeline_markers.new(label,frame=index).camera=c
    sc.frame_end=6
def expand(scope):
    for name in ('tower','spire','gable','grassland','river','trail'):globals()[name]=scope[name]
    random.seed(6119)
    library()
    ward()
    groundworks()
    markets()
    cameras()
    south_gate()
    print('NEW BUILDINGS',len(placed),Counter(k for x,y,r,k in placed),flush=True)
def markets():
    props={k:kit.loadasset('kay/'+k+'.gltf')[0] for k in ['building_market_green','building_well_blue','barrel','wheelbarrow']}
    def prop(k,p,a,s):
        for mesh in props[k]:obj(k,mesh,DETAILS,p,a,s)
    b=Mesh()
    for x,y,r in [(0,-242,24),(443,road(443),14),(974,-209,17),(782,road(782),13),(177,road(177),15)]:
        # Triangulated concentric cobblestone bands follow the local surface.
        for i in range(13):
            radius=max(.04,r*i/12)
            row=[]
            for j in range(48):
                p=at(x,y,.22)+xy(j*tau/48,radius)
                p.z+=grassland(p.x,p.y)
                row.append(p)
            if i:
                for j in range(48):
                    q=(j+1)%48
                    points=(prev[j],row[j],row[q],prev[q])
                    b.face(points,'rim' if i in [4,12] else 'path',[(p.x/4,p.y/4) for p in points])
            prev=row
    b.make('Market squares',PAVE)
    for x,y in [(0,-242),(974,-209)]:
        p=at(x,y,grassland(x,y)+.3)
        prop('building_well_blue',p,0,5.63)
        for i in range(6):
            a=i*tau/6+.37
            q=p+xy(a,12.3)
            q.z=grassland(q.x,q.y)+.26
            prop('building_market_green',q,a-pi/2,3.63)
            prop('barrel',q+xy(a+pi/2,3.82),a,5.1)
    for x in [213,385,426,449,465,734,781,914,1033,1129,1358]:
        for sign in (-1,1):
            p=position(x,7.38*sign)
            p.z=grassland(p.x,p.y)+.27
            a=angle(x)+(pi if sign==-1 else 0)
            prop('building_market_green',p,a,3.24)
            prop('barrel',p+xy(a,3.48),a,4.9)
            prop('wheelbarrow',p+xy(a+pi,4.31),a-.3,4.21)
    # A pair of stone bridgehead sentries and working piers.
    b=Mesh()
    for bank in [536,664]:
        ratio=(bank-531)/140
        p=at(531,road(531),grassland(531,road(531))).lerp(at(671,road(671),grassland(671,road(671))),ratio)
        for s in [-1,1]:
            q=p+xy(1.34,7.95*s)
            foot=min(grassland(q.x,q.y)-2,p.z-2)
            tower(b,at(q.x,q.y,foot),3.24,17.9+p.z-foot,'night' if s>0 else 'rust')
            pennant(b,q+Z*31,.38,'wine',4.5)
    for s,y0 in [(-1,-326),(1,-266)]:
        for j in range(19):
            y=y0+j*2.42
            p=at(river(y)+s*34,y,-3.39)
            b.box(p,13.64,2.52,.57,'oak',0,2)
            if j%2==0:
                for t in [-1,1]:b.pole(p+EX*5.75*t-Z*9,p+EX*5.75*t+Z*2,.35,.26,'oak',7)
                if j%4==0:prop('barrel',p+Z*.63+EX*2,0,6.41)
            if j in [4,13]:
                b.box(p-EX*s*7.9,12,3.3,.58,'oak',0,2)
                q=p-EX*s*15
                b.pole(q-Z*3,q+Z*12,.21,.12,'oak',8)
                b.face([q+Z*11,q+Z*.4+EY*6,q+Z*.52],'linen')
                b.face([q+Z*9,q+Z+EY*(-4),q+Z*1.1],'wine')
                b.box(q-Z*2.65,3.41,10.5,1.47,'oak',0,3)
    b.make('Customs towers & timber docks',QUAY)
    # Height samples from the built mesh keep the cobbles close to the terrain.
    from mathutils.bvhtree import BVHTree
    surface=next(o for o in layer(MAP).objects if o.name.startswith('Valley'))
    tree=BVHTree.FromObject(surface,bpy.context.evaluated_depsgraph_get())
    for group in [PAVE,LINK,BASIN,FIELD]:
        for o in layer(group).objects:
            if not o.name.startswith(('East road','Cobbled lane','Market crossing','Market squares','Hollow way','Ring lane','Twilight causeway')):continue
            for v in o.data.vertices:
                hit=tree.ray_cast(at(v.co.x,v.co.y,510),-Z)[0]
                if hit:
                    v.co.z=hit.z+(.06 if o.name.startswith('Hollow way') else .22 if o.name.startswith('Market squares') else .14 if o.name.startswith('East road') else .097)
            o.data.update()
def south_gate():
    """Anchor the lookout and complete the valley-side approach below it."""
    area='47 • South gate | Lantern district'
    p=at(0,-360,0)
    b=Mesh()
    b.box(p-Z*6,18.65,10.4,35.56,'chalk',0,4.6)
    for z in [7.2,15.6,24.2,28.6]:
        b.box(p+Z*z,19.6,11.03,.78,'grey',0,4.9)
    for j in range(4):
        a=j*pi/2
        for t in [-1,1]:
            for z in [9,17,25]:
                window(b,p+xy(a,9.35 if j%2==0 else 5.23,z)+xy(a+pi/2,t*2.35),a,2.4,3.03)
    for s in [-1,1]:
        tower(b,p+EX*s*11.72-EY*2.14-Z*3,3.41,35,'night')
    b.make('Sunset bastion',area)
    def route(y):
        return 15.4+sin((y+390)*.034)*8.7
    # The lane meets the old path at its southern endpoint.
    trail('South avenue',area,[at(route(y),y,0) for y in range(-646,-384)],7,'path',.32)
    trail('Hill alley',area,[at(x,-315+8*sin(x*.031),0) for x in range(-216,178)],6,'path',.33)
    trail('Wall street',area,[at(x,-395+10*cos(x*.021),0) for x in range(-203,140)],5,'path',.37)
    site(GATE,area,route(-405),-405,-.18,.96,True)
    site(HALL,area,-106,-354,.27,.94,True)
    site(MILL,area,-141,-312,.61,1.22,True)
    for x,y,r,kind in [(59,-290,8,1),(75,-294,8,5),(96,-287,8,3),(106,-308,8,6),(123,-296,8,3),(-48,-330,8,2),(-78,-302,8,3)]:
        site(kind,area,x,y,U(-.38,.55),U(.73,.91))
    rng=random.Random(9037)
    for x in range(-191,139,19):
        for y in (-282,-334,-370,-412):
            g=x+rng.uniform(-2.2,2.2);v=y+rng.uniform(-4,5)
            if abs(g)<48 or (g>60 and v< -355):continue
            if y==-282 and g>0:continue
            if y==-334 and g>0:continue
            if y==-370 and g>0:continue
            site(rng.randrange(8),area,g,v,rng.uniform(-.35,.42),rng.uniform(.67,.9))
    for j in range(65):
        x=rng.uniform(-228,126);y=rng.uniform(-388,-263)
        if abs(x)<34 or abs(y+315-8*sin(x*.031))<7:continue
        if any(hypot(x-u,y-v)<r+5.2 for u,v,r,k in placed):continue
        if y>-342 and x<0 and x>-56:continue
        h=rng.uniform(.59,.98)
        if x>28 and y<-321:h*=.92
        kit.house(at(x,y,grassland(x,y)),area,rng.uniform(-.64,.69),h,kind=rng.randrange(12))
        placed.append((x,y,5.7,'Garden cottage'))
    # Set a framed approach along both sides of the cart trail.
    for y in range(-508,-399,21):
        for s in [-1,1]:
            x=route(y)+s*19
            site(rng.randrange(8),area,x,y,-s*1.42,rng.uniform(.59,.82))
    b=Mesh()
    for j in range(90):
        x=rng.uniform(-221,147)
        y=-315+8*sin(x*.031)+rng.choice([-1,1])*rng.uniform(5.6,12.2)
        if abs(x)<35 or any(hypot(x-u,y-v)<r*.82 for u,v,r,k in placed):continue
        p=at(x,y,grassland(x,y)-.46)
        kit.plant(p,area,rng.uniform(6,11),True)
        kit.bush(b,p,2.71)
    for j in range(135):
        x=rng.uniform(-317,-98);y=rng.uniform(-443,-224)
        if any(hypot(x-u,y-v)<r*.91 for u,v,r,k in placed):continue
        kit.plant(at(x,y,grassland(x,y)-.52),area,rng.uniform(6.45,15.36),True)
    b.make('Avenue hedge',area)
    print('Borough total',len(placed),Counter(k for x,y,r,k in placed),flush=True)
