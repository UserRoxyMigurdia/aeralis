"""Modular building kit, planting, field crops and imported actors."""
from atelier import *
import foliage as fo
trees=[]
houses=[]
turrets=[]
def library():
    fo.materials()
    for idx,(tr,le) in enumerate(json.loads((OUT/'cache'/'oak.json').read_text())):
        b=Mesh()
        v,ix,uv=tr
        verts=np.array(v).reshape(-1,3)[:,[0,2,1]]/42
        verts[:,1]*=-1
        pts=verts.tolist()
        uvs=np.asarray(uv).reshape(-1,2).tolist()
        for i,j,l in np.array(ix).reshape(-1,3):
            b.face([pts[i],pts[j],pts[l]],'bark',[uvs[i],uvs[j],uvs[l]])
        # EZ Tree places a quad card per leaf. Keep its placement, replace the cards with clumps.
        cards=np.array(le[0]).reshape(-1,4,3)[:,:,[0,2,1]].mean(axis=1)/42
        cards[:,1]*=-1
        n=fo.crown_from_cards(b,[V(p) for p in cards.tolist()],.255,idx%4,4021+idx,.131 if idx<4 else .097)
        print('Oak',idx,'clumps',n,'faces',len(b.f),flush=True)
        trees.append(b.data('EZ Oak • %02d'%idx))
    for variant in range(12):
        b=Mesh()
        col=['blue','tile','rust','sea','blue','blue','sea','tile','blue','rust','rust','tile'][variant]
        w=U(6.3,8.2)
        d=U(7,10.3)
        h=U(5.2,6.8)
        rh=U(3.9,6.7)
        p=at(0,0,0)
        a=variant%4==2
        b.box((0,0,-2.15),w+.3,d+.3,2.38,'grey',0,4)
        b.box((0,0,.04),w,d,h,'country' if variant>=8 else 'side')
        b.q((-w/2,-d/2-.022,.15),(w/2,-d/2-.022,.15),(w/2,-d/2-.022,h),(-w/2,-d/2-.022,h),'country' if variant>=8 else 'house')
        b.box((0,0,h-.24),w+.25,d+.23,.34,'beam')
        if variant<8:
            b.box((0,0,h/2),w+.18,d+.16,.13,'beam')
            for x in [-w/2,w/2]:
                for y in [-d/2,d/2]:b.box((x,y,0),.22,.25,h,'beam')
        gable(b,p+Z*h,w,d,rh,col)
        for s in [-1,1]:
            pos=at(0,s*(d/2+.052),h)
            b.box(pos,.23,.21,rh,'beam')
            b.box(pos+Z*rh*.32,w*.69,.21,.2,'beam')
            for sign in [-1,1]:
                b.bar(pos+xy(0,sign*.39*w),pos+Z*rh*.73,.17,'beam')
            b.box(pos+Z*(rh*.12),.96,.26,1.04,'dark')
            b.box(pos+Z*(rh*.12),.08,.28,1.04,'rim')
        b.box((w*.234,d*.24,h),1,.91,rh*.91,'chalk',0,3)
        b.box((w*.234,d*.24,h+.91*rh),1.22,1.14,.34,'grey')
        if variant in [0,1,3,5,6,8,9]:
            for side in [-1,1]:
                loc=at(w*.312*side,-d*.13,h+.12*rh)
                b.box(loc,w*.31,d*.26,.4*rh,'plaster')
                gable(b,loc+.4*rh*Z,2.45,w*.36,1.74,col,pi/2)
                b.box(loc+EX*w*.158*side+.18*rh*Z,.14,1.18,1.16,'dark')
                b.box(loc+EX*w*.158*side+.18*rh*Z,.17,.1,1.16,'rim')
        if variant in [1,2,4,7,10]:
            b.box((0,-d/2-.6,h*.45),w*.8,1.64,.24,'oak')
            for x in [-w*.36,w*.36]:
                b.box((x,-d/2-1.16,0),.21,.21,h*.46,'beam')
        if a:
            loc=at(-w*.52,-d*.26,-.3)
            tower(b,loc,1.64,h+2,col)
        houses.append(b.data('Maison • %02d'%variant))
    for col in ['blue','rust','sea','blue']:
        b=Mesh()
        tower(b,at(0,0,-2),U(2,2.9),U(12,16),col)
        turrets.append(b.data('Campanile • '+col))
