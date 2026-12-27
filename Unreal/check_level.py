"""Reload the saved UE level, check the eight imports and the camera rig."""
from pathlib import Path
import unreal as u, json, collections, traceback
here=Path(__file__).resolve().parent
report=here/'check.log'
report.write_text('',encoding='utf-8')
def log(*args):
    with report.open('a',encoding='utf8') as f:print(*args,file=f)
def check():
    manifest=json.loads((here.parent/'Blender'/'UE5_Cities'/'manifest.json').read_text(encoding='utf8'))
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Maps/AeralisValley')
    actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    counts=collections.Counter()
    meshes={}
    bad=[]; mats=set();no_mat=set();tall=[];slots=0
    for a in actors:
        if not isinstance(a,u.StaticMeshActor):continue
        c=a.static_mesh_component
        mesh=c.static_mesh
        if mesh is None:bad.append(a.get_actor_label());continue
        path=mesh.get_path_name()
        area=path.split('/')[3]
        counts[area]+=1
        if path not in meshes:
            meshes[path]=mesh
            for n in range(c.get_num_materials()):
                slots+=1
                m=c.get_material(n)
                if not m or '/Engine/EngineMaterials/Default' in m.get_path_name():no_mat.add(path)
                else:mats.add(m.get_path_name())
        if area.startswith(('06','07','08')) and 'Bell_tower' in path:
            p=a.get_actor_location()
            bounds=a.get_actor_bounds(False)
            tall.append((tuple(round(x/100,2) for x in (p.x,p.y,p.z)),round(bounds[1].z*.02,2)))
    log('Engine',u.SystemLibrary.get_engine_version())
    log('Mesh actors',sum(counts.values()),'unique meshes',len(meshes),'materials',len(mats),'slots',slots)
    for item in manifest['sectors']:
        stem=Path(item['file']).stem
        log(stem,counts[stem],item['objects'])
    log('Missing geometry',bad[:10],'Missing materials',sorted(no_mat)[:20])
    log('Bell tower anchors and height including foundations (m)',tall)
    rig=collections.Counter(a.get_class().get_name() for a in actors if not isinstance(a,u.StaticMeshActor))
    log('Rig',dict(rig))
    assert not bad and not no_mat
    assert all(counts[Path(item['file']).stem]==item['objects'] for item in manifest['sectors'])
    assert rig['CameraActor']==6 and rig['PlayerStart']==1
    assert len(tall)==9 and any(abs(p[0]+58)<.02 and abs(p[1]-220)<.02 for p,h in tall)
    log('VERIFIED')
try:check()
except Exception:
    log(traceback.format_exc())
    raise
