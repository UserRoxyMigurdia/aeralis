"""Populate AeralisValley with complete living-world systems in UE 5.9:
  1. Drifting VolumetricCloud material instance (MI_AeralisCloud)
  2. Lightweight 3D grass tufts (HISM) scattered using the exact valley heightfield
  3. Floating golden sunlit dust motes (ISM) near hero viewpoints
  4. Skeletal-animated dragons (sun.glb) and eagles (eagle.glb) replacing static snapshots
  5. Seamless 120 s looping LevelSequence (LS_WorldLife): 6 dragons, 16 eagles, 7 windmill sails
  6. Looping valley wind ambience (breeze.mp3 -> SW_ValleyBreeze)
"""
import unreal as ue
from pathlib import Path
import math, random, subprocess, time, traceback

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
LOG = ROOT / 'living.log'
LOG.write_text('', encoding='utf8')

EAL = ue.EditorAssetLibrary
AT = ue.AssetToolsHelpers.get_asset_tools()
LEVEL = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
MAP = '/Game/Maps/AeralisValley'
X0, Y0 = 1540.0, -745.0


def log(*parts):
    with LOG.open('a', encoding='utf8') as fp:
        print(time.strftime('%H:%M:%S'), *parts, file=fp)


def save_asset(asset):
    for i in range(6):
        if EAL.save_loaded_asset(asset, False):
            return
        time.sleep(0.4 + i * 0.15)
    raise RuntimeError(f'Save failed: {asset.get_path_name()}')


# Exact heightfield / road / river math matching Blender/world.py & Blender/boroughs.py
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)

def river(y):
    return 760.0 + 127.0 * math.sin(y * 0.0054) + 47.0 * math.cos(y * 0.011 + 1.0)

def road(x):
    return -188.0 - 0.22 * x + 33.0 * math.sin(x * 0.013)

def track(v):
    return (0.2 + 1.19 * math.cos(0.176 * v - 1.05)
            + smooth((v - 5.0) / 51.0) * 3.1 * math.sin(v * 0.092 - 1.4)
            + max(0.0, v - 36.0) * 0.156 * math.sin(v * 0.043 - 0.63)
            + max(v - 151.0, 0.0) * 0.28)

def grassland(x, y):
    d = math.hypot(x, y)
    r = math.hypot(x - X0 - 55.0, y - Y0 - 317.0)
    h = 3.0 * math.sin(0.023 * x + 0.013 * y) + 4.0 * math.sin(0.017 * y - 0.014 * x) + 1.2 * math.cos(0.026 * x)
    h += smooth((d - 390.0) / 390.0) * (14.0 + 17.0 * math.sin(x * 0.010) * math.sin(0.016 * y) + 8.0 * math.cos(x * 0.019 + y * 0.015))
    h += smooth((max(abs(y + 370.0), abs(x - 800.0)) - 1000.0) / 830.0) * (123.0 + 67.0 * math.sin(0.008 * x + 0.0008 * y) * math.cos(0.007 * y) + 32.0 * math.sin(0.014 * (x - y)))
    if d < 360.0:
        g = 4.0 + 32.0 * math.exp(-((d / 154.0) ** 2)) + 2.4 * math.sin(x * 0.063 + y * 0.019) + 2.4 * math.cos(y * 0.072 + x * 0.012)
        g += 3.0 * math.sin(x * 0.021 - y * 0.011)
        h += (g - h) * smooth((360.0 - d) / 85.0)
    if r < 620.0:
        u = x - X0; v = y - Y0
        f = smooth((v + 6.0) / 130.0)
        g = 1.1 * math.sin(v / 16.0 + u * 0.042) * f + 0.35 * math.sin(u * 0.16 + v * 0.069) * f + 1.8 * math.cos(0.038 * v - 0.014 * u) * f
        g += 0.06 * v * smooth(v / 240.0) + 43.0 * math.exp(-((r / 141.0) ** 2)) + 3.0 * math.cos(u * 0.024 + 1.0) * smooth(v / 280.0)
        g += 2.0 * math.exp(-((r - 96.0) / 28.0) ** 2) + 28.0 * math.exp(-(((u + 220.0) / 123.0) ** 2 + ((v - 244.0) / 176.0) ** 2))
        g += 2.0 * math.exp(-(((v - 65.0) / 28.0) ** 2)) * smooth(abs(u) / 35.0)
        h += (g - h) * smooth((620.0 - r) / 130.0)
    h += (-11.0 - h) * smooth((73.0 - abs(x - river(y))) / 47.0)
    return h

