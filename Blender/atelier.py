"""Windrest | Aeralis     Z up, metres. Run through Blender with -P world.py."""
import bpy, sys, random, json, os, time
import numpy as np
from math import *
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
OUT=Path(__file__).resolve().parent
ASSET=OUT.parent/'public'/'world'
DETAIL='--mass' not in sys.argv
random.seed(172)
U=random.uniform
pick=random.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Aeralis • 风栖之境'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
bpy.context.preferences.filepaths.save_version=0
sc.render.engine='CYCLES'
sc.cycles.samples=24
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=1
sc.cycles.transparent_max_bounces=10
sc.cycles.sample_clamp_indirect=2.5
sc.render.resolution_percentage=100
sc.render.resolution_x=900
sc.render.resolution_y=1600
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.use_persistent_data=True
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=0.08
sc.world=bpy.data.worlds.new('Skylight')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.47,.71,.94,1)
bg.inputs[1].default_value=1.05
groups={}
def layer(name):
    if name not in groups:
        c=groups[name]=bpy.data.collections.new(name)
        sc.collection.children.link(c)
        c.color_tag='COLOR_%02d'%(1+int(name[:2])%8)
    return groups[name]
def obj(name,data,group,pos=(0,0,0),a=0,s=1):
    o=bpy.data.objects.new(name,data)
    layer(group).objects.link(o)
    o.location=pos
    o.rotation_euler=(0,0,a) if isinstance(a,(float,int)) else a
    o.scale=(s,s,s) if isinstance(s,(float,int)) else s
    return o
RIG='00 • Cameras & Sun'
ATM='01 • Sky & cloud sea'
MAP='02 • Watershed'
CORE='10 • Elder oak | trunk and roots'
CROWN='11 • High canopy'
HELIX='12 • Ascending avenue'
HALO='13 • Skyward viaduct'
BASIN='14 • Root district'
HOME='15 • Tree town'
GREEN='16 • Hanging gardens'
DECK='17 • Lookout'
FLY='18 • Dragon flights'
FIELD='20 • Golden vale'
KEEP='21 • Bastion'
ABBEY='22 • High abbey'
FARM='23 • Homesteads'
PLANT='24 • Village woodland'
CROP='25 • Wheat & wildflowers'
HERD='26 • Wayfarers & herds'
LINK='30 • Pilgrim road'
X,Y=1540,-745
def cam(name,loc,pitch,fov,yaw=0):
    data=bpy.data.cameras.new(name)
    data.sensor_fit='VERTICAL'
    data.sensor_height=36
    data.lens=18/tan(radians(fov)/2)
    data.clip_start=.12
    data.clip_end=16000
    data.passepartout_alpha=1
    return obj(name,data,RIG,loc,(radians(90+pitch),0,radians(yaw)))
city=cam('01  •  Skyroot / 树心城',(0,-368,33),30,98)
field=cam('02  •  Windplain / 麦风原野',(X,Y,3.4),8,69)
vista=cam('03  •  Divide / 两城全景',(833,-2350,1000),-13.2,38,2)
sc.camera=city
for f,c in [(1,city),(2,field),(3,vista)]:
    mk=sc.timeline_markers.new(c.name,frame=f)
    mk.camera=c
