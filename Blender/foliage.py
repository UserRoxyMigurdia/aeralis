"""Geometric foliage: opaque leaf clumps in place of alpha-cut leaf cards.

Every crown is a set of clumps. A clump hides a small dark core inside two
overlapping shells of broad folded two-triangle leaves pointing outwards.
Tones are chosen per leaf from its facing (sky-lit tops, shaded undersides),
so silhouettes and light come from real geometry and survive the glTF / UE
trip as plain opaque materials without textures.

All randomness is local. The scene layout, which draws from the shared
`random` stream, stays identical to the card version.
"""
from atelier import *

SUN=V((-1,-.62,.86)).normalized()
# Four palettes (spring oak, summer oak, olive, sunlit lime), dark core to lit tip.
PALETTES=[
    [(.024,.068,.026),(.068,.165,.042),(.160,.305,.064),(.355,.495,.125)],
    [(.020,.062,.032),(.054,.145,.048),(.128,.268,.072),(.285,.435,.118)],
    [(.032,.066,.024),(.090,.168,.038),(.195,.295,.066),(.405,.475,.142)],
    [(.026,.074,.022),(.078,.182,.036),(.185,.340,.058),(.425,.545,.138)]]
READY=False
def materials():
    global READY
    if READY:return
    READY=True
    for p,tones in enumerate(PALETTES):
        for t,c in enumerate(tones):
            m=mat('fol%d%d'%(p,t),None,c)
            m.use_backface_culling=False
            # Backlit leaves glow a little in Cycles; export.py keeps the diffuse colour.
            tree=m.node_tree
            diff=next(n for n in tree.nodes if n.type=='BSDF_DIFFUSE')
            out=diff.outputs[0].links[0].to_socket
            tr=tree.nodes.new('ShaderNodeBsdfTranslucent')
            tr.inputs[0].default_value=(c[0]*1.18,c[1]*1.15,c[2]*.72,1)
            mix=tree.nodes.new('ShaderNodeMixShader')
            mix.inputs[0].default_value=.12+.035*t
            tree.links.new(diff.outputs[0],mix.inputs[1])
            tree.links.new(tr.outputs[0],mix.inputs[2])
            tree.links.new(mix.outputs[0],out)
def tone(n,height,rng):
    """0 core … 3 sky-lit, from the leaf normal and its height in the clump."""
    light=.55*n.dot(SUN)+.45*n.z+.35*height+rng.uniform(-.22,.22)
    return 3 if light>.52 else 2 if light>.02 else 1
