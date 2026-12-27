"""Open Aeralis.blend in background and write interoperable glTF scenes.
Convert shaders only in memory. No changes are saved in the master file.
"""
from pathlib import Path
import bpy,json,struct,time
from mathutils import Vector
import subprocess
root=Path(__file__).resolve().parent
cities=Path(bpy.data.filepath).stem=='Aeralis_Cities'
out=root/('UE5_Cities' if cities else 'UE5')
out.mkdir(exist_ok=True)
cache=root/'cache'
cache.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.frame_set(1)
files=[
 ('01_Terrain',[2,30]),
 ('02_Skyroot',[10,11,12,13]),
 ('03_TreeDistrict',[14,15,16,17,18]),
 ('04_Abbey',[20,21,22,23,24,26]),
 ('05_Crops',[25])]
if cities:files.extend([('06_SkyMarket',[40]),('07_RiverTowns',[41,42]),('08_MillRoad',[43,44,45,46]),('09_SouthGate',[47])])
for m in bpy.data.materials:
    if not m.use_nodes:continue
    nt=m.node_tree
    n=nt.nodes
    if any(x.type=='BSDF_PRINCIPLED' for x in n):continue
    tex=next((x.image for x in n if x.type=='TEX_IMAGE'),None)
    tint=next((x.inputs[2].default_value[:] for x in n if x.type=='MIX_RGB'),None)
    flat=next((x.inputs[0].default_value[:] for x in n if x.type=='BSDF_DIFFUSE'),(1,1,1,1))
    mask=any(x.type=='BSDF_TRANSPARENT' for x in n)
    n.clear()
    bs=n.new('ShaderNodeBsdfPrincipled')
    final=n.new('ShaderNodeOutputMaterial')
    nt.links.new(bs.outputs[0],final.inputs[0])
    bs.inputs['Roughness'].default_value=.89
    if tex:
        if tex.file_format=='WEBP':
            png=cache/(Path(tex.filepath).stem+'.png')
            if not png.is_file():
                source=cache/(png.stem+'.webp')
                source.write_bytes(tex.packed_file.data)
                subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(source),'-frames:v','1',str(png)],check=True)
            tex=bpy.data.images.load(str(png),check_existing=True)
        im=n.new('ShaderNodeTexImage')
        im.image=tex
        color=im.outputs[0]
        if tint:
            mult=n.new('ShaderNodeMixRGB')
            mult.blend_type='MULTIPLY'
            mult.inputs[0].default_value=1.
            mult.inputs[2].default_value=tuple(min(1,c) for c in tint)
            nt.links.new(color,mult.inputs[1])
            color=mult.outputs[0]
        nt.links.new(color,bs.inputs['Base Color'])
        if mask:
            cmp=n.new('ShaderNodeMath')
            cmp.operation='GREATER_THAN'
            cmp.inputs[1].default_value=.39
            nt.links.new(im.outputs[1],cmp.inputs[0])
            nt.links.new(cmp.outputs[0],bs.inputs['Alpha'])
    else:bs.inputs['Base Color'].default_value=flat
    m.use_backface_culling=False
def bounds(objects):
    boxes=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box]
    return [[round(f(p[i] for p in boxes),3) for i in range(3)] for f in (min,max)]
manifest={'metres':True,'axes':'Blender Z up | glTF Y up','cameras':[],'sectors':[]}
for c in bpy.data.cameras:
    ob=next(o for o in scene.objects if o.data==c)
    manifest['cameras'].append({'name':ob.name,'xyz_m':ob.location[:],'look_dir':(ob.matrix_world.to_quaternion()@Vector((0,0,-1)))[:],'euler_xyz_rad':ob.rotation_euler[:],'sensor_mm':c.sensor_height,'focal_length_mm':c.lens})
for name,nums in files:
    bpy.ops.object.select_all(action='DESELECT')
    cols=[g for g in scene.collection.children if g.name[:2].isdigit() and int(g.name[:2]) in nums]
    objects=[o for g in cols for o in g.objects if o.type=='MESH']
    for ob in objects:ob.select_set(True)
    print('Exporting',name,len(objects),flush=True)
    path=out/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_yup=True,export_image_format='AUTO',export_animations=False,export_cameras=False,export_lights=False,export_extras=False,export_texcoords=True,export_normals=True,export_materials='EXPORT')
    with open(path,'rb') as f:
        magic,version,size,length,typ=struct.unpack('<4sIIII',f.read(20))
        assert magic==b'glTF' and size==path.stat().st_size and version==2
        info=json.loads(f.read(length))
        assert len(info['meshes'])>0
        images=[x.get('mimeType') for x in info.get('images',[])]
        assert all(img in ('image/jpeg','image/png') for img in images),images
        texcount=sum(1 for m in info['materials'] if m.get('pbrMetallicRoughness',{}).get('baseColorTexture')!=None)
        print('RESULT',name,len(info['nodes']),len(info['meshes']),size,'textures',texcount,sorted(set(images)),flush=True)
    manifest['sectors'].append({'file':path.name,'bounds_m_zup':bounds(objects),'collections':{g.name:len(g.objects) for g in cols},'objects':len(objects),'mesh_count':len(info['meshes']),'textured_materials':texcount,'bytes':size})
(out/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf8')
