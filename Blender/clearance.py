"""Sweep an arched tunnel along the actual track, including its crossfall."""
import bpy,bmesh
from mathutils import Vector
from math import atan2,cos,sin

def tunnel(roads,closed=False):
    verts,faces=[],[]
    # A shoulder outside both stone kerbs, 5 m overhead at the crown.
    profile=[(-3.45,-.55),(3.45,-.55),(3.45,3.6),(2.62,4.72),(1.4,5.36),
             (0,5.55),(-1.4,5.36),(-2.62,4.72),(-3.45,3.6)]
    n=len(profile)
    centers=[]
    for ob in roads:
        me=ob.data
        slot=me.materials.find('path')
        faces_path=[poly for poly in me.polygons if poly.material_index==slot]
        centers.extend(me.vertices[p.vertices[1]].co.copy() for p in faces_path[::2])
    if not closed:centers.append(me.vertices[faces_path[-1].vertices[3]].co.copy())
    for j,c in enumerate(centers):
        side=Vector((c.x,c.y,0)).normalized()
        verts.extend(c+side*r+Vector((0,0,h)) for r,h in profile)
        if j or closed:
            curr=j*n
            last=((j-1)%len(centers))*n
            for i in range(n):
                nxt=(i+1)%n
                faces.append((last+i,curr+i,curr+nxt,last+nxt))
    if not closed:
        faces.append(tuple(range(n)))
        faces.append(tuple(reversed(range(len(verts)-n,len(verts)))))
    data=bpy.data.meshes.new('Clearance')
    data.from_pydata(verts,[],faces)
    data.update()
    cutter=bpy.data.objects.new('Clearance',data)
    bpy.context.scene.collection.objects.link(cutter)
    return cutter

def clear():
    scene=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    roads=sorted([o for o in scene.objects if o.name.startswith('Helix')],key=lambda o:o.name)
    # Only trim structures that can reach the deck. BMesh welding restores
    # manifold connectivity without losing the per-loop bark UV seams.
    for cutter,prefix in [(tunnel(roads),('Living buttress','Outer ring','Seventeen crown')),
                          (tunnel([scene.objects['Crown ring']],True),('Living buttress'))]:
        for ob in list(scene.objects):
            if not ob.name.startswith(prefix):continue
            me=ob.data
            bm=bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.00008)
            bmesh.ops.triangulate(bm,faces=bm.faces[:])
            bm.to_mesh(me)
            bm.free()
            me.update()
            cutter.data.materials.clear()
            cutter.data.materials.append(me.materials[0])
            mod=ob.modifiers.new('Headroom','BOOLEAN')
            mod.object=cutter
            mod.operation='DIFFERENCE'
            mod.solver='MANIFOLD'
            bpy.context.view_layer.update()
            ev=ob.evaluated_get(dg)
            data=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
            ob.modifiers.remove(mod)
            name=me.name
            assert len(data.polygons)>.66*len(me.polygons),(name,len(me.polygons),len(data.polygons))
            print('Tunnel',name,len(me.polygons),len(data.polygons),flush=True)
            ob.data=data
            bpy.data.meshes.remove(me)
            data.name=name
        bpy.data.objects.remove(cutter,do_unlink=True)
    bpy.context.view_layer.update()
