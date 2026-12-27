"""Check the centre and shoulders of the entire climb against structural meshes."""
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
scene=bpy.context.scene
roads=sorted([o for o in scene.objects if o.name.startswith('Helix')],key=lambda o:o.name)
assert len(roads)==19
rays=[]
last=None
for o in roads+[scene.objects['Crown ring']]:
    me=o.data
    path=me.materials.find('path')
    faces=[p for p in me.polygons if p.material_index==path]
    assert len(faces) in (640,912), (o.name,len(faces))
    assert min(p.normal.z for p in faces)>.77
    first=me.vertices[faces[0].vertices[1]].co
    if last is not None and o in roads:assert (last-first).length<.01
    last=me.vertices[faces[-1].vertices[-1]].co
    for n in range(0,len(faces),2):
        a,b=[me.vertices[k].co for k in faces[n].vertices[:2]]
        for f in (.24,1,1.76):rays.append((o.name,a.lerp(b,f)))
    if o not in roads:assert (last-first).length<.01
print('UPWARD, JOINED',len(rays),'samples',flush=True)
obstructions={}
for ob in scene.objects:
    if ob.type!='MESH' or not ob.name.startswith(('Heartwood','Seventeen','Outer ring','Living buttress','Skyway','Outer pier','Valley','Orchard buttresses')):continue
    tree=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
    m=ob.matrix_world.inverted()
    c=Counter()
    for key,p in rays:
        if tree.ray_cast(m@(p+Vector((0,0,.13))),Vector((0,0,1)),3.5)[0] is not None:c[key]+=1
    if c:obstructions[ob.name]=dict(c)
assert not obstructions,obstructions
# Test the actual facades, including protruding eaves. The KD-tree culls
# houses far from the path and the BVH is shared by all copies of each kit.
from mathutils.kdtree import KDTree
kd=KDTree(len(rays))
for n,(_,v) in enumerate(rays):kd.insert(v,n)
kd.balance()
cache={}
for ob in scene.objects:
    if ob.type!='MESH' or not ob.name.startswith(('Gabled house','Watchtower')):continue
    if ob.data not in cache:cache[ob.data]=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
    m=ob.matrix_world.inverted()
    for _,n,_dist in kd.find_range(ob.matrix_world.translation,20):
        label,v=rays[n]
        hit=cache[ob.data].ray_cast(m@(v+Vector((0,0,.08))),Vector((0,0,1)),3.7/ob.scale.z)
        assert hit[0] is None,(ob.name,label,n)
print('STRUCTURE AND HOUSE CLEARANCE OK',flush=True)