def bl_to_ue(x, y, z):
    return ue.Vector(x * 100.0, -y * 100.0, z * 100.0)


def setup_clouds():
    src_path = '/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst'
    dst_path = '/Game/Materials/MI_AeralisCloud'
    if EAL.does_asset_exist(dst_path):
        mi = EAL.load_asset(dst_path)
    else:
        mi = EAL.duplicate_asset(src_path, dst_path)
    assert isinstance(mi, ue.MaterialInstanceConstant), 'Failed to load/duplicate VolumetricCloud material'
    mel = ue.MaterialEditingLibrary
    mel.set_material_instance_vector_parameter_value(mi, 'Layout_WindControls', ue.LinearColor(2.6, 1.5, 0.85, 0.45))
    mel.set_material_instance_vector_parameter_value(mi, 'Cloud_AlbedoColor', ue.LinearColor(1.0, 0.99, 0.97, 0.52))
    mel.set_material_instance_scalar_parameter_value(mi, 'Cloud_GlobalCoverage', -0.10)
    mel.set_material_instance_scalar_parameter_value(mi, 'Cloud_GlobalDensity', 0.012)
    mel.update_material_instance(mi)
    save_asset(mi)

    cloud_actors = [a for a in ACTORS.get_all_level_actors() if a.get_class().get_name() == 'VolumetricCloud']
    assert cloud_actors, 'No VolumetricCloud actor found'
    for a in cloud_actors:
        comp = a.get_component_by_class(ue.VolumetricCloudComponent)
        comp.set_editor_property('material', mi)
    log('CLOUD_READY', dst_path, len(cloud_actors))


def import_static_prop(glb_path, dest_dir, mat_path):
    assert glb_path.is_file(), f'Missing {glb_path}'
    mgr = ue.InterchangeManager.get_interchange_manager_scripted()
    params = ue.ImportAssetParameters()
    params.is_automated = True
    params.replace_existing = True
    pipe = ue.InterchangeGenericAssetsPipeline()
    pipe.mesh_pipeline.set_editor_property('import_static_meshes', True)
    pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes', False)
    pipe.animation_pipeline.set_editor_property('import_animations', False)
    params.override_pipelines.append(ue.SoftObjectPath(pipe.get_path_name()))
    src = ue.InterchangeManager.create_source_data(str(glb_path))
    assert mgr.import_asset(dest_dir, src, params), f'Failed to import {glb_path}'

    mesh = None
    for p in EAL.list_assets(dest_dir, True, False):
        a = EAL.load_asset(str(p))
        if isinstance(a, ue.StaticMesh):
            mesh = a
            break
    assert mesh is not None, f'No StaticMesh imported in {dest_dir}'
    mat = EAL.load_asset(mat_path)
    assert mat is not None, f'Missing material {mat_path}'
    mesh.set_material(0, mat)
    save_asset(mesh)
    EAL.save_directory(dest_dir, False, True)
    log('PROP_READY', mesh.get_path_name(), mat.get_name())
    return mesh


