"""Validate the full flight loop in the generated city, with Blender's mesh BVH."""
from pathlib import Path
import bpy, runpy, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
flight=runpy.run_path(str(Path(__file__).resolve().parents[1]/'Unreal'/'flight.py'))
scene=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
paths=[]
for i,spec in enumerate(flight['DRAGONS']):
    pose=flight['pose']
    route=spec[:8]
    for a,b in zip(pose(0,route,spec[8])[:3],pose(120,route,spec[8])[:3]):
        assert math.dist(a,b)<.00001
    points=[]
    for k in range(240):
        p,d,up,speed=pose(k*.5,route,spec[8])
        assert speed>4 and speed<35
        points.append(Vector((p[0],-p[1],p[2])))
    paths.append(points)
closest=min((p-q).length for i,path in enumerate(paths) for other in paths[:i] for p,q in zip(path,other))
print('DRAGON SEPARATION',closest,flush=True)
assert closest>30
for ob in scene.objects:
    if ob.type!='MESH' or not ob.name.startswith(('Heartwood','Helix','Seventeen','Outer ring','Living buttress',
            'Skyway','Outer pier','Crown ring','Orchard buttresses')):continue
    tree=BVHTree.FromObject(ob,deps)
    local=ob.matrix_world.inverted()
    for i,path in enumerate(paths):
        for k,p in enumerate(path):
            dist=tree.find_nearest(local@p,17)[3]
            assert dist is None,(i+1,k*.5,ob.name,dist)
print('DRAGON CLEARANCE OK',flush=True)