sc.frame_start=1
sc.frame_end=3
sun=bpy.data.lights.new('Late morning','SUN')
sun.energy=6.6
sun.angle=.046
sun.color=(1,.862,.675)
sunob=obj('Southwest • 10am',sun,RIG)
sunob.rotation_euler=V((1,.62,-.86)).to_track_quat('-Z','Y').to_euler()
M={}
def mat(name,tex=None,col=(1,1,1),cut=False,emit=0,haze=True):
    m=M[name]=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=tuple(min(1,x*.76) for x in col)+(1,)
    tree=m.node_tree
    N=tree.nodes
    N.clear()
    join=tree.links.new
    def node(t,x,y):
        n=N.new('ShaderNode'+t)
        n.location=(x,y)
        return n
    im=None
    if tex:
        im=node('TexImage',-1080,310)
        im.image=bpy.data.images.load(str(ASSET/tex),check_existing=True)
        if cut: im.extension='CLIP'
    color=None
    if im:
        color=im.outputs[0]
        if col!=(1,1,1):
            mix=node('MixRGB',-780,340)
            mix.blend_type='MULTIPLY'
            mix.inputs[0].default_value=1
            mix.inputs[2].default_value=(*col,1)
            join(color,mix.inputs[1])
            color=mix.outputs[0]
    bs=node('BsdfDiffuse' if not emit else 'Emission',-490,260)
    if color: join(color,bs.inputs[0])
    else: bs.inputs[0].default_value=(*col,1)
    if emit: bs.inputs[1].default_value=emit
    surface=bs.outputs[0]
    if haze:
        dist=node('CameraData',-1100,-200)
        mr=node('MapRange',-830,-155)
        mr.inputs[1].default_value=6
        mr.inputs[2].default_value=1880
        mr.inputs[3].default_value=0
        for frame,fog in [(1,.66),(2,1.0),(3,.24)]:
            mr.inputs[4].default_value=fog
            mr.inputs[4].keyframe_insert('default_value',frame=frame)
        join(dist.outputs['View Distance'],mr.inputs[0])
        lp=node('LightPath',-1090,-490)
        mul=node('Math',-500,-150)
        mul.operation='MULTIPLY'
        join(mr.outputs[0],mul.inputs[0])
        join(lp.outputs['Is Camera Ray'],mul.inputs[1])
        mist=node('Emission',-490,60)
        mist.inputs[0].default_value=(.267,.458,.626,1)
        mix=node('MixShader',-225,220)
        join(mul.outputs[0],mix.inputs[0])
        join(surface,mix.inputs[1])
        join(mist.outputs[0],mix.inputs[2])
        surface=mix.outputs[0]
    if cut and im:
        transparent=node('BsdfTransparent',-100,-150)
        mix=node('MixShader',145,250)
        alpha=im.outputs[1]
        if name=='cloud':
            density=node('Math',-570,-250)
            density.operation='MULTIPLY'
            density.inputs[1].default_value=.64
            join(alpha,density.inputs[0])
            alpha=density.outputs[0]
        join(alpha,mix.inputs[0])
        join(transparent.outputs[0],mix.inputs[1])
        join(surface,mix.inputs[2])
        surface=mix.outputs[0]
    join(surface,node('OutputMaterial',435,260).inputs[0])
    return m
mat('chalk','wall.webp',(1.26,1.32,1.36))
mat('rim','plaster.webp',(1.27,1.27,1.12))
mat('grey','wall.webp',(.63,.72,.79))
mat('path','cobble.jpg',(1.48,1.35,1.15))
mat('loam','grass.jpg',(1.8,1.47,1.13))
mat('bark','bark.jpg',(.94,.86,.67))
mat('oak','wood.jpg',(.51,.38,.28))
mat('beam',None,(.083,.044,.034))
mat('dark',None,(.021,.035,.052))
mat('brass',None,(.91,.52,.11))
mat('red',None,(.56,.045,.016))
mat('blue','blue.webp',(.32,.43,.61))
mat('sea','blue.webp',(.6,1.05,.91))
mat('rust','rust.webp')
mat('tile','tile.webp')
for key in ('house','country','side','plaster','abbey'):mat(key,key+'.webp')
for i,c in enumerate([(.61,1.33,.64),(.82,1.42,.62),(1.27,1.68,.8),(1.6,1.4,.72),(.56,.85,.52),(.77,1.08,.76)]):
    mat('sod'+str(i),'meadow.jpg',c)
for i,c in enumerate([(.34,.56,.44),(.58,.79,.36),(.78,1.0,.63),(.9,1.13,.64)]):
    mat('leaf'+str(i),'leaves.webp',c,True)