def add_comp(actor, comp_cls):
    sds = ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
    bfl = ue.SubobjectDataBlueprintFunctionLibrary
    handles = sds.k2_gather_subobject_data_for_instance(actor)
    params = ue.AddNewSubobjectParams(parent_handle=handles[0], new_class=comp_cls, blueprint_context=None)
    sub_h, fail = sds.add_new_subobject(params)
    assert bfl.is_handle_valid(sub_h), f'Failed adding {comp_cls}: {fail}'
    return bfl.get_object(bfl.get_data(sub_h))


def setup_grass_scatter():
    mesh = import_static_prop(
        REPO / 'Unreal' / 'Assets' / 'Meshes' / 'SM_GrassTuft.glb',
        '/Game/Foliage/GrassTuft',
        '/Game/Materials/M_AeralisGrassTuft',
    )
    actor = ACTORS.spawn_actor_from_class(ue.Actor, ue.Vector(0, 0, 0), ue.Rotator(0, 0, 0))
    actor.set_actor_label('AeralisGrassScatter')
    actor.set_folder_path('02_LivingWorld')
    hism = add_comp(actor, ue.HierarchicalInstancedStaticMeshComponent)
    hism.set_static_mesh(mesh)
    hism.set_material(0, EAL.load_asset('/Game/Materials/M_AeralisGrassTuft'))
    hism.set_editor_property('cast_shadow', False)
    hism.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    try:
        hism.set_cull_distances(16000, 26000)
    except Exception:
        pass

    rng = random.Random(4207)
    transforms = []

    def add_tuft(x, y, s_min=0.75, s_max=1.55):
        if abs(x - river(y)) < 62.0:
            return
        z = grassland(x, y)
        if z < -3.0:
            return
        pos = bl_to_ue(x, y, z - 0.04)
        rot = ue.Rotator(0.0, rng.uniform(0.0, 360.0), 0.0)
        sx = rng.uniform(s_min, s_max)
        sz = sx * rng.uniform(0.85, 1.35)
        transforms.append(ue.Transform(location=pos, rotation=rot, scale=ue.Vector(sx, sx, sz)))

    # 1. Windplain hillside, around cottages & trail edges (skip wheat patch close to cam 2).
    for _ in range(1800):
        u = rng.uniform(-160.0, 160.0)
        v = rng.uniform(42.0, 260.0)
        if abs(u - track(v)) < 2.2:
            continue
        if v < 95.0 and abs(u) < 42.0:
            continue
        add_tuft(X0 + u, Y0 + v, 0.85, 1.75)

    # 2. Bridgewater riverbanks & roadsides.
    for _ in range(1400):
        x = rng.uniform(190.0, 1340.0)
        y = road(x) + rng.choice([-1.0, 1.0]) * rng.uniform(10.0, 125.0)
        add_tuft(x, y, 0.90, 1.95)

    # 3. Skyroot meadows & south gate approach.
    for _ in range(1600):
        a = rng.uniform(0.0, math.tau)
        r = rng.uniform(135.0, 440.0)
        x, y = math.cos(a) * r, math.sin(a) * r
        if abs(x) < 12.0 and -410.0 < y < -100.0:
            continue
        add_tuft(x, y, 0.95, 2.05)

    # 4. Near riverbank strips north/south of the stone bridge.
    for _ in range(700):
        y = rng.uniform(-760.0, 200.0)
        side = rng.choice([-1.0, 1.0])
        x = river(y) + side * rng.uniform(63.0, 118.0)
        add_tuft(x, y, 0.85, 1.75)

    hism.add_instances(transforms, False)
    log('GRASS_SCATTER_COUNT', len(transforms))