# Unit icosphere, subdivided once or twice, cached.
_ICO={}
def icosphere(level):
    if level in _ICO:return _ICO[level]
    t=(1+sqrt(5))/2
    v=[V(p).normalized() for p in [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]]
    f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(level):
        mid={}
        def m(a,b):
            k=(min(a,b),max(a,b))
            if k not in mid:
                mid[k]=len(v)
                v.append((v[a]+v[b]).normalized())
            return mid[k]
        g=[]
        for a,b,c in f:
            ab,bc,ca=m(a,b),m(b,c),m(c,a)
            g+=[(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]
        f=g
    _ICO[level]=(v,f)
    return _ICO[level]
def tri(b,pts,key,uv,nrm):
    """Wind each triangle with its shading normal, or Cycles shades it from behind."""
    a,bb,c=pts
    if (bb-a).cross(c-a).dot(nrm[0]+nrm[1]+nrm[2])<0:
        pts=(a,c,bb);uv=(uv[0],uv[2],uv[1]);nrm=(nrm[0],nrm[2],nrm[1])
    b.face(pts,key,uv,nrm)
def leaf(b,p,n,size,key,rng,radial):
    """A folded leaf: tapered base, two flanks and tip, creased along the midrib.
    It is shaded with the clump's radial normal blended with its own facing."""
    t=perp(n)
    t.rotate(Matrix.Rotation(rng.uniform(0,tau),3,n))
    s=n.cross(t)
    tip=p+t*size+n*(-.24*size)
    base=p-t*size*.22
    fold=n*(.15*size)
    left=p+t*size*.41+s*size*.245-fold
    right=p+t*size*.41-s*size*.245-fold
    w=(radial*2.4+n).normalized()
    tri(b,(base,left,tip),key,[(.5,0),(0,.4),(.5,1)],(w,w,w))
    tri(b,(base,tip,right),key,[(.5,0),(.5,1),(1,.4)],(w,w,w))
def clump(b,c,r,palette=0,leaves=None,rng=None,core=0,squash=.82,size=.44):
    """Add one clump of radius r around c. Geometry goes into b."""
    rng=rng or random.Random(hash((round(c.x,2),round(c.y,2),round(c.z,2))))
    pal='fol%d'%(palette%4)
    verts,faces=icosphere(core)
    k1,k2,k3=rng.uniform(1.6,3.1),rng.uniform(1.8,3.6),rng.uniform(0,tau)
    def shell(d,scale=1):
        bump=1+.16*sin(k1*d.x+k3)*cos(k2*d.y)+.11*sin(k2*d.z*1.7+k3)+.057*cos(8*d.x+5*d.y-3*d.z)
        q=V((d.x*r*bump*scale,d.y*r*bump*scale,d.z*r*bump*scale*squash))
        if q.z<-r*.42:q.z=-r*.42+(q.z+r*.42)*.35
        return c+q
    def radial(d):
        return V((d.x,d.y,d.z/squash+.25)).normalized()
    # Recessed dark core fills deep gaps without showing through as a bald sphere.
    pts=[shell(d,.78 if core else .68) for d in verts]
    for a,bb,cc in faces:
        mid=(verts[a]+verts[bb]+verts[cc]).normalized()
        light=.55*mid.dot(SUN)+.45*mid.z
        key=pal+('1' if light>.35 else '0')
        tri(b,(pts[a],pts[bb],pts[cc]),key,[(0,0),(1,0),(.5,1)],(radial(verts[a]),radial(verts[bb]),radial(verts[cc])))
    n=leaves if leaves is not None else int(40+30*core)
    golden=pi*(3-sqrt(5))
    for i in range(n):
        z=1-2*(i+.5)/n
        if z<-.72 and rng.random()<.55:continue
        ring=sqrt(max(0,1-z*z))
        a=golden*i+rng.uniform(-.35,.35)
        d=V((cos(a)*ring,sin(a)*ring,z+rng.uniform(-.08,.08))).normalized()
        inner=(i%3==0)
        p=shell(d,rng.uniform(.70,.86) if inner else rng.uniform(.86,1.04))
        normal=(d*1.4+V((rng.uniform(-.5,.5),rng.uniform(-.5,.5),rng.uniform(-.1,.6)))).normalized()
        t=tone(normal,(z+1)/2,rng)
        if inner:t=min(2,t)
        leaf(b,p,normal,r*size*rng.uniform(.78,1.22),pal+str(t),rng,radial(d))
def crown_from_cards(b,pts,size,palette,seed,cell):
    """Cluster EZ Tree leaf-card centres into clumps on a voxel grid."""
    rng=random.Random(seed)
    cells={}
    for p in pts:
        key=(floor(p.x/cell),floor(p.y/cell),floor(p.z/cell))
        cells.setdefault(key,[]).append(p)
    for key in sorted(cells):
        group=cells[key]
        c=sum(group,V())/len(group)
        r=cell*rng.uniform(.82,1.04)*min(1.22,.84+.05*len(group))
        clump(b,c,r,palette,int(74+min(len(group),10)*3.9),rng,1,rng.uniform(.70,.88),size)
    return len(cells)
def bush(b,p,r,seed):
    """Low shrub: 2-3 tight overlapping leafy sub-clumps sitting on the ground."""
    rng=random.Random(seed)
    pal=rng.randrange(4)
    clump(b,p+Z*r*.34,r*.66,pal,34,rng,0,.76,.315)
    a=rng.uniform(0,tau)
    q=p+xy(a,r*.48,r*.20)
    clump(b,q,r*.46,pal,22,rng,0,.76,.315)
    if r>1.6:
        q2=p+xy(a+rng.uniform(1.8,2.9),r*.52,r*.18)
        clump(b,q2,r*.46,pal,22,rng,0,.76,.315)
def vine(b,p,w,h,a,seed):
    """Cascading greenery along the spiral avenue edges: 8 folded leaves draping down."""
    rng=random.Random(seed)
    pal='fol%d'%(1 if rng.random()<.65 else 0)
    out=xy(a)
    side=xy(a+pi/2)
    for i in range(8):
        t=i/7
        pos=p+side*rng.uniform(-w*.25,w*.25)-Z*(t*h*.85)+out*rng.uniform(.02,.28)
        n=(out+V((rng.uniform(-.35,.35),rng.uniform(-.35,.35),rng.uniform(-.55,-.1)))).normalized()
        rad=(out*.9-Z*.2).normalized()
        size=max(.35,w*.34*rng.uniform(.8,1.25))
        leaf(b,pos,n,size,pal+('2' if t<.45 else '1'),rng,rad)
def grove(b,p,h,seed):
    """Distant woodland tree: short bark trunk + 3 cohesive oak puffs (75 tris total)."""
    rng=random.Random(seed)
    pal='fol%d'%rng.randrange(4)
    b.pole(p-Z*.4,p+Z*h*.48,h*.055,h*.032,'bark',5,4)
    crown_c=p+Z*h*.64
    a=rng.uniform(0,tau)
    puffs=[
        (crown_c,h*.30,.84),
        (crown_c+xy(a,h*.18,h*.04),h*.23,.82),
        (crown_c+xy(a+rng.uniform(2.2,3.4),h*.14,h*.14),h*.20,.88)]
    verts,faces=icosphere(0)
    for c,r,sq in puffs:
        k=rng.uniform(0,tau)
        pts=[c+V((d.x*r,d.y*r,d.z*r*sq))*(1+.14*sin(3*d.x+k)*cos(3*d.y-k)) for d in verts]
        rad=[(pt-crown_c+Z*h*.15).normalized() for pt in pts]
        for ia,ib,ic in faces:
            n=(rad[ia]+rad[ib]+rad[ic]).normalized()
            light=.55*n.dot(SUN)+.45*n.z
            key=pal+('2' if light>.62 else '1' if light>.04 else '0')
            tri(b,(pts[ia],pts[ib],pts[ic]),key,[(0,0),(1,0),(.5,1)],(rad[ia],rad[ib],rad[ic]))