def house(p,group,a=0,s=1,kind=None):
    obj('Gabled house',houses[kind] if kind is not None else pick(houses[:8]),group,p,a,s)
def plant(p,group,h=9,lod=False,idx=None):
    i=idx if idx!=None else (random.randrange(4) if lod else random.randrange(4,7))
    obj('Oak',trees[i],group,p,U(0,tau),h)
def turret(p,group,s):
    obj('Watchtower',pick(turrets),group,p,U(0,pi),s)
def tuft(b,p,w,h,k,a=0,tilt=0):
    x=xy(a,w*.5)
    up=Z*h*cos(tilt)+xy(a+pi/2,h*sin(tilt))
    b.q(p-x,p+x,p+x+up,p-x+up,k)
def bush(b,p,r):
    # Draw the same values as the card version so later placement stays unchanged.
    a=U(0,pi)
    k=pick(['leaf0','leaf1','leaf2','leaf3'])
    tilt=[U(-.39,.39) for j in range(3)]
    fo.bush(b,p-Z*r*.12,r,hash((a,k,tilt[0])))
def crown(ends):
    b=Mesh()
    for j,(p,q) in enumerate(ends):
        v=q-p
        axis=Z.rotation_difference(v.normalized())
        obj('Oak graft',trees[4+j%3],CROWN,p,axis.to_euler(),v.length*U(1.08,1.55))
        for i in range(9):
            m=q+xy(U(0,tau),U(8,41),U(0,45))
            r=U(15,32)
            k=pick(['leaf0','leaf1','leaf2','leaf1'])
            tilts=[(U(0,pi),U(.45,1.55)) for j in range(3)]
            rng=random.Random(hash((j,i,r)))
            fo.clump(b,m+Z*r*.12,r*1.08,int(k[-1])%2,220,rng,1,rng.uniform(.56,.72),.27)
    b.make('Fine crown clumps',CROWN)
def climbing():
    for high in [False,True]:
        b=Mesh()
        group=HALO if high else HOME
        n=129 if high else 570
        t=0
        k=0
        while t < (tau if high else 18.94):
            r,a,z,w=(loop if high else avenue)(t)
            scale=(1 if high else (.81+.39*exp(-t/4)))*U(.88,1.23)
            def pt(off,dx=0,dz=0):
                # Follow the actual curve instead of a horizontal tangent plane.
                da=dx/max(1,r+off)
                curve=loop if high else avenue
                t1=t+da/(1 if high else tau)
                rr,aa,zz,ww=curve(t1)
                return xy(aa,rr+off,zz+dz)
            if k%9==0:
                turret(pt(-14,0,.68),group,U(.82,1.34)*scale)
            elif k%7!=1:
                house(pt(-min(w-4,17.6),0,.78),group,a+pi/2+U(-.33,.33)+pick([0,0,0,pi/2]),scale)
            # Keep the parcel layout stable when widening the upper promenade.
            parcels=34 if high else 14+38*exp(-t/6)
            if parcels>28 and k%3:
                house(pt(-w+3.9,3,1.43),group,a+pi/2+U(-.38,.38),U(.85,1.26))
            if k%3==0:
                plant(pt(-U(11.2,13.4),U(4.8,7.8),.45),GREEN,scale*U(4.5,9.4),True)
            if parcels>23:plant(pt(-w+7,0,1),GREEN,U(8,14),True)
            for i in range(5):
                bush(b,pt(-U(1.19,1.76),U(-7,7),.26),U(.32,.69))
            for i in range(3):
                bush(b,pt(-U(10.4,12.1),U(-7,7),.46),U(.63,1.41))
            if k%3==0:
                for i in range(4):
                    drop=U(1.6,4.8); vw=U(1.5,2.9); vh=U(3.8,6)
                    fo.vine(b,pt(.24,i*.47,-drop),vw,vh,a+pi/2,hash((k,i,drop)))
            spacing_r=r if high else r-18*smooth((t-11)/7)
            t+=U(10.95,13.62)*scale/((spacing_r-10)*(1 if high else tau))
            k+=1
        b.make('Hanging orchard • '+str(int(high)),GREEN)
        print('Plots',k,flush=True)
    b=Mesh()
    for i in range(18):
        a=i*tau/18
        for j in range(7):
            r=U(81,164)
            p=xy(a+.067*sin(r*.09),r)
            p.z=grassland(p.x,p.y)-.5+max(0,137-r)*.37
            bush(b,p,U(2,6))
            if j%3==0:plant(p,BASIN,U(6,12),True)
    b.make('Root scrub',BASIN)