def setup_dust_motes():
    mesh = import_static_prop(
        REPO / 'Unreal' / 'Assets' / 'Meshes' / 'SM_DustMote.glb',
        '/Game/Foliage/DustMote',
        '/Game/Materials/M_AeralisDust',
    )
    actor = ACTORS.spawn_actor_from_class(ue.Actor, ue.Vector(0, 0, 0), ue.Rotator(0, 0, 0))
    actor.set_actor_label('SunlitDustMotes')
    actor.set_folder_path('02_LivingWorld')
    ism = add_comp(actor, ue.InstancedStaticMeshComponent)
    ism.set_static_mesh(mesh)
    ism.set_material(0, EAL.load_asset('/Game/Materials/M_AeralisDust'))
    ism.set_editor_property('cast_shadow', False)
    ism.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)

    rng = random.Random(7731)
    zones = [
        # (center_x, center_y, center_z, radius_xy, half_z, count)
        (0.0, -355.0, 38.0, 42.0, 18.0, 130),        # Skyroot Lookout
        (25.0, -230.0, 32.0, 90.0, 28.0, 150),       # Crown Wards
        (450.0, road(450.0), 16.0, 58.0, 16.0, 100), # Market Lane
        (600.0, road(600.0), 18.0, 75.0, 22.0, 100), # Bridgewater
        (X0, Y0 + 48.0, 9.0, 62.0, 14.0, 140),       # Windplain Trail
    ]
    transforms = []
    for cx, cy, cz, rxy, hz, cnt in zones:
        for _ in range(cnt):
            a = rng.uniform(0.0, math.tau)
            rr = rxy * math.sqrt(rng.random())
            x = cx + math.cos(a) * rr
            y = cy + math.sin(a) * rr
            z = max(grassland(x, y) + 1.4, cz + rng.uniform(-hz, hz))
            sc = rng.uniform(0.65, 2.2)
            transforms.append(ue.Transform(
                location=bl_to_ue(x, y, z),
                rotation=ue.Rotator(0.0, rng.uniform(0.0, 360.0), 0.0),
                scale=ue.Vector(sc, sc, sc),
            ))
    ism.add_instances(transforms, False)
    log('DUST_MOTES_COUNT', len(transforms))


def remove_static_wildlife():
    removed = {}
    for a in list(ACTORS.get_all_level_actors()):
        if not isinstance(a, ue.StaticMeshActor):
            continue
        lbl = a.get_actor_label()
        if lbl.startswith('Sunkeeper') or lbl.startswith('Kite'):
            mesh = a.static_mesh_component.static_mesh
            area = mesh.get_path_name().split('/')[3] if mesh else 'unknown'
            removed[area] = removed.get(area, 0) + 1
            ACTORS.destroy_actor(a)
    log('REMOVED_STATIC_WILDLIFE', removed, 'total', sum(removed.values()))
    return removed


def import_skeletal_wildlife(glb_path, dest_dir):
    assert glb_path.is_file(), f'Missing {glb_path}'
    mgr = ue.InterchangeManager.get_interchange_manager_scripted()
    params = ue.ImportAssetParameters()
    params.is_automated = True
    params.replace_existing = True
    pipe = ue.InterchangeGenericAssetsPipeline()
    pipe.mesh_pipeline.set_editor_property('import_static_meshes', False)
    pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes', True)
    pipe.animation_pipeline.set_editor_property('import_animations', True)
    params.override_pipelines.append(ue.SoftObjectPath(pipe.get_path_name()))
    src = ue.InterchangeManager.create_source_data(str(glb_path))
    assert mgr.import_asset(dest_dir, src, params), f'Failed skeletal import {glb_path}'

    skel_mesh = None
    anims = []
    mel = ue.MaterialEditingLibrary
    skeletal_usage = ue.MaterialUsage.MATUSAGE_SKELETAL_MESH
    for p in sorted(str(x) for x in EAL.list_assets(dest_dir, True, False)):
        asset = EAL.load_asset(p)
        if isinstance(asset, ue.SkeletalMesh):
            skel_mesh = asset
        elif isinstance(asset, ue.AnimSequence):
            anims.append(asset)
        elif isinstance(asset, ue.MaterialInstanceConstant):
            mel.set_material_usage_override(asset, skeletal_usage, True, True)
            mel.update_material_instance(asset)
            save_asset(asset)
    assert skel_mesh is not None, f'No SkeletalMesh imported in {dest_dir}'
    assert anims, f'No AnimSequence imported in {dest_dir}'
    # Prefer a flying/flapping animation clip (eagle.glb has both eagleFlying and eagleIdle).
    anim = next((a for a in anims if any(k in a.get_name().lower() for k in ('fly', 'flap', 'soar'))), None)
    if anim is None:
        anim = max(anims, key=lambda a: a.get_play_length())
    ext = skel_mesh.get_bounds().box_extent
    log('WILDLIFE_IMPORTED', skel_mesh.get_name(), 'anims', [a.get_name() for a in anims],
        'chosen', anim.get_name(), 'len_s', round(anim.get_play_length(), 2),
        'bounds_extent_cm', (round(ext.x, 1), round(ext.y, 1), round(ext.z, 1)))
    EAL.save_directory(dest_dir, False, True)
    return skel_mesh, anim


