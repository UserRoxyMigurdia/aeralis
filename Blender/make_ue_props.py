"""Generate lightweight game-ready prop GLBs for UE 5.9 HISM/ISM instancing.

Outputs into Unreal/Assets/Meshes/:
  - SM_GrassTuft.glb : 120-tri curved 3D grass tuft (v=0 root -> UE UV.y=1, v=1 tip -> UE UV.y=0)
  - SM_DustMote.glb  : 4-tri crossed quad for floating sunlit pollen/dust motes
"""
import bpy, random
from math import *
from mathutils import Vector as V
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'Unreal' / 'Assets' / 'Meshes'
OUT.mkdir(parents=True, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.72
    return m


def build_grass_tuft():
    reset_scene()
    rng = random.Random(2026)
    verts = []
    faces = []
    uvs = []
    norms = []

    # Two dozen tapered blades with slightly different twist, lean and height.
    blade_count = 24
    for i in range(blade_count):
        angle = (tau * i / blade_count) + rng.uniform(-0.22, 0.22)
        radial = rng.uniform(0.05, 0.36) if i >= 3 else rng.uniform(0.0, 0.14)
        lean_ang = angle + rng.uniform(-0.45, 0.45)
        h = rng.uniform(0.24, 0.56)
        w0 = rng.uniform(0.009, 0.021)
        bend = rng.uniform(0.19, 0.64) * h

        root = V((cos(angle) * radial, sin(angle) * radial, 0.0))
        out_dir = V((cos(lean_ang), sin(lean_ang), 0.0))
        side_dir = V((-sin(lean_ang), cos(lean_ang), 0.0))

        # 2 quad-like tapered segments + tip triangle = 5 tris/blade (120 tris total)
        p0_l = root - side_dir * w0
        p0_r = root + side_dir * w0
        c1 = root + out_dir * (bend * 0.28) + V((0, 0, h * 0.42))
        p1_l = c1 - side_dir * (w0 * 0.78)
        p1_r = c1 + side_dir * (w0 * 0.78)
        c2 = root + out_dir * (bend * 0.68) + V((0, 0, h * 0.76))
        side_tip = (side_dir + out_dir * rng.uniform(-.85, .85)).normalized()
        p2_l = c2 - side_tip * (w0 * 0.42)
        p2_r = c2 + side_tip * (w0 * 0.42)
        tip = root + out_dir * (bend * 1.15) + V((0, 0, h))

        n_base = V((0.0, 0.0, 1.0))
        n_mid = (out_dir * 0.22 + V((0.0, 0.0, 1.0))).normalized()
        n_tip = (out_dir * 0.38 + V((0.0, 0.0, 1.0))).normalized()

        base_idx = len(verts)
        verts.extend([p0_l, p0_r, p1_l, p1_r, p2_l, p2_r, tip])
        uvs.extend([
            (0.0, 0.0), (1.0, 0.0),
            (0.1, 0.42), (0.9, 0.42),
            (0.25, 0.76), (0.75, 0.76),
            (0.5, 1.0),
        ])
        norms.extend([n_base, n_base, n_mid, n_mid, n_mid, n_mid, n_tip])
        faces.extend([
            (base_idx + 0, base_idx + 1, base_idx + 3),
            (base_idx + 0, base_idx + 3, base_idx + 2),
            (base_idx + 2, base_idx + 3, base_idx + 5),
            (base_idx + 2, base_idx + 5, base_idx + 4),
            (base_idx + 4, base_idx + 5, base_idx + 6),
        ])

    me = bpy.data.meshes.new('SM_GrassTuft')
    me.from_pydata([v[:] for v in verts], [], faces)
    me.materials.append(make_material('GrassTuft', (0.24, 0.46, 0.14)))
    uv_layer = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv_layer.data[li].uv = uvs[me.loops[li].vertex_index]
    me.shade_smooth()
    me.normals_split_custom_set_from_vertices(norms)
    me.update()

    ob = bpy.data.objects.new('SM_GrassTuft', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.select_set(True)
    path = OUT / 'SM_GrassTuft.glb'
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
    )
    print('WROTE', path.name, 'tris', len(faces), 'bytes', path.stat().st_size, flush=True)


def build_dust_mote():
    reset_scene()
    r = 0.09
    verts = [
        # Crossed vertical quads (facing X and Y)
        (-r, 0.0, -r), (r, 0.0, -r), (r, 0.0, r), (-r, 0.0, r),
        (0.0, -r, -r), (0.0, r, -r), (0.0, r, r), (0.0, -r, r),
    ]
    faces = [
        (0, 1, 2), (0, 2, 3),
        (4, 5, 6), (4, 6, 7),
    ]
    uvs = [
        (0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0),
        (0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0),
    ]
    me = bpy.data.meshes.new('SM_DustMote')
    me.from_pydata(verts, [], faces)
    me.materials.append(make_material('DustMote', (1.0, 0.9, 0.55)))
    uv_layer = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv_layer.data[li].uv = uvs[me.loops[li].vertex_index]
    me.update()

    ob = bpy.data.objects.new('SM_DustMote', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.select_set(True)
    path = OUT / 'SM_DustMote.glb'
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
    )
    print('WROTE', path.name, 'tris', len(faces), 'bytes', path.stat().st_size, flush=True)


build_grass_tuft()
build_dust_mote()