def town():
    b=Mesh()
    for row,v in enumerate([-327,-302,-277,-247,-218,-190,-164,-144]):
        for i in range(-7,8):
            y=v+U(-7,7)
            x=19*i+U(-4,4)+7*(row%2)
            if abs(x-25*sin(y*.026))<11:continue
            z=grassland(x,y)
            p=at(x,y,z)
            if row<2 and abs(x)<26:continue
            if row<2 and abs(x)>52:continue
            if (row+i)%8==0:turret(p,BASIN,U(.80,1.15))
            elif (row+i)%4:house(p,BASIN,U(-.9,.9),U(.82,1.26))
            plant(p+xy(U(0,tau),8,-.66),BASIN,U(4.5,9.3),row>3)
            for j in range(4):
                g=p+xy(U(0,tau),U(5,12))
                g.z=grassland(g.x,g.y)
                bush(b,g,U(1,3.1))
    for y in range(-333,-135,2):
        for s in [-1,1]:
            x=25*sin(y*.026)+s*5
            z=grassland(x,y)
            bush(b,at(x,y,z),U(.48,1.66))
            tuft(b,at(x,y,z+.13),3.4,1.2,'flowers',U(-1,1))
    for s in [-1,1]:
        for j in range(3):
            x=s*(14+8*j)
            y=-344+j*10
            house(at(x,y,grassland(x,y)-.45),BASIN,-s*.7,1.44)
            plant(at(s*(14+9*j),y-6,grassland(x,y)),BASIN,16)
    b.make('Parterres',BASIN)
def lookout_frame():
    b=Mesh()
    base=29.72
    for i in range(28):b.box((0,-363.8+.31*i,base-.22),19,.292,.22,'oak',0,3.4)
    for y in [-365.2,-355.38]:
        for i in range(-15,16):
            p=at(.61*i,y,base)
            b.box(p,.118,.12,1.13,'oak')
            b.box(p+Z*.77,.17,.16,.13,'beam')
            b.box(p+Z*.12,.14,.16,.26,'beam')
        b.box((0,y,base+.04),19,.18,.17,'beam',0,3.5)
        b.box((0,y,base+1.1),19,.23,.158,'oak',0,3.5)
    for s in [-1,1]:
        b.box((s*9.4,-362.5,base-14),.62,.7,34,'oak',0,4)
        b.bar((s*9.4,-362.5,base+11),(s*7.9,-362.5,base+21),.42,'oak')
        for i in range(4):
            b.box((s*(10.1+.92*i),-358,base+20),.32,5,.5,'oak')
            # Shrubs grow along the connected timber shelf.
            bush(b,at(s*(8.9+U(-.16,.17)),-359.5+i*1.0+U(-.18,.18),base+U(12.92,13.18)),U(.68,.88))
        b.bar((s*9.4,-362.5,base+10),(s*8.9,-359.5,base+12.9),.24,'oak')
        b.bar((s*8.9,-362.5,base+12.9),(s*8.9,-355.6,base+12.9),.3,'oak')
        b.bar((s*8.9,-358.2,base+12.9),(s*9.9,-358.2,base+20.2),.29,'beam')
        b.bar((s*8.9,-358.2,base+12.9),(s*5.2,-358.2,base+16),.24,'oak')
        b.bar((s*5.2,-358.2,base+16),(0,-358.2,base+18),.28,'oak')
        b.bar((s*8.9,-355.85,base+12.9),(s*9.9,-355.85,base+20.2),.22,'beam')
        rng=random.Random(8832+s)
        for i in range(13):
            u=i/12
            p=at(s*(8.9-u*3.7),-358.2,base+12.9+u*3.1)
            fo.clump(b,p,.57+rng.random()*.46,i%3,82,rng,1,.87,.31)
            if i%2:continue
            length=rng.uniform(1.3,3.8)
            old=p
            for j in range(1,13):
                t=j/12
                q=p+at(.17*sin(7*t+i),.12*cos(6*t+i),-length*t)
                b.bar(old,q,.041,'bark')
                for side in (-1,1):
                    n=V((rng.uniform(-.36,.36),-.88,rng.uniform(-.39,.46))).normalized()
                    pos=q+at(side*.07,0,.02)
                    fo.leaf(b,pos,n,rng.uniform(.19,.35)*(1-.38*t),'fol%d%d'%(i%3,1+rng.randrange(3)),rng,n)
                old=q
    return b