def spawn_wildlife_actor(label, folder, skel_mesh, anim, pos, rot, scale, play_rate, start_offset):
    actor = ACTORS.spawn_actor_from_class(ue.SkeletalMeshActor, pos, rot)
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    actor.set_actor_scale3d(ue.Vector(scale, scale, scale))
    comp = actor.skeletal_mesh_component
    comp.set_mobility(ue.ComponentMobility.MOVABLE)
    comp.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    comp.set_skeletal_mesh_asset(skel_mesh)
    comp.set_animation_mode(ue.AnimationMode.ANIMATION_SINGLE_NODE)
    sad = comp.get_editor_property('animation_data')
    sad.set_editor_property('anim_to_play', anim)
    sad.set_editor_property('saved_looping', True)
    sad.set_editor_property('saved_playing', True)
    sad.set_editor_property('saved_position', float(start_offset))
    sad.set_editor_property('saved_play_rate', float(play_rate))
    comp.set_editor_property('animation_data', sad)
    return actor


def yaw_offset_from_bounds(skel_mesh):
    """glTF creatures exported nose-forward along +X or +Z become UE +X or +Y."""
    ext = skel_mesh.get_bounds().box_extent
    # If significantly longer along Y than X, nose points along ±Y -> offset -90°.
    return -90.0 if ext.y > ext.x * 1.15 else 0.0


def set_linear_key(channel, frame_num, value):
    t = ue.FrameNumber(int(frame_num))
    channel.add_key(t, float(value), interpolation=ue.MovieSceneKeyInterpolation.LINEAR)


_LOGGED_CHANS = False
_CANON_CHANS = ['Location.X', 'Location.Y', 'Location.Z', 'Rotation.X', 'Rotation.Y', 'Rotation.Z', 'Scale.X', 'Scale.Y', 'Scale.Z']

def get_xform_channels(section):
    global _LOGGED_CHANS
    raw = list(section.get_all_channels())
    names = [str(c.channel_name) if hasattr(c, 'channel_name') else str(c.get_name()) for c in raw]
    if not _LOGGED_CHANS:
        log('XFORM_CHANNELS', names)
        _LOGGED_CHANS = True
    chans = dict(zip(names, raw))
    if 'Location.X' not in chans:
        assert len(raw) >= 9, f'Expected >=9 transform channels, got {len(raw)}: {names}'
        chans = dict(zip(_CANON_CHANS, raw[:9]))
    return chans


