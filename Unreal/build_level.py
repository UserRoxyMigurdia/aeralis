"""UE 5.9 Python commandlet. Build a fresh, non-partitioned level from the exported districts."""
import unreal as ue
from pathlib import Path
import json, math, traceback, time, os
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'Blender'/'UE5_Cities'
MANIFEST=json.loads((SOURCE/'manifest.json').read_text(encoding='utf8'))
LOG=HERE/'build.log'
LOG.write_text('',encoding='utf8')
MAP='/Game/Maps/AeralisValley'
LEVEL=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ACTORS=ue.get_editor_subsystem(ue.EditorActorSubsystem)
ASSETS=ue.EditorAssetLibrary
def note(*parts):
    with LOG.open('a',encoding='utf8') as fp:print(time.strftime('%H:%M:%S'),*parts,file=fp)
def vec(p):return ue.Vector(p[0]*100,-p[1]*100,p[2]*100)
def rot(d):
    x,y,z=d
    return ue.Rotator(pitch=math.degrees(math.atan2(z,math.hypot(x,y))),yaw=math.degrees(math.atan2(-y,x)),roll=0)
def assign(o,key,v):
    try:o.set_editor_property(key,v)
    except Exception as e:note('OPTION',key,str(e)[:180])
def spawn(kind,name,pos,d=(1,0,0),folder='00_Lighting'):
    a=ACTORS.spawn_actor_from_class(kind,vec(pos),rot(d))
    a.set_actor_label(name)
    a.set_folder_path(folder)
    return a
def setup():
    sun=spawn(ue.DirectionalLight,'Golden Hour',(0,0,560),(1,.62,-.86))
    light=sun.get_component_by_class(ue.DirectionalLightComponent)
    light.set_mobility(ue.ComponentMobility.MOVABLE)
    light.set_intensity(5.9)
    light.set_light_color(ue.LinearColor(1,.875,.72,1))
    assign(light,'atmosphere_sun_light',True)
    assign(light,'dynamic_shadow_distance_movable_light',34000.)
    assign(light,'dynamic_shadow_cascades',3)
    assign(light,'light_source_angle',2.3)
    spawn(ue.SkyAtmosphere,'Sky atmosphere',(0,0,-20))
    sky=spawn(ue.SkyLight,'Sky fill',(0,0,266))
    comp=sky.get_component_by_class(ue.SkyLightComponent)
    comp.set_mobility(ue.ComponentMobility.MOVABLE)
    comp.set_intensity(1.37)
    assign(comp,'real_time_capture',True)
    if hasattr(ue,'VolumetricCloud'):
        spawn(ue.VolumetricCloud,'Windplane | clouds',(0,0,0))
    fog=spawn(ue.ExponentialHeightFog,'Valley haze',(0,0,18))
    mist=fog.get_component_by_class(ue.ExponentialHeightFogComponent)
    assign(mist,'fog_density',.008)
    assign(mist,'fog_height_falloff',.16)
    assign(mist,'start_distance',2000.)
    assign(mist,'fog_inscattering_luminance',ue.LinearColor(.31,.5,.67,1))
    labels=['01 Skyroot Balcony','02 Windplain Trail','03 Watershed','04 Crown Wards','05 Bridgewater','06 Market Lane']
    for i,c in enumerate(sorted(MANIFEST['cameras'],key=lambda v:v['name'])):
        actor=spawn(ue.CameraActor,labels[i],c['xyz_m'],c['look_dir'],'01_Cameras')
        comp=actor.get_component_by_class(ue.CameraComponent)
        aspect=.5625 if i<2 else 16/9
        fov=math.degrees(2*math.atan(.5*aspect*c['sensor_mm']/c['focal_length_mm']))
        comp.set_field_of_view(fov)
        assign(comp,'aspect_ratio',aspect)
        assign(comp,'constrain_aspect_ratio',True)
        if i==3:
            spawn(ue.PlayerStart,'Start | Skyroot south overlook',c['xyz_m'],c['look_dir'],'01_Cameras')
    note('Rig ready')
def build():
    note('Engine',ue.SystemLibrary.get_engine_version())
    extension=os.environ.get('AERALIS_ADD_SECTOR')
    if extension:
        assert any(Path(sec['file']).stem==extension for sec in MANIFEST['sectors'])
        if ASSETS.does_directory_exist('/Game/Districts/'+extension):raise RuntimeError('Sector already present')
        assert LEVEL.load_level(MAP)
    else:
        if ASSETS.does_asset_exist(MAP):
            raise RuntimeError('Map already exists. Use a clean project to rebuild without overwriting local edits.')
        assert LEVEL.new_level(MAP,False)
        setup()
        assert LEVEL.save_current_level()
    mgr=ue.InterchangeManager.get_interchange_manager_scripted()
    expected=len([a for a in ACTORS.get_all_level_actors() if isinstance(a,ue.StaticMeshActor)])
    for sector in MANIFEST['sectors']:
        file=SOURCE/sector['file']
        if extension and file.stem!=extension:continue
        note('BEGIN',file.name,sector['objects'])
        params=ue.ImportAssetParameters()
        params.is_automated=True
        params.replace_existing=True
        params.import_level=LEVEL.get_current_level()
        src=ue.InterchangeManager.create_source_data(str(file))
        before={a.get_path_name() for a in ACTORS.get_all_level_actors()}
        assert mgr.import_scene('/Game/Districts',src,params),file
        added=[a for a in ACTORS.get_all_level_actors() if a.get_path_name() not in before]
        meshes=[a for a in added if isinstance(a,ue.StaticMeshActor)]
        expected+=sector['objects']
        for a in added:
            a.set_folder_path('Districts/'+file.stem)
            if isinstance(a,ue.StaticMeshActor):
                c=a.static_mesh_component
                c.set_collision_profile_name('NoCollision')
                c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
                if c.static_mesh is None:note('NULL',a.get_actor_label())
        note('COUNT',file.name,len(meshes),'expected',sector['objects'])
        # Retry dirty packages if Windows still holds a transient staging file.
        saved=ASSETS.save_directory('/Game/Districts/'+file.stem,False,True)
        for delay in (.6,1.5,3):
            if saved:break
            time.sleep(delay)
            saved=ASSETS.save_directory('/Game/Districts/'+file.stem,True,True)
        note('SAVE',file.stem,saved,LEVEL.save_current_level())
    ASSETS.save_directory('/Game/Districts',True,True)
    ACTORS.set_selected_level_actors([])
    assert LEVEL.save_current_level()
    note('COMPLETE',len([a for a in ACTORS.get_all_level_actors() if isinstance(a,ue.StaticMeshActor)]),'expected',expected)
try:build()
except Exception:
    note(traceback.format_exc())
    raise