def deck():
    base=29.72
    lookout_frame().make('Balcony • south watch',DECK)
    person(at(2.67,-355.99,base),DECK,.43,1.12)
def person(p,group,a,size,ride=False):
    b=Mesh()
    for s in [-1,1]:
        b.bar((s*.102,.01,.75),(s*(.32 if ride else .14),.14 if ride else 0,0),.154,'beam')
        b.bar((s*.20,0,1.35),(s*.32,.29,1.05),.147,'oak')
    b.pole((0,0,.67),(0,0,1.47),.245,.218,'blue' if ride else 'oak',9)
    b.pole((0,0,1.415),(0,0,1.7),.134,.139,'beam',10)
    b.pole((0,0,1.69),(0,0,1.79),.136,.043,'beam',10)
    b.pole((0,-.06,.49),(0,0,1.43),.355,.232,'beam' if not ride else 'blue',10)
    b.box((0,0,1.36),.58,.49,.1,'oak')
    b.bar((.33,-.16,.04),(-.32,-.31,1.33),.085,'beam')
    b.bar((-.30,-.32,1.28),(-.48,-.32,1.62),.075,'brass')
    b.bar((-.43,-.31,1.16),(-.16,-.31,1.37),.065,'brass')
    b.make('Pilgrim',group,p,a,size)
def vale(u,v,dz=0):
    return at(X+u,Y+v,grassland(X+u,Y+v)+dz)
def hillside():
    b=Mesh()
    for i,(x,y,s,a) in enumerate([(-20.7,65,.925,.59),(22.8,72,.98,-.66),(-34,93,.88,.23),(-29,104,.73,-.3),(-24,111,.94,.3),(48,132,1.12,.58),(-71,176,.9,.5),(12,193,.84,1.12),(19,199,.81,-.5),(34,211,1,.19),(-69,223,.77,.3)]):
        house(vale(x,y,-.1),FARM,a,s,[9,8,10,11,2,9,8,11,1,8,3][i])
        for j in range(3):
            f=x+copysign(U(4,12),x)
            g=y+U(-4,11)
            plant(vale(f,g,-.27),PLANT,U(5.9,9.6))
        for j in range(11):
            f=x+U(-7,7)
            g=y+U(-7,7)
            bush(b,vale(f,g),U(.81,2.18))
    for j in range(26):
        x=U(-126,116);y=U(80,242)
        if abs(x)<85 and y>153 or abs(x)<50 and y<175:continue
        for k in range(random.randrange(1,6)):
            plant(vale(x+U(-4,4),y+U(-6,6),-.23),PLANT,U(5,14),True)
    for radius,z,count in [(95,0,21),(67,48,27),(39,61.8,18)]:
        for j in range(count):
            a=j*tau/count
            p=xy(a,radius)+at(X+49,Y+302,z)
            if radius>90:p.z=grassland(p.x,p.y)
            if j%3:
                house(p,KEEP,a+pi/2+U(-.39,.39),U(.74,1.16) if radius>90 else U(1.22,1.85))
            if j%4==0 and radius<90:turret(p,KEEP,U(1.27,2.02))
            plant(p+xy(a+pi/2,5),PLANT,U(3.5,8.2),True)
    for i in range(12):
        r=U(83,102)
        p=xy(U(0,tau),r)+at(X+49,Y+302,0)
        p.z=grassland(p.x,p.y)
        plant(p,PLANT,U(5,9))
    for i in range(28):
        x=U(-125,-73);y=U(190,271)
        plant(vale(x,y),PLANT,U(6,12),True)
    b.make('Cottage kitchen gardens',PLANT)