def key_orbit(seq, actor, cx, cy, z_base, radius, revs, phase0, amp_z, z_freq, bank_deg, scale, yaw_offset, total_frames=3600, samples=60):
    binding = seq.add_possessable(actor)
    track = binding.add_track(ue.MovieScene3DTransformTrack)
    section = track.add_section()
    section.set_range(0, total_frames)
    chans = get_xform_channels(section)

    # Sample closed orbit in Blender Z-up metres, convert to UE Z-up cm, unwrap yaw.
    prev_yaw = None
    for i in range(samples + 1):
        u_t = i / samples
        fr = round(u_t * total_frames)
        theta = phase0 + u_t * revs * math.tau
        bx = cx + radius * math.cos(theta)
        by = cy + radius * math.sin(theta)
        bz = z_base + amp_z * math.sin(u_t * z_freq * math.tau + phase0)
        ux, uy, uz = bx * 100.0, -by * 100.0, bz * 100.0

        # Velocity tangent in UE space
        vx = -math.sin(theta) * revs
        vy = -math.cos(theta) * revs
        vz = amp_z * z_freq * math.cos(u_t * z_freq * math.tau + phase0) / max(1.0, radius)
        yaw = math.degrees(math.atan2(vy, vx)) + yaw_offset
        if prev_yaw is not None:
            while yaw - prev_yaw > 180.0:
                yaw -= 360.0
            while yaw - prev_yaw < -180.0:
                yaw += 360.0
        prev_yaw = yaw
        pitch = math.degrees(math.atan2(vz, max(0.001, math.hypot(vx, vy)))) * 0.5
        roll = bank_deg if revs > 0 else -bank_deg

        set_linear_key(chans['Location.X'], fr, ux)
        set_linear_key(chans['Location.Y'], fr, uy)
        set_linear_key(chans['Location.Z'], fr, uz)
        set_linear_key(chans['Rotation.X'], fr, roll)
        set_linear_key(chans['Rotation.Y'], fr, pitch)
        set_linear_key(chans['Rotation.Z'], fr, yaw)
        set_linear_key(chans['Scale.X'], fr, scale)
        set_linear_key(chans['Scale.Y'], fr, scale)
        set_linear_key(chans['Scale.Z'], fr, scale)


def key_windmill_spin(seq, actor, revs, total_frames=3600):
    actor.static_mesh_component.set_mobility(ue.ComponentMobility.MOVABLE)
    loc = actor.get_actor_location()
    rot = actor.get_actor_rotation()
    scl = actor.get_actor_scale3d()

    binding = seq.add_possessable(actor)
    track = binding.add_track(ue.MovieScene3DTransformTrack)
    section = track.add_section()
    section.set_range(0, total_frames)
    chans = get_xform_channels(section)

    for k, v in [('Location.X', loc.x), ('Location.Y', loc.y), ('Location.Z', loc.z),
                 ('Rotation.Y', rot.pitch), ('Rotation.Z', rot.yaw),
                 ('Scale.X', scl.x), ('Scale.Y', scl.y), ('Scale.Z', scl.z)]:
        set_linear_key(chans[k], 0, v)
        set_linear_key(chans[k], total_frames, v)
    # Local +X is the horizontal sail axle; Roll (Rotation.X) rotates cleanly with no gimbal lock.
    set_linear_key(chans['Rotation.X'], 0, rot.roll)
    set_linear_key(chans['Rotation.X'], total_frames, rot.roll + 360.0 * revs)


