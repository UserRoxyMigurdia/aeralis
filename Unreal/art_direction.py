"""Shape late-afternoon light. Preserve the animated cloud material and wind."""
import unreal as u
from pathlib import Path
import traceback
root=Path(__file__).resolve().parent
log=root/'light.log'
log.write_text('',encoding='utf8')
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
def setvals(obj,**fields):
    for name,value in fields.items():
        try:obj.set_editor_property(name,value)
        except Exception as e:note('OPTION',name,str(e)[:160])
def light():
    levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
    assert levels.load_level('/Game/Maps/AeralisValley')
    ac=u.get_editor_subsystem(u.EditorActorSubsystem)
    actors=list(ac.get_all_level_actors())
    def one(kind):return next(a for a in actors if a.get_class().get_name()==kind)
    a=one('DirectionalLight')
    a.set_actor_rotation(u.Rotator(pitch=-29.0,yaw=-46.0,roll=0),False)
    sun=a.get_component_by_class(u.DirectionalLightComponent)
    sun.set_intensity(7.65)
    sun.set_light_color(u.LinearColor(1,.892,.723,1))
    setvals(sun,light_source_angle=1.0,dynamic_shadow_distance_movable_light=66000.,dynamic_shadow_cascades=4,
        cascade_distribution_exponent=2.35,shadow_bias=.37,shadow_slope_bias=.43,contact_shadow_length=.024,
        cast_cloud_shadows=True,cloud_shadow_strength=.58,cloud_shadow_on_surface_strength=.83,
        cloud_shadow_extent=6.,cloud_shadow_map_resolution_scale=1.,volumetric_scattering_intensity=1.65,
        enable_light_shaft_occlusion=True,occlusion_mask_darkness=.72,occlusion_depth_range=65000.)
    air=one('SkyAtmosphere').get_component_by_class(u.SkyAtmosphereComponent)
    setvals(air,sky_luminance_factor=u.LinearColor(1.04,1.18,1.37,1.),
            mie_scattering_scale=.0031)
    comp=one('SkyLight').get_component_by_class(u.SkyLightComponent)
    comp.set_intensity(1.06)
    comp.set_light_color(u.LinearColor(.74,.855,1.,1.))
    setvals(comp,lower_hemisphere_is_black=True,lower_hemisphere_color=u.LinearColor(.033,.05,.069,1.))
    fog=one('ExponentialHeightFog').get_component_by_class(u.ExponentialHeightFogComponent)
    setvals(fog,fog_density=.015,fog_height_falloff=.107,start_distance=11500.,fog_max_opacity=.78,
        fog_inscattering_luminance=u.LinearColor(.30,.49,.73,1.),directional_inscattering_exponent=7.2,
        directional_inscattering_luminance=u.LinearColor(.48,.58,.68,1.),enable_volumetric_fog=True,
        volumetric_fog_distance=124000.,volumetric_fog_scattering_distribution=.53,
        volumetric_fog_albedo=u.Color(188,220,255,255),volumetric_fog_extinction_scale=1.08,volumetric_fog_start_distance=6900.)
    post=next((a for a in actors if a.get_actor_label()=='Aeralis • Amber hour'),None)
    if post is None:
        post=ac.spawn_actor_from_class(u.PostProcessVolume,u.Vector(0,0,1000))
        post.set_actor_label('Aeralis • Amber hour')
        post.set_folder_path('00_Lighting')
    setvals(post,unbound=True,priority=3.)
    settings=post.get_editor_property('settings')
    for k,v in dict(auto_exposure_bias=-.11,bloom_intensity=.205,bloom_threshold=1.28,vignette_intensity=.238,
                    ambient_occlusion_intensity=1.08,ambient_occlusion_radius=158.,ambient_occlusion_power=1.7,
                    color_contrast=u.Vector4(1.04,1.043,1.035,1.055),
                    color_saturation=u.Vector4(1.03,1.,.96,1.065),
                    color_gain_shadows=u.Vector4(.94,1.01,1.09,1.),
                    color_gain_highlights=u.Vector4(1.043,1.016,.975,1.),
                    motion_blur_amount=0.,film_slope=.86,film_toe=.49).items():
        setvals(settings,**{'override_'+k:True,k:v})
    post.set_editor_property('settings',settings)
    note('cloud',one('VolumetricCloud').get_component_by_class(u.VolumetricCloudComponent).get_editor_property('material').get_path_name())
    assert levels.save_current_level()
    note('LIGHT SAVED')
try:light()
except Exception:
    note(traceback.format_exc());raise