def fence(b,points,h):
    for i,p in enumerate(points):
        w=U(.068,.092)*h
        b.pole(p-Z*.21,p+Z*(h*U(1.03,1.19)),w,.78*w,'oak',6,1.7)
        if i:
            for z in [.37,.87]:
                b.bar(prev+Z*z*h,p+Z*z*h,.085*h,'oak',.113*h)
        prev=p
def crops():
    b=Mesh()
    fence(b,[vale(1.49+.13*v+.23*sin(v*.34),v) for v in np.arange(6.4,28,1.92)],1.19)
    for j in range(8):
        y=U(50,200)
        x=(track(y)+U(4,19)) if j%2 else track(y)-U(27,55)
        fence(b,[vale(x+t,y+t*.34+1.62*sin(t*.22)) for t in range(0,33,3)],1.18)
    b.make('Split rail',FIELD)
    for low,high,step,w in [(1,14,.266,1.05),(14,31,.425,1.45),(31,62,.63,1.82),(62,98,.83,2.8)]:
        b=Mesh()
        for y in np.arange(low,high,step):
            width=y*.438+2.5
            for x in np.arange(-width,width,step):
                f=x+U(-step*.48,step*.48)
                g=y+U(-step*.48,step*.48)
                dist=abs(f-track(g))
                if dist<.86:continue
                if g>52 and sin(f*.168+g*.36)<-.23:continue
                h=U(.76,1.19)*(1+.15*sin(.95*f+.58*g))
                h*=1-.38*smooth((g-19)/22)
                if f>2 and g<26:h*=.68
                flower=dist<1.15+.34*sin(.92*g+f*1.2) or U(0,1)<.064
                if not flower and dist<.84+.59*w:flower=True
                if flower:h*=.48
                p=vale(f,g,-.025)
                k='wheat' if not flower else 'flowers'
                for l in range(2):
                    tuft(b,p,U(.9,1.13)*w*(.68 if flower else 1),h,k,U(-.43,.47)+l*1.43,U(-.18,.12))
        b.make('Wheat • %02d m'%low,CROP)
    b=Mesh()
    for j in range(329):
        v=U(2,39)
        u=track(v)+pick([-1,1])*U(.62,2.24)
        tuft(b,vale(u,v,.08),U(.35,.81),U(.18,.5),'flowers',U(-1,1))
    b.make('Roadside poppies',CROP)
def loadasset(file,samples=(1,)):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(ASSET/file))
    seq=list(bpy.context.selected_objects)
    bank=[]
    for f in samples:
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        arr=[]
        for o in seq:
            if o.type!='MESH':continue
            ev=o.evaluated_get(dg)
            me=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
            me.transform(ev.matrix_world)
            arr.append(me)
        bank.append(arr)
    for o in seq:bpy.data.objects.remove(o,do_unlink=True)
    sc.frame_set(1)
    return bank