def setup_living_sequence(dragon_mesh, dragon_anim, eagle_mesh, eagle_anim):
    seq_dir = '/Game/Sequences'
    seq_name = 'LS_WorldLife'
    seq_path = f'{seq_dir}/{seq_name}'
    if EAL.does_asset_exist(seq_path):
        EAL.delete_asset(seq_path)
    seq = AT.create_asset(seq_name, seq_dir, ue.LevelSequence, ue.LevelSequenceFactoryNew())
    seq.set_display_rate(ue.FrameRate(30, 1))
    total_frames = 3600  # 120 s seamless loop
    seq.set_playback_start(0)
    seq.set_playback_end(total_frames)

    d_yaw_off = yaw_offset_from_bounds(dragon_mesh)
    e_yaw_off = yaw_offset_from_bounds(eagle_mesh)
    log('YAW_OFFSETS', 'dragon', d_yaw_off, 'eagle', e_yaw_off)

    # 6 soaring dragons orbiting the World Tree
    d_len = max(0.2, dragon_anim.get_play_length())
    dragon_specs = [
        (110.0, 92.0, 1, 0.3, 12.0, 2, 18.0, 1.85, 0.68),
        (138.0, 145.0, -1, 1.6, 16.0, 3, 21.0, 1.56, 0.72),
        (168.0, 198.0, 1, 2.9, 18.0, 2, 16.0, 1.72, 0.64),
        (195.0, 245.0, -1, 4.1, 22.0, 3, 20.0, 1.48, 0.76),
        (124.0, 286.0, 1, 5.2, 14.0, 2, 22.0, 1.29, 0.70),
        (182.0, 118.0, -1, 0.9, 15.0, 2, 19.0, 1.18, 0.74),
    ]
    for i, (r, z, dir_s, ph, az, zf, bank, sc, pr) in enumerate(dragon_specs, 1):
        start_pos = bl_to_ue(r * math.cos(ph), r * math.sin(ph), z)
        actor = spawn_wildlife_actor(
            f'Dragon_Flight_{i:02d}', '02_LivingWorld/Dragons',
            dragon_mesh, dragon_anim, start_pos, ue.Rotator(0, 0, 0), sc, pr, (i * 0.37) % d_len,
        )
        key_orbit(seq, actor, 0.0, 0.0, z, r, dir_s * (1 if r > 150 else 2), ph, az, zf, bank, sc, d_yaw_off, total_frames)

    # 16 soaring eagles: 8 over Windplain Abbey hill, 8 over Skyroot valley
    rng = random.Random(3109)
    e_len = max(0.2, eagle_anim.get_play_length())
    for i in range(16):
        abbey = i < 8
        cx = (X0 + 25.0 + rng.uniform(-35, 35)) if abbey else rng.uniform(-55, 55)
        cy = (Y0 + 230.0 + rng.uniform(-45, 45)) if abbey else (-120.0 + rng.uniform(-65, 65))
        r = rng.uniform(55.0, 118.0) if abbey else rng.uniform(95.0, 220.0)
        z = rng.uniform(72.0, 148.0) if abbey else rng.uniform(135.0, 340.0)
        revs = rng.choice([2, 3, -2, -3, 4])
        ph = rng.uniform(0.0, math.tau)
        az = rng.uniform(6.0, 18.0)
        zf = rng.choice([2, 3])
        bank = rng.uniform(14.0, 26.0)
        sc = rng.uniform(0.18, 0.32) if abbey else rng.uniform(0.22, 0.38)
        pr = rng.uniform(0.85, 1.25)
        start_pos = bl_to_ue(cx + r * math.cos(ph), cy + r * math.sin(ph), z)
        actor = spawn_wildlife_actor(
            f'Eagle_Flight_{i + 1:02d}', '02_LivingWorld/Eagles',
            eagle_mesh, eagle_anim, start_pos, ue.Rotator(0, 0, 0), sc, pr, (i * 0.19) % e_len,
        )
        key_orbit(seq, actor, cx, cy, z, r, revs, ph, az, zf, bank, sc, e_yaw_off, total_frames)

    # 7 spinning windmill sails
    sails = sorted(
        [a for a in ACTORS.get_all_level_actors()
         if isinstance(a, ue.StaticMeshActor) and a.get_actor_label().startswith('Windmill_sails')],
        key=lambda a: a.get_actor_label(),
    )
    assert len(sails) == 7, f'Expected 7 Windmill_sails actors, found {len(sails)}'
    for i, sail in enumerate(sails):
        revs = [10, 12, 11, 14, 13, 10, 12][i] * (1 if i % 2 == 0 else -1)
        key_windmill_spin(seq, sail, revs, total_frames)

    save_asset(seq)

    # Spawn auto-playing infinite-loop LevelSequenceActor
    lsa = ACTORS.spawn_actor_from_class(ue.LevelSequenceActor, ue.Vector(0, 0, 0), ue.Rotator(0, 0, 0))
    lsa.set_actor_label('WorldLifeSequence')
    lsa.set_folder_path('02_LivingWorld')
    lsa.set_sequence(seq)
    ps = ue.MovieSceneSequencePlaybackSettings()
    ps.set_editor_property('auto_play', True)
    ps.set_editor_property('loop_count', ue.MovieSceneSequenceLoopCount(value=-1))
    lsa.set_editor_property('playback_settings', ps)

    log('SEQUENCE_READY', seq.get_path_name(), 'bindings', len(seq.get_bindings()), 'windmills', len(sails))


