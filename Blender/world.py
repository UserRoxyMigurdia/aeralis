"""Build both districts in a single metric Blender file."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)
def river(y):return 760+127*sin(y*.0054)+47*cos(y*.011+1.)
def grassland(x,y):
    d=hypot(x,y)
    r=hypot(x-X-55,y-Y-317)
    h=3*sin(.023*x+.013*y)+4*sin(.017*y-.014*x)+1.2*cos(.026*x)
    h+=smooth((d-390)/390)*(14+17*sin(x*.010)*sin(.016*y)+8*cos(x*.019+y*.015))
    h+=smooth((max(abs(y+370),abs(x-800))-1000)/830)*(123+67*sin(.008*x+.0008*y)*cos(.007*y)+32*sin(.014*(x-y)))
    if d<360:
        g=4+32*exp(-((d/154)**2))+2.4*sin(x*.063+y*.019)+2.4*cos(y*.072+x*.012)
        g+=3*sin(x*.021-y*.011)
        h+=(g-h)*smooth((360-d)/85)
    if r<620:
        u=x-X;v=y-Y
        f=smooth((v+6)/130)
        g=1.1*sin(v/16+u*.042)*f+.35*sin(u*.16+v*.069)*f+1.8*cos(.038*v-.014*u)*f
        g+=.06*v*smooth(v/240)+43*exp(-((r/141)**2))+3*cos(u*.024+1)*smooth(v/280)
        g+=2*exp(-((r-96)/28)**2)+28*exp(-(((u+220)/123)**2+((v-244)/176)**2))
        g+=2*exp(-(((v-65)/28)**2))*smooth(abs(u)/35)
        h+=(g-h)*smooth((620-r)/130)
    h+=(-11-h)*smooth((73-abs(x-river(y)))/47)
    return h
def track(v):
    return .2+1.19*cos(.176*v-1.05)+smooth((v-5)/51)*3.1*sin(v*.092-1.4)+max(0,v-36)*.156*sin(v*.043-.63)+max(v-151,0)*.28
def land():
    b=Mesh()
    def axis(ranges):
        out=[]
        for a,bb,step in ranges:out.extend(np.arange(a,bb,step).tolist())
        return out
    xs=axis([(-3000,-420,48),(-420,420,6),(420,1190,9),(1190,1430,7),(1430,1650,2),(1650,1950,7),(1950,4800,64)])
    ys=axis([(-3300,-800,58),(-800,-525,1.5),(-525,-395,3),(-395,390,8),(390,1800,29),(1800,3000,64)])
    for j,y in enumerate(ys):
        row=[at(x,y,grassland(x,y)) for x in xs]
        if j:
            for i,x in enumerate(xs[:-1]):
                v=y-Y;u=x-X
                k='sod0'
                if -340<u<340 and -95<v<422:
                    band=v+9*sin(u*.027+v*.016)-.113*u
                    k='sod'+str([1,3,2,1,0,2,1,2,3,0,1,0,1,2,0,1][floor(band/16)%16])
                    if v<63+6*sin(.1*u):k='sod2'
                    if v>208:k='sod1'
                if x<-450 or y>407 or x>2120:k='sod4'
                b.q(prev[i],prev[i+1],row[i+1],row[i],k,(xs[i+1]-x)/43,(y-ys[j-1])/43,x/43,ys[j-1]/43)
        prev=row
    b.make('Valley • 7.8 km',MAP)
    mat('river',None,(.047,.315,.375))
    b=Mesh()
    for y in range(-2300,2190,14):
        p=at(river(y),y,-5.7)
        if y>-2300:b.q(prev-EX*57,prev+EX*57,p+EX*57,p-EX*57,'river')
        prev=p
    b.make('Bluewater',MAP)
def trail(name,group,line,width,key='loam',offset=.15):
    b=Mesh()
    for j,p in enumerate(line):
        direction=(line[min(j+1,len(line)-1)]-line[max(j-1,0)]).normalized()
        edge=direction.cross(Z)
        row=[]
        for u in range(-3,4):
            q=p+edge*width*(u/6)*(.98+.045*sin(.47*j+u*.62))
            row.append(at(q.x,q.y,(grassland(q.x,q.y) if group!=LINK else grassland(q.x,q.y))+offset))
        if j:
            for i in range(6):b.q(prev[i],prev[i+1],row[i+1],row[i],key,.18,.16,i*.18,j*.16)
        prev=row
    b.make(name,group)
def trunk():
    b=Mesh()
    b.tube([at(3*sin(i*.28),2*sin(i*.31),i*9-8) for i in range(93)],[22+58*exp(-i/16)+14*smooth((i-72)/20) for i in range(93)],'bark',96,16,.16)
    for i in range(18):
        a=i*tau/18
        l=U(133,213)
        h=U(100,325)
        pl=[]
        for j in range(24):
            t=j/23
            z=h*((1-t)**2)+5
            r=20+48*exp(-z/125)+(l-68)*t**5
            pl.append(xy(a+.08*sin(t*6+i)+.32*(1-t),r,z))
        b.tube(pl,[22*(1-j/24)**.57+1 for j in range(24)],'bark',18,12,.16)
    b.make('Heartwood • 820 m',CORE)
    b=Mesh()
    ends=[]
    for i in range(17):
        a=i*2.4
        g=637+i*8.5
        length=U(148,232)
        def arc(t):
            return xy(a+.12*sin(6*t+i),16+t**1.45*length,g+161*t**.76+8*sin(10*t+i))
        b.tube([arc(.001+j/15) for j in range(16)],[23*(1-j/16)**1.1+.8 for j in range(16)],'bark',18,15,.11)
        for j in range(7):
            p=arc(.19+.111*j)
            q=p+xy(a+U(-1.3,1.3),U(36,105),U(43,99))
            mid=p.lerp(q,.46)+xy(a+1.57,U(-19,19),U(3,26))
            b.tube([p,mid,q],[12-j*.68,7,2],'bark',10,10)
            ends.append((mid,q))
    b.make('Seventeen crown limbs',CROWN)
    return ends
def avenue(t):
    return 34+18*smooth((t-11)/7)+123*exp(-t/5.35)+4.4*cos(t*.76)+3*sin(t*3.1),-pi/2+(t-.48)*tau,25+37.5*t,21+31*exp(-t/6)
def loop(t):
    return 314+19*sin(3*t+.3),t,327+121*cos(t+.27)-68*sin(2*t),34
def roadway(fn,steps,nm,group):
    b=Mesh()
    repeats=round(sum(max(1,fn(t)[0]-5.35)*abs(fn(t)[1]-fn(steps[j-1])[1]) for j,t in enumerate(steps) if j)/4.)
    for i,t in enumerate(steps):
        r,a,z,w=fn(t)
        def pt(dr,dz):return xy(a,r+dr,z+dz)
        # A raised stone border and a crowned carriageway. The inset of every
        # verge is measured from the outer edge, even on the tight upper turns.
        profile=[(-w,-3.5),(-w,1.48),(-max(10.2,w*.38),.56),(-8.37,.16),(-8.14,.16),(-8.12,.02),
                 (-7.81,.02),(-5.35,.091),(-2.89,.02),(-2.58,.02),(-2.56,.26),(-2.27,.26),
                 (-.87,.26),(-.81,.18),(0,.18),(0,-.52),(-.44,-.55),(-.44,-2.45),(-.12,-2.51),
                 (-.2,-2.92),(-1.2,-3.2),(-1.3,-3.65),(-5,-4.1),(-w,-3.5)]
        keys=['chalk','sod0','sod1','rim','grey','grey','path','path','grey','grey','rim','sod1',
              'chalk','rim','rim','grey','chalk','rim','rim','grey','grey','grey','grey']
        assert all(profile[k][0]<profile[k+1][0] for k in range(1,14))
        row=[pt(*v) for v in profile]
        if i:
            for j,k in enumerate(keys):
                # The old order made the exposed road point down. Use arc-length UVs
                # shared across the centreline and an integral number of repeats.
                v=(profile[j][0]+8.12)/4. if k=='path' else 0.
                dv=(row[j]-row[j+1]).length/4.
                du=repeats/(len(steps)-1)
                b.face((prev[j],prev[j+1],row[j+1],row[j]),k,[(u0,v),(u0,v+dv),(u0+du,v+dv),(u0+du,v)])
            access=fn==avenue and any(abs(t-s)*tau*r<4.4 for s in (5.142,6.833,11.18,12.86))
            if not access:b.bar(pt(-.42,1.27),old,.21,'rim')
            if not access and i%(2 if fn==avenue else 1)==0:
                b.box(pt(-.48,.1),.53,.57,1.32,'chalk',a)
                b.box(pt(-.48,1.39),.63,.68,.23,'rim',a)
            if i%(24 if fn==avenue else 12)==0:
                b.bar(pt(-w+4,-14),pt(-5,-3.2),2.7,'grey',3.2)
                b.box(pt(-4.6,-4.75),2.3,3.7,1.5,'chalk',a)
        old=pt(-.42,1.27)
        u0=repeats*i/(len(steps)-1)
        prev=row
    b.make(nm,group)
def bridge(p,q,w,n,group,name,pillars=True):
    b=Mesh()
    f=(q-p);a=atan2(f.y,f.x)
    dist=hypot(f.x,f.y)
    span=dist/n
    side=xy(a+pi/2)
    along=xy(a)
    if name.startswith('Skyway') and name.endswith('.A'):
        # Splay the landing across the parapet opening, away from the traffic lane.
        radial=atan2(p.y,p.x)
        b.bar(p-xy(radial,8.75,1.12),p+xy(radial,5.5,-1.12),7.2,'chalk',2.58)
    for j in range(n):
        start=p+f*(j/n)
        end=p+f*((j+1)/n)
        b.bar(start-Z*1.8,end-Z*1.8,w,'chalk',3.6)
        for sign in [-1,1]:
            s=side*sign*(w*.5-.14)
            b.bar(start+s,end+s,.53,'rim',2)
            b.bar(start+s+Z,end+s+Z,.74,'chalk',.25)
        for i in range(13):
            t=i/12
            g=start.lerp(end,.056+.888*t)
            h=3.5+span*.5*(1-sqrt(1-(t*2-1)**2))
            if i:
                for side1 in [-1,1]:
                    s=side*side1*(w*.49)
                    b.q(prev+s-Z*2.6,g+s-Z*2.6,g+s-Z*h,prev+s-Z*last,'chalk',span/60,h/5)
                    b.bar(prev+s-Z*last,g+s-Z*h,.81,'rim',.75)
                b.q(prev-side*w*.49-Z*last,g-side*w*.49-Z*h,g+side*w*.49-Z*h,prev+side*w*.49-Z*last,'grey')
            prev=g;last=h
        if j and pillars:
            z=grassland(start.x,start.y)-6
            b.box((start.x,start.y,z),span*.126,w*.97,start.z-z-2,'chalk',a,6)
            b.box(start-Z*(span*.5+5),span*.16,w*1.1,1.6,'rim',a)
        elif not pillars:
            b.box(start-Z*(span*.5+3.6),span*.12,w*.97,span*.5+1,'grey',a,6)
    b.make(name,group)
SKY_PLOTS=[]
def crooked(b,ctl,rr):
    ps=[]; widths=[]
    for i in range(len(ctl)-1):
        a=ctl[max(0,i-1)];p=ctl[i];q=ctl[i+1];d=ctl[min(len(ctl)-1,i+2)]
        for j in range(9):
            t=j/9
            ps.append(.5*((p*2)+(-a+q)*t+(a*2-p*5+q*4-d)*t*t+(-a+3*p-3*q+d)*t**3)+at(1.7*cos(t*5+i),1.9*sin(t*6+i),1.46*sin(t*8-i)))
            widths.append(rr[i]*(1-t)+rr[i+1]*t)
    b.tube(ps+[ctl[-1]],widths+[rr[-1]],'bark',19,11,.21)
def spans():
    for i,t in enumerate([5.142,6.833,11.18,12.86]):
        r,a,z,w=avenue(t)
        end=a+(-.59 if i%2 else .74)
        er,_,ez,ew=loop(end)
        q=xy(end,er-12,z+3)
        p=xy(a,r-4,z)
        mid=p.lerp(q,.49)+at(0,56,8)
        bridge(p+xy(a,10.4),mid,17,3,HALO,'Skyway %02d.A'%(i+1),False)
        bridge(mid,q,17,3,HALO,'Skyway %02d.B'%(i+1),False)
        if DETAIL:SKY_PLOTS.append((p,mid,q,i))
        b=Mesh()
        crooked(b,[p-Z*82-xy(a,32),p-Z*59+xy(a,14),mid-Z*17,q-Z*9],[18,14,11,5])
        b.pole(q-Z*max(9,z-ez+10),q+Z*max(9,ez-z+6),17,12,'grey',16,8)
        b.make('Living buttress',HALO)
    for i in range(8):
        r,a,z,w=loop(tau*i/8)
        if sin(a)<.31:continue
        b=Mesh()
        p=xy(a,r-17,0)
        b.pole(p,p+Z*z,21,10,'grey',12,7)
        b.make('Outer pier',HALO)
    b=Mesh()
    for i in range(11):
        a=tau*(i+.3)/11
        if sin(a)<-.49:continue
        r,a,h,w=loop(a)
        q=xy(a,r-w*.5,h-2)
        p=xy(a-.51,27,max(46,h-174))
        m=xy(a-.24,132,h-71)
        t=xy(a-.135,228,h-23)
        crooked(b,[p,m,t,q],[21,15,8,4])
        crooked(b,[p,xy(a-.38,87,h-95),m,t],[12,9,6,3])
    b.make('Outer ring • branch vaults',HALO)
def spire(b,p,r,h,key='blue',n=10):
    b.pole(p,p+Z*(h*.13),1.17*r,.93*r,key,n,5)
    b.pole(p+Z*(h*.13),p+Z*h,.93*r,.009*r,key,n,5)
    b.pole(p+Z*(h*.91),p+Z*(h*1.09),.033*r,.007*r,'brass',6)
def tower(b,p,r,h,key='blue'):
    b.pole(p,p+Z*h,r,r*.92,'chalk',12,5)
    for t in [.17,.78,.97]:b.pole(p+Z*h*t,p+Z*(h*t+.54),r*1.09,r*1.1,'rim',12)
    b.pole(p+Z*(.78*h),p+Z*h,r*1.074,r*1.068,'chalk',12,6)
    for i in range(6):
        a=i*tau/6
        b.box(p+xy(a,r*1.068,h*.82),.12,r*.24,h*.118,'dark',a)
    spire(b,p+Z*h,r,h*.67,key,12)
def gable(b,p,w,d,h,key,a=0,wall='plaster',trim='beam'):
    x=xy(a,w/2);y=xy(a+pi/2,d/2)
    for s in [-1,1]:
        o=p+s*y
        b.face([o+x*s,o-x*s,o+h*Z],wall,[(0,0),(1,0),(.5,1)])
        e=p+s*x*1.125-.125*h*Z
        top=p+Z*h
        b.q(e-y*1.1,e+y*1.1,top+y*1.1,top-y*1.1,key,d/5,h/4)
        b.bar(e-y*1.1,e+y*1.1,.042*w,trim)
        for j in [-1,1]:
            b.bar(e+j*1.09*y,top+j*1.09*y,.036*w,trim)
    b.bar(p+Z*h-1.12*y,p+Z*h+1.12*y,.04*w,trim)
def fortress():
    p=at(X+49,Y+302,63)
    b=Mesh()
    for j in range(2):
        rr=86-34*j
        z=-14+14*j
        b.pole(p+Z*(z-38),p+Z*z,rr,rr,'grey',32,6)
        b.pole(p+Z*(z-.8),p+Z*z,rr+1,rr+1,'sod1',32,7)
        for i in range(20):
            a=i*tau/20
            q=p+xy(a,rr,z)
            s=p+xy(a+tau/20,rr,z)
            b.bar(q-Z*4,s-Z*4,3,'chalk',20)
            b.bar(q+Z*5,s+Z*5,3.52,'rim',1.2)
            for k in range(0,12):
                t=(k+.5)/12
                b.box(q.lerp(s,t)+Z*5.4,1.9,1.02,1.85,'chalk',a+pi/20)
            if i%2==j:
                tower(b,q-Z*14,4.6+1.5*(i%4==1),U(23,32),pick(['blue','rust','tile']))
    b.make('Double enceinte',KEEP)
    b=Mesh()
    a=-.63
    axis=xy(a+pi/2)
    p+=at(1,-8,-5)
    q=p+axis*29
    b.box(q,32,62,46,'chalk',a,6)
    gable(b,q+Z*46,32,62,26,'blue',a,'chalk','grey')
    for side in [-1,1]:
        d=xy(a,side)
        b.box(q+20*d,10,64,24,'chalk',a,6)
        gable(b,q+20*d+Z*24,10,64,9,'sea',a,'chalk','grey')
        for j in range(8):
            loc=q+axis*(j*8-28)
            b.box(loc+d*16.1+Z*33,.3,6,11,'abbey',a)
            b.box(loc+d*25.05+Z*10,.3,6,13,'abbey',a)
            b.box(loc+d*25.2+axis*3.85,3.4,1.35,26,'rim',a,5)
            b.box(loc+d*16.35+axis*3.85,2,1.35,47,'rim',a,5)
            b.bar(loc+axis*3.85+d*26+Z*25,loc+axis*3.85+d*16+Z*38,1.2,'chalk',1.6)
            b.box(loc+d*10+Z*52,3.6,4.1,6,'chalk',a)
            gable(b,loc+d*10+Z*58,3.6,4.1,3.8,'sea',a+pi/2,'chalk','grey')
        tower(b,p+d*15-axis*3,3.15,42,'blue')
    p-=axis*6
    b.box(p,18,18,75,'chalk',a,6)
    for i in range(4):
        d=xy(a+pi/2*i)
        side=xy(a+pi/2*(i+1))
        for j in range(3):b.box(p+d*9.05+Z*(j*17+14),.24,8.3,13,'abbey',a+pi/2*i)
        for z in [0,75]:
            b.box(p+d*8+side*8+Z*z,3,3,75 if z==0 else 21,'rim',a,6)
        for j in range(13):
            t=pi*j/12
            loc=p+d*8+side*(cos(t)*6.6)+Z*(86+6.6*sin(t))
            if j:b.bar(prev,loc,2.7,'chalk',1.5)
            prev=loc
        b.box(p+d*9.2+Z*66,.9,6.4,6.4,'dark',a+pi/2*i)
        b.pole(p+d*9.8+Z*69.2,p+d*10.1+Z*69.2,3,3,'brass',32)
        b.pole(p+d*10.12+Z*69.2,p+d*10.4+Z*69.2,2.68,2.68,'dark',32)
        for angle in [.74,2.95]:
            loc=p+d*10.46+Z*69.2
            b.bar(loc,loc+2.24*(side*cos(angle)+Z*sin(angle)),.29,'brass')
        spire(b,p+d*8+side*8+Z*96,1.73,12,'sea')
    for z in [3,32,65,74,76,94,96]:
        b.box(p+Z*z,21.7,21.7,1.42,'rim',a,6)
    spire(b,p+Z*97,12.7,45,'blue',8)
    b.make('St Liora • open belfry and nave',ABBEY)
    q=at(X-84,Y+272,58)
    bridge(q,at(X-18,Y+261,58),6,5,KEEP,'West aqueduct')
    b=Mesh()
    tower(b,q-Z*42,3.3,54,'rust')
    b.make('Watchman',KEEP)
def build():
    print('Relief',flush=True)
    land()
    trail('Hollow way',FIELD,[at(X+track(v),Y+v,0) for v in np.arange(-6,238,.65)],1.72,'loam',.143)
    trail('Twilight causeway',BASIN,[at(sin(v*.026)*25,v,0) for v in range(-388,-97)],6,'path',.35)
    def road(v): return -188-.22*v+33*sin(v*.013)
    def bank(v):
        y=road(v)
        return at(v,y,grassland(v,y)+.38)
    for low,high in [(24,532),(671,1503)]:
        trail('East road',LINK,[bank(v) for v in range(low,high,1)],8,'loam',.73)
    bridge(bank(531),bank(671),9,10,LINK,'Old stone bridge')
    print('Trunk',flush=True)
    ends=trunk()
    for level in range(19):
        roadway(avenue,[level+j/320 for j in range(321)],'Helix • %02d'%(level+1),HELIX)
    roadway(loop,[j*tau/456 for j in range(457)],'Crown ring',HALO)
    spans()
    import clearance
    clearance.clear()
    fortress()
    if DETAIL:
        from dressing import finish
        finish(globals(),ends)
        if '--cities' in sys.argv:
            from boroughs import expand
            expand(globals())
    else:
        b=Mesh()
        for j,(p,q) in enumerate(ends):
            b.tube([q+Z*h for h in [-44,-18,20,49]],[20,56,44,12],'sod4',10,19,.2)
        b.make('Crown envelope',CROWN)
    for c in list(bpy.data.collections):
        if not c.objects and not c.children:bpy.data.collections.remove(c)
    print('Ready',len(bpy.data.objects),flush=True)
    sc.frame_set(1)
    sc.camera=city
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_end=18000
            space.clip_start=.1
            space.overlay.show_overlays=False
            space.shading.color_type='TEXTURE'
            space.shading.type='MATERIAL'
            space.shading.use_scene_lights=True
            space.shading.use_scene_world=True
            space.region_3d.view_distance=458
            space.region_3d.view_location=(0,0,266)
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=12
    wide=bpy.data.scenes.new('Panorama • 两城全景')
    for col in sc.collection.children:wide.collection.children.link(col)
    wide.world=sc.world
    wide.camera=vista
    wide.render.engine='CYCLES'
    wide.render.resolution_x=1920
    wide.render.resolution_y=1080
    wide.render.resolution_percentage=100
    wide.cycles.samples=16
    wide.cycles.max_bounces=3
    wide.cycles.diffuse_bounces=1
    wide.cycles.transparent_max_bounces=10
    wide.cycles.use_denoising=True
    wide.view_settings.view_transform='AgX'
    wide.view_settings.look='AgX - Medium High Contrast'
    wide.view_settings.exposure=.08
    wide.frame_start=wide.frame_end=3
    if '--cities' in sys.argv:
        wide.frame_end=6
        for m in sc.timeline_markers:
            if m.frame>=3:wide.timeline_markers.new(m.name,frame=m.frame).camera=m.camera
    wide.frame_set(3)
    sc.frame_set(1)
    sc.camera=city
    bpy.ops.file.pack_all()
    name=('Aeralis_Cities' if '--cities' in sys.argv else 'Aeralis') if DETAIL else 'Aeralis_Massing'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)
    if '--preview' in sys.argv:
        exec((OUT/'render.py').read_text(encoding='utf8'),{'__file__':str(OUT/'render.py')})
build()
