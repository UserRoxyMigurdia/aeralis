"""Bind the GLB skin textures to a native skeletal material and save the assets."""
import runpy,unreal as u,traceback
from pathlib import Path
root=Path(__file__).resolve().parent
lib=runpy.run_path(str(root/'finish_materials.py'),init_globals={'AERALIS_LIBRARY':True})
M=u.MaterialEditingLibrary
E=u.EditorAssetLibrary
logfile=root/'wings.log'
logfile.write_text('')
def report(*values):
    with logfile.open('a',encoding='utf8') as f:print(*values,file=f)

def apply():
    tex='/Game/Districts/03_TreeDistrict/Textures/'
    silk=E.load_asset(tex+'Emberwing_-_Sunkeeper_Concept')
    skin=E.load_asset(tex+'Sunkeeper_profile')
    white=E.load_asset('/Engine/EngineResources/WhiteSquareTexture')
    assert skin and silk and white
    if globals().get('REUSE_WING_MASTER'):
        m=E.load_asset('/Game/Materials/M_AeralisWings')
    else:
        m=master(skin)
    use=u.MaterialUsage.MATUSAGE_SKELETAL_MESH
    report('master',m.get_editor_property('used_with_skeletal_mesh'))
    bind(m,use,skin,silk,white)

def master(skin):
    m=lib['create_master']('M_AeralisWings')
    m.set_editor_property('used_with_skeletal_mesh',True)
    m.set_editor_property('two_sided',True)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
    base=lib['tex_param'](m,'Pigment',skin,u.MaterialSamplerType.SAMPLERTYPE_COLOR,-1040,-240)
    vertex=lib['expr'](m,u.MaterialExpressionVertexColor,-1040,100)
    tint=lib['vec_param'](m,'Livery',(1,1,1,1),-620,120)
    hue=lib['mul'](m,base,'RGB',vertex,'RGB',-700,-180)
    col=lib['mul'](m,hue,'',tint,'',-410,-140)
    lib['out_prop'](col,'',u.MaterialProperty.MP_BASE_COLOR)
    lib['out_prop'](lib['scalar_param'](m,'Sheen',.55,-430,70),'',u.MaterialProperty.MP_ROUGHNESS)
    glow=lib['scalar_param'](m,'Membrane',0.,-410,300)
    lit=lib['mul'](m,col,'',glow,'',-200,140)
    lib['out_prop'](lit,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib['finish_master'](m)
    return m

def bind(m,use,skin,silk,white):
    slots={
        'Dragon':{'Iris':(skin,(1.2,1.1,.9),.21,.12),'Ivory':(skin,(1.,.97,.91),.43,.025),
                  'Jade':(skin,(1.14,1.,.92),.51,.038),'Patinated_scales':(white,(1.17,.96,.82),.46,.03),
                  'Sun_silk':(silk,(1.27,.98,.72),.71,.19)},
        'Eagle':{'Wings':(white,(.18,.12,.075),.63,.01),'Head':(white,(.82,.75,.61),.61,0.),
                 'Beak':(white,(.9,.44,.069),.43,0.),'Claws':(white,(.37,.19,.04),.54,0.)}}
    for folder,parts in slots.items():
        mesh=E.load_asset('/Game/Wildlife/'+folder+('/sun' if folder=='Dragon' else '/eagle'))
        materials=mesh.get_editor_property('materials')
        updated=[]
        for slot in materials:
            name=slot.get_editor_property('material_interface').get_name().removeprefix('MI_Flight_')
            texture,color,rough,light=parts[name]
            path='/Game/Wildlife/'+folder
            label='MI_Flight_'+name
            mi=E.load_asset(path+'/'+label) if E.does_asset_exist(path+'/'+label) else lib['AT'].create_asset(
                label,path,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
            report(name,mi.get_class().get_name())
            assert isinstance(mi,u.MaterialInstanceConstant)
            M.set_material_instance_parent(mi,m)
            M.set_material_usage_override(mi,use,True,True)
            lib['set_tex'](mi,'Pigment',texture)
            lib['set_vec'](mi,'Livery',color)
            lib['set_scalar'](mi,'Sheen',rough)
            lib['set_scalar'](mi,'Membrane',light)
            M.update_material_instance(mi)
            lib['save_asset'](mi)
            slot.set_editor_property('material_interface',mi)
            updated.append(slot)
        mesh.set_editor_property('materials',updated)
        assert all(s.get_editor_property('material_interface').get_name().startswith('MI_Flight_')
                   for s in mesh.get_editor_property('materials'))
        lib['save_asset'](mesh)
    dust=E.load_asset('/Game/Foliage/DustMote/SM_DustMote')
    cfg=dust.get_editor_property('nanite_settings')
    cfg.set_editor_property('enabled',False)
    dust.set_editor_property('nanite_settings',cfg)
    lib['save_asset'](dust)
    report('WINGS READY')
try:apply()
except Exception:
    report(traceback.format_exc())
    raise