def actors():
    print('Importing wildlife',flush=True)
    dr=loadasset('sun.glb',(1,10,18))
    eagle=loadasset('eagle.glb',(2,10,17))
    def stamp(dat,name,group,p,a,s):
        for m in dat:obj(name,m,group,p,a,s)
    for j,(x,y,z,s,roll,yaw) in enumerate([(-42,-248,138,1.82,.25,.43),(61,-192,152,1.56,-.33,-.62),(72,-134,273,1.8,.24,-1.33),(-68,-126,303,1.47,.48,1.73),(48,-227,227,1.29,.49,1.81),(-43,-252,73,1.03,-.53,-1.21)]):
        stamp(dr[j%3],'Sunkeeper',FLY,at(x,y,z),(-.1,roll,yaw),s)
    for j in range(21):
        p=at(X+U(-89,67),Y+U(136,241),U(56,145))
        stamp(pick(eagle),'Kite',HERD,p,(0,U(-.72,.72),U(-2,2)),U(.09,.21))
    for j in range(23):
        p=at(U(-128,123),U(-212,30),U(90,580))
        stamp(pick(eagle),'Kite',FLY,p,(0,U(-.72,.72),U(-2,2)),U(.12,.37))
    for spec,n in [('woolly-sheep',40),('dairy-cow',11),('white-horse',2)]:
        data=loadasset('low-poly-'+spec+'.glb')[0]
        foot=min(v.co.z for m in data for v in m.vertices)
        for j in range(n):
            x,y=pick([(-11,76),(14,81),(-1,112),(28,110),(26,151),(-16,146)])
            x+=U(-7,7);y+=U(-8,8)
            if abs(x-track(y))<2.2:continue
            a=U(0,tau)
            s=U(.56,.78) if spec=='woolly-sheep' else U(1.02,1.37)
            if spec=='white-horse':
                y=35.4+j*1.35
                x=track(y)+(.45 if j==0 else -.51)
                a=pi+.22
                s=1
                person(vale(x,y,.66),HERD,a+pi,1,True)
            stamp(data,spec,HERD,vale(x,y,-foot*s+.038),a,s)
def clouds():
    b=Mesh()
    for x,y,z,w,h in [(-87,-116,67,71,17),(91,-146,44,72,24),(141,-21,148,112,31),(-126,-32,212,142,38),(55,-83,283,86,25),(-77,-117,359,94,24),(133,76,451,181,51),(-168,-21,510,196,73),(35,-60,618,145,25),(-42,-217,84,48,9),(-119,-186,121,84,27),(173,-97,103,103,45),(-94,21,21,182,83)]:
        p=at(x,y,z)
        n=(p-V(city.location)).normalized()
        side=n.cross(Z).normalized()
        up=side.cross(n).normalized()
        b.q(p-side*w*.5,p+side*w*.5,p+side*w*.5+up*h,p-side*w*.5+up*h,'cloud')
    for i in range(12):
        p=xy(tau*i/37,U(430,810),U(7,320))
        tuft(b,p,U(150,356),U(44,134),'cloud',atan2(p.y,p.x)+pi/2)
    ob=b.make('Cloud archipelago',ATM)
    ob.visible_diffuse=ob.visible_glossy=ob.visible_shadow=False
    for frame,hide in [(2,False),(3,True)]:
        ob.hide_render=hide
        ob.keyframe_insert('hide_render',frame=frame)
def finish(scope,ends):
    for name in ['gable','spire','tower','loop','avenue','grassland','track','smooth','river']:
        globals()[name]=scope[name]
    library()
    actors()
    print('Crown',flush=True)
    crown(ends)
    climbing()
    town()
    deck()
    print('Valley',flush=True)
    hillside()
    crops()
    clouds()
    for p,mid,q,i in scope['SKY_PLOTS']:
        for start,end in [(p,mid),(mid,q)]:
            a=atan2((end-start).y,(end-start).x)
            for k in range(1,9):
                pos=start.lerp(end,k/9)
                if k%3:house(pos+xy(a+pi/2,3),HALO,a+pi/2,U(.8,1.2))
                else:plant(pos,HALO,U(8,14),True)
                if k==5:turret(pos+xy(a-pi/2,5),HALO,1.14)
    woodland()
    finish_town()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    sc.frame_set(1)