mat('flowers','flowers.webp',(1.08,1.13,.93),True)
mat('wheat','wheat.webp',(1.19,1.26,.96),True)
mat('sky','sky.webp',(.58,.718,.866),False,1.88,False)
mat('cloud','cloud.webp',(1,1,1),True,1.38,False)
Z=V((0,0,1))
EX=V((1,0,0))
EY=V((0,1,0))
def xy(a,r=1,z=0):return V((r*cos(a),r*sin(a),z))
def at(x,y,z):return V((x,y,z))
def perp(d):
    return d.cross(Z if abs(d.z)<.90 else EX).normalized()
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.uv=[];self.m=[];self.slots={};self.n={}
    def face(self,pts,k,uv=None,normals=None):
        i=len(self.v)
        self.v.extend(pts)
        if normals is not None:
            for j,nv in enumerate(normals):self.n[i+j]=nv
        self.f.append(tuple(range(i,len(self.v))))
        self.m.append(self.slots.setdefault(k,len(self.slots)))
        self.uv.extend(uv if uv is not None else [(0,0),(1,0),(1,1),(0,1)][:len(pts)])
    def q(self,a,b,c,d,k,w=1,h=1,u=0,v=0):
        self.face((a,b,c,d),k,((u,v),(u+w,v),(u+w,v+h),(u,v+h)))
    def box(self,p,x,y,z,k,a=0,t=0):
        p=V(p)
        f=xy(a,x*.5)
        g=xy(a+pi*.5,y*.5)
        self.solid([p-f-g,p+f-g,p+f+g,p-f+g],Z*z,k,t)
    def solid(self,base,ht,k,t=0):
        top=[v+ht for v in base]
        for i in range(4):
            j=(i+1)%4
            self.q(base[i],base[j],top[j],top[i],k,(base[i]-base[j]).length/t if t else 1,ht.length/t if t else 1)
        self.q(*top,k,(base[0]-base[1]).length/t if t else 1,(base[0]-base[3]).length/t if t else 1)
        self.q(*reversed(base),k)
    def bar(self,p,q,w,k,d=None):
        p,q=V(p),V(q)
        h=q-p
        if h.length<.001:return
        u=perp(h.normalized())*w*.5
        v=h.cross(u).normalized()*(d or w)*.5
        self.solid([p-u-v,p+u-v,p+u+v,p-u+v],h,k)
    def pole(self,p,q,r,b,k,n=10,t=5):
        self.tube([V(p),V(q)],[r,b],k,n,t)
    def tube(self,pts,rs,k,n=12,t=5,rough=0):
        v=0
        for j,(p,r) in enumerate(zip(pts,rs)):
            d=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
            if j==0:u=perp(d)
            v2=d.cross(u).normalized()
            u=v2.cross(d).normalized()
            ring=[]
            for i in range(n):
                a=tau*i/n
                dr=r*(1+rough*(.53*sin(7*a+j*.27)+.37*sin(11*a-j*.14)+.28*cos(3*a+.34*j)))
                ring.append(p+dr*(u*cos(a)+v2*sin(a)))
            if j:
                dv=(pts[j]-pts[j-1]).length/t
                du=max(rs)/t*tau/n
                for i in range(n):
                    a=(i+1)%n
                    self.q(prev[i],prev[a],ring[a],ring[i],k,du,dv,i*du,v)
                v+=dv
            if j in (0,len(pts)-1):
                for i in range(n):
                    a=(i+1)%n
                    self.face((ring[i],ring[a],p) if j else (ring[a],ring[i],p),k)
            prev=ring
    def data(self,name):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for k in self.slots:me.materials.append(M[k])
        me.polygons.foreach_set('material_index',np.asarray(self.m,dtype=np.int32))
        me.uv_layers.new().data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32).ravel())
        me.update()
        if self.n:
            # Foliage carries radial normals; every other face keeps its flat normal.
            flat=[None]*len(self.v)
            for poly in me.polygons:
                for vi in poly.vertices:flat[vi]=poly.normal.copy()
            me.shade_smooth()
            me.normals_split_custom_set_from_vertices([self.n.get(i,flat[i]) for i in range(len(self.v))])
        return me
    def make(self,name,group,*args):
        if self.f:return obj(name,self.data(name),group,*args)
def backdrop():
    b=Mesh()
    def point(a,z):return at(700,-550,0)+at(9200*sin(a)*cos(z),9200*cos(a)*cos(z),9200*sin(z))
    for i in range(-96,96):
        a=i*pi/96
        for j in range(-12,46):
            z=j*.035
            z1=(j+1)*.035
            v=lambda h:max(.01,min(.998,(h+.116)/1.072))
            u=lambda x:1-abs(((.256+x/2.25)%2)-1)
            aa=a+pi/96
            def uv(x,h):
                t=min(1,max(0,(h-.93)/.63))
                return ((1-t)*u(x)+t*.56,v(h))
            b.face([point(a,z),point(aa,z),point(aa,z1),point(a,z1)],'sky',[uv(a,z),uv(aa,z),uv(aa,z1),uv(a,z1)])
    sky=b.make('Stratosphere • summer',ATM)
    sky.visible_shadow=sky.visible_diffuse=sky.visible_glossy=False
    sky.hide_select=True
backdrop()
