"""Test the packed scenes and the GLB round-trip in a clean Blender session."""
import bpy,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
for name in ('Aeralis_Massing','Aeralis'):
    bpy.ops.wm.open_mainfile(filepath=str(root/(name+'.blend')))
    sc=bpy.context.scene
    assert len(bpy.data.scenes)==2
    assert len([o for o in sc.objects if o.name.startswith('Helix')])==19
    for fr in (1,2,3):
        sc.frame_set(fr)
        assert sc.camera.name.startswith('0%d'%fr)
    missing=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file]
    assert not missing,missing
    print('VERIFIED',name,'collections',len(sc.collection.children),'objects',len(sc.objects),'houses',len([o for o in sc.objects if o.name.startswith('Gabled house')]),'trees',len([o for o in sc.objects if o.name.startswith('Oak')]),'images',len([im for im in bpy.data.images if im.packed_file]),flush=True)
    print('Views',[(a.spaces.active.shading.type,a.spaces.active.region_3d.view_perspective) for a in bpy.context.screen.areas if a.type=='VIEW_3D'])
data=json.loads((root/'UE5'/'manifest.json').read_text(encoding='utf8'))
for s in data['sectors']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/'UE5'/s['file']))
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(obs)==s['objects'],(s,len(obs))
    box=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
    bounds=[[fn(p[i] for p in box) for i in range(3)] for fn in [min,max]]
    delta=max(abs(b-a) for q,v in zip(bounds,s['bounds_m_zup']) for a,b in zip(q,v))
    print('VERIFIED',s['file'],len(obs),'bounds delta m',round(delta,5),flush=True)
    assert delta<.1
print('ALL CHECKS PASSED')