def woodland():
    if '--cities' in sys.argv:from boroughs import occupies_forest
    random.seed(620)
    b=Mesh()
    for i in range(179):
        x=U(-340,2040)
        y=U(-920,836)
        if hypot(x,y)<315 or hypot(x-X,y-Y-247)<290:continue
        for j in range(49):
            f=random.gauss(x,36)
            g=random.gauss(y,26)
            if '--cities' in sys.argv and occupies_forest(f,g):continue
            if abs(f-river(g))<48 or (abs(f)<170 and -480<g<-94):continue
            if abs(g+188+.22*f-33*sin(f*.013))<12:continue
            if abs(f-X)<152 and g<Y+446:continue
            p=at(f,g,grassland(f,g)-.7)
            h=U(9,24)
            a=U(0,tau)
            fo.grove(b,p,h,hash((round(f,3),round(g,3))))
    b.make('Distant oak woods • LOD',LINK)
    for j in range(74):
        x=U(125,1475)
        if 521<x<687:continue
        y=-188-.22*x+33*sin(x*.013)+pick([-1,1])*U(11,20)
        p=at(x,y,grassland(x,y)-.36)
        if j%9==0:
            for d in [-1,0,1]:
                g=p+EY*(d*14)
                g.z=grassland(g.x,g.y)
                house(g,LINK,U(-pi,pi),U(1,1.56))
        else:plant(p,LINK,U(9,21),True)
def finish_town():
    b=Mesh()
    for i in range(17):
        a=tau*i/17
        v=U(69,137)
        p=xy(a,48,v)
        q=xy(a+.19,104,v*.31)
        f=xy(a+.36,U(138,187),9)
        b.tube([p,p.lerp(q,.54)-Z*(v*.112),q,f],[13,16,12,2],'bark',13,11,.26)
        for j in range(9):
            uv=U(0,1)
            g=q.lerp(f,uv)+xy(a+pi/2,U(-5,5),11-uv*8)
            bush(b,g,U(2.7,5.35))
    b.make('Orchard buttresses',BASIN)
    b=Mesh()
    for s in [-1,1]:
        for j in range(7):
            y=-348+U(-2,3)
            x=s*U(22,26)
            p=at(x,y,grassland(x,y)-4)
            plant(p,DECK,U(12,18),False,4+j%3)
        for j in range(7):
            p=at(s*U(10,15),-360+U(-1,1),U(54,63))
            bush(b,p,U(1.1,2.03))
        for j in range(7):
            p=at(s*U(7.3,9.2),-356+U(-1,1),U(28,31))
            bush(b,p,U(.45,1.39))
        p=at(s*12.1,-357.9,29.6)
        b.bar(p-Z*23,p+Z*29,.6,'oak')
        top=p+Z*30
        b.bar(top,top-EX*s*5,.8,'oak')
        for j in range(6):
            end=top-EX*s*(j*.85)
            b.bar(end-EY*6,end+EY*2,.44,'oak')
        b.bar(p+Z*19,top-EX*s*4.8,.48,'oak')
    b.make('Pergola • grape arbour',DECK)
    b=Mesh()
    for j in range(1230):
        x=U(-52,52)
        y=U(-328,-189)
        if abs(x-25*sin(y*.026))<3:continue
        p=at(x,y,grassland(x,y))
        tuft(b,p,U(2.2,4.6),U(.6,1.2),'flowers',U(-pi,pi))
    b.make('Meadow bloom',BASIN)
    b=Mesh()
    for i in range(23):
        for j in range(5):
            a=U(0,tau)
            offset=at(U(-2.7,2.7),U(-3,3),U(-1.6,1.6))
            p=at(-91+.91*i,-132,188+i*.66)+offset
            b.face([p-EX*.87+Z*.34,p-EY*.29,p+EY*.29],'rim')
            b.face([p+EX*.87+Z*.34,p-EY*.29,p+EY*.29],'rim')
    b.make('Swifts',FLY)
    b=Mesh()
    for i in range(470):
        v=U(3,20)
        u=track(v)+pick([-1,-1,1])*U(.83,2.11)
        p=vale(u,v,.034)
        a=U(-1.1,1.1)
        tuft(b,p,U(.56,1.27),U(.29,.79),'flowers',a)
    b.make('Cornflowers',CROP)
