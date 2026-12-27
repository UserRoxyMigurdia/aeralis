"""Reload the saved UE level and verify all nine districts, CC0 PBR master
materials, animated wildlife, spinning windmills, grass scatter, dust motes,
drifting clouds, ambience audio, and camera rig.
"""
from pathlib import Path
import unreal as u, json, collections, traceback

HERE = Path(__file__).resolve().parent
REPORT = HERE / 'check.log'
REPORT.write_text('', encoding='utf-8')
MEL = u.MaterialEditingLibrary
EAL = u.EditorAssetLibrary

def log(*args):
    with REPORT.open('a', encoding='utf8') as f:
        print(*args, file=f)

def check():
    manifest = json.loads((HERE.parent / 'Blender' / 'UE5_Cities' / 'manifest.json').read_text(encoding='utf8'))
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Maps/AeralisValley')
    actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()

    counts = collections.Counter()
    meshes = {}
    bad = []; mats = set(); no_mat = set(); tall = []; slots = 0
    windmills = []
    skel_actors = []
    seq_actors = []
    amb_actors = []
    grass_count = dust_count = 0
    cloud_mat_path = None

    for a in actors:
        cls = a.get_class().get_name()
        lbl = a.get_actor_label()
        if isinstance(a, u.StaticMeshActor):
            c = a.static_mesh_component
            assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION, (lbl,c.get_collision_profile_name())
            mesh = c.static_mesh
            if mesh is None:
                bad.append(lbl); continue
            path = mesh.get_path_name()
            area = path.split('/')[3]
            counts[area] += 1
            if path not in meshes:
                meshes[path] = mesh
                for n in range(c.get_num_materials()):
                    slots += 1
                    m = c.get_material(n)
                    if not m or '/Engine/EngineMaterials/Default' in m.get_path_name():
                        no_mat.add(path)
                    else:
                        mats.add(m.get_path_name())
            if area.startswith(('06', '07', '08')) and 'Bell_tower' in path:
                p = a.get_actor_location()
                bounds = a.get_actor_bounds(False)
                tall.append((tuple(round(x / 100, 2) for x in (p.x, p.y, p.z)), round(bounds[1].z * .02, 2)))
            if lbl.startswith('Windmill_sails'):
                windmills.append((lbl, c.mobility))
        elif isinstance(a, u.SkeletalMeshActor):
            c = a.skeletal_mesh_component
            sm = c.get_skeletal_mesh_asset()
            sad = c.get_editor_property('animation_data')
            anim = sad.get_editor_property('anim_to_play')
            looping = sad.get_editor_property('saved_looping')
            skel_actors.append((lbl, sm.get_name() if sm else None, anim.get_name() if anim else None, looping))
        elif isinstance(a, u.LevelSequenceActor):
            seq = a.get_sequence()
            ps = a.get_editor_property('playback_settings')
            seq_actors.append((lbl, seq.get_path_name() if seq else None,
                               ps.get_editor_property('auto_play'),
                               ps.get_editor_property('loop_count').get_editor_property('value'),
                               len(seq.get_bindings()) if seq else 0))
        elif isinstance(a, u.AmbientSound):
            ac = a.audio_component
            sw = ac.get_editor_property('sound')
            amb_actors.append((lbl, sw.get_name() if sw else None, sw.get_editor_property('looping') if sw else False))
        elif lbl == 'AeralisGrassScatter':
            hism = a.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent)
            grass_count = hism.get_instance_count() if hism else 0
        elif lbl == 'SunlitDustMotes':
            ism = a.get_component_by_class(u.InstancedStaticMeshComponent)
            dust_count = ism.get_instance_count() if ism else 0
        elif cls == 'VolumetricCloud':
            cm = a.get_component_by_class(u.VolumetricCloudComponent).get_editor_property('material')
            cloud_mat_path = cm.get_path_name() if cm else None

    log('Engine', u.SystemLibrary.get_engine_version())
    log('Mesh actors', sum(counts.values()), 'unique meshes', len(meshes), 'materials', len(mats), 'slots', slots)

    # Static Sunkeeper (30) + Kite (23 in 03_TreeDistrict, 21 in 04_Abbey) were replaced by live SkeletalMeshActors.
    replaced = {'03_TreeDistrict': 53, '04_Abbey': 21}
    for item in manifest['sectors']:
        stem = Path(item['file']).stem
        expected = item['objects'] - replaced.get(stem, 0)
        log(stem, counts[stem], expected, f'(manifest {item["objects"]})')
        assert counts[stem] == expected, (stem, counts[stem], expected)

    log('Missing geometry', bad[:10], 'Missing materials', sorted(no_mat)[:20])
    assert not bad and not no_mat

    # Master materials compile check
    expected_masters = [
        'M_AeralisGrass', 'M_AeralisPBR', 'M_AeralisFoliage', 'M_AeralisCrop',
        'M_AeralisGrassTuft', 'M_AeralisCloth', 'M_AeralisWater', 'M_AeralisDust', 'M_AeralisWings',
    ]
    mat_errs = {}
    for name in expected_masters:
        m = EAL.load_asset(f'/Game/Materials/{name}')
        assert isinstance(m, u.Material), f'Missing master {name}'
        errs = list(MEL.get_material_error_expressions(m))
        if errs:
            mat_errs[name] = [str(e) for e in errs]
    log('Masters OK', len(expected_masters), 'errors', mat_errs, 'cloud_mat', cloud_mat_path)
    assert not mat_errs
    wing = EAL.load_asset('/Game/Materials/M_AeralisWings')
    assert wing.get_editor_property('used_with_skeletal_mesh')
    for a in actors:
        if isinstance(a,u.SkeletalMeshActor):
            c = a.skeletal_mesh_component
            for i in range(c.get_num_materials()):
                assert c.get_material(i).get_editor_property('parent') == wing, a.get_actor_label()
    log('Skeletal materials OK')
    assert any(a.get_actor_label()=='Aeralis • Amber hour' for a in actors)
    assert cloud_mat_path and 'MI_AeralisCloud' in cloud_mat_path

    # Verify district instances are reparented to our custom masters
    parent_map = {
        'sod0': 'M_AeralisGrass', 'sod1': 'M_AeralisGrass', 'sod2': 'M_AeralisGrass',
        'sod3': 'M_AeralisGrass', 'sod4': 'M_AeralisGrass', 'loam': 'M_AeralisGrass',
        'bark': 'M_AeralisPBR', 'oak': 'M_AeralisPBR', 'path': 'M_AeralisPBR',
        'wheat': 'M_AeralisCrop', 'flowers': 'M_AeralisCrop',
        'wine': 'M_AeralisCloth', 'river': 'M_AeralisWater',
    }
    wrong_parents = []
    reparent_checked = 0
    for path in sorted(str(p) for p in EAL.list_assets('/Game/Districts', True, False) if '/Materials/' in str(p)):
        mi = EAL.load_asset(path)
        if not isinstance(mi, u.MaterialInstanceConstant):
            continue
        lbl = mi.get_name().lower()
        want = 'M_AeralisFoliage' if (lbl.startswith('fol') and len(lbl) == 5) else parent_map.get(lbl)
        if want:
            reparent_checked += 1
            got = mi.parent.get_name() if mi.parent else None
            if got != want:
                wrong_parents.append((path, got, want))
    log('Reparented checked', reparent_checked, 'wrong', wrong_parents[:10])
    assert not wrong_parents

    # Living world checks
    dragons = [s for s in skel_actors if s[0].startswith('Dragon_Flight')]
    eagles = [s for s in skel_actors if s[0].startswith('Eagle_Flight')]
    log('Dragons', len(dragons), 'Eagles', len(eagles))
    assert len(dragons) == 6 and len(eagles) == 16
    assert all(sm and anim and loop for _, sm, anim, loop in skel_actors), skel_actors
    assert all('fly' in anim.lower() for _, _, anim, _ in eagles), eagles

    log('Windmills', len(windmills), 'all movable', all(m == u.ComponentMobility.MOVABLE for _, m in windmills))
    assert len(windmills) == 7 and all(m == u.ComponentMobility.MOVABLE for _, m in windmills)

    log('Sequences', seq_actors)
    assert len(seq_actors) == 1 and seq_actors[0][2] is True and seq_actors[0][3] == -1 and seq_actors[0][4] == 29

    log('Grass scatter instances', grass_count, 'Dust motes', dust_count)
    assert grass_count >= 30000 and dust_count >= 500

    log('Ambience', amb_actors)
    assert len(amb_actors) == 1 and amb_actors[0][1] == 'SW_ValleyBreeze' and amb_actors[0][2] is True

    log('Bell tower anchors and height including foundations (m)', tall)
    rig = collections.Counter(a.get_class().get_name() for a in actors if not isinstance(a, u.StaticMeshActor))
    log('Rig', dict(rig))
    assert rig['CameraActor'] == 6 and rig['PlayerStart'] == 1
    assert len(tall) == 9 and any(abs(p[0] + 58) < .02 and abs(p[1] - 220) < .02 for p, h in tall)
    log('VERIFIED')

try:
    check()
except Exception:
    log(traceback.format_exc())
    raise