def setup_ambience():
    mp3 = REPO / 'public' / 'world' / 'breeze.mp3'
    assert mp3.is_file(), f'Missing {mp3}'
    wav_dir = ROOT / 'Assets' / 'Audio'
    wav_dir.mkdir(parents=True, exist_ok=True)
    wav = wav_dir / 'breeze.wav'
    subprocess.run(
        ['ffmpeg', '-v', 'error', '-y', '-i', str(mp3), '-ar', '48000', '-ac', '2', '-sample_fmt', 's16', str(wav)],
        check=True,
    )
    dest = '/Game/Audio'
    task = ue.AssetImportTask()
    task.filename = str(wav)
    task.destination_path = dest
    task.destination_name = 'SW_ValleyBreeze'
    task.automated = True
    task.replace_existing = True
    task.save = False
    AT.import_asset_tasks([task])
    sw = EAL.load_asset(f'{dest}/SW_ValleyBreeze')
    assert isinstance(sw, ue.SoundWave), 'Failed to import SW_ValleyBreeze'
    sw.set_editor_property('looping', True)
    sw.set_editor_property('volume', 0.7)
    save_asset(sw)

    amb = ACTORS.spawn_actor_from_class(ue.AmbientSound, ue.Vector(0, 0, 0), ue.Rotator(0, 0, 0))
    amb.set_actor_label('ValleyBreeze')
    amb.set_folder_path('02_LivingWorld')
    ac = amb.audio_component
    ac.set_editor_property('sound', sw)
    ac.set_editor_property('auto_activate', True)
    ac.set_editor_property('allow_spatialization', False)
    ac.set_editor_property('volume_multiplier', 0.65)
    log('AUDIO_READY', sw.get_path_name(), 'looping', sw.get_editor_property('looping'))


def cleanup_existing_living():
    prefixes = ('AeralisGrassScatter', 'SunlitDustMotes', 'WorldLifeSequence', 'ValleyBreeze', 'Dragon_Flight_', 'Eagle_Flight_')
    removed = 0
    for a in list(ACTORS.get_all_level_actors()):
        if a.get_actor_label().startswith(prefixes):
            ACTORS.destroy_actor(a)
            removed += 1
    if removed:
        log('CLEANED_EXISTING_LIVING', removed)


def main():
    assert LEVEL.load_level(MAP), f'Failed to load {MAP}'
    cleanup_existing_living()
    setup_clouds()
    setup_grass_scatter()
    setup_dust_motes()
    remove_static_wildlife()
    dragon_mesh, dragon_anim = import_skeletal_wildlife(REPO / 'public' / 'world' / 'sun.glb', '/Game/Wildlife/Dragon')
    eagle_mesh, eagle_anim = import_skeletal_wildlife(REPO / 'public' / 'world' / 'eagle.glb', '/Game/Wildlife/Eagle')
    setup_living_sequence(dragon_mesh, dragon_anim, eagle_mesh, eagle_anim)
    setup_ambience()
    ACTORS.set_selected_level_actors([])
    assert LEVEL.save_current_level(), 'Failed saving level'
    log('COMPLETE_LIVING_WORLD')


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
