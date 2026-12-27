"""Set usage on the imported instances only. Shared engine assets stay untouched."""
import unreal as u
from pathlib import Path
import traceback,time,os
root=Path(__file__).resolve().parent
log=root/'materials.log'
log.write_text('',encoding='utf8')
def report(*args):
    with log.open('a',encoding='utf8') as fp:print(*args,file=fp)
e=u.MaterialEditingLibrary
assets=u.EditorAssetLibrary
nano=u.MaterialUsage.MATUSAGE_NANITE
# Apply the Blender pigments to glTF's base colour multiplier.
tints={
    'sod0':(.48,1.42,.58),'sod1':(.76,1.46,.57),'sod2':(1.21,1.56,.64),
    'sod3':(1.59,1.3,.6),'sod4':(.48,1.01,.61),'sod5':(.68,1.09,.69),
    'oak':(.58,.44,.33),'bark':(.97,.83,.62),'grey':(.64,.72,.8),
    'rim':(1.32,1.28,1.16),'chalk':(1.26,1.32,1.36),'path':(1.39,1.26,1.11),
    'loam':(1.8,1.47,1.13),'ochre':(.94,.61,.34),'blue':(.41,.54,.7),
    'sea':(.64,1.01,.89),'copper':(.56,1.28,.82),'night':(.28,.39,.59),
    'leaf0':(.51,.77,.58),'leaf1':(.63,.92,.51),'leaf2':(.85,.96,.71),
    'leaf3':(1.04,1.14,.78),'wheat':(1.18,1.18,.97),'stand':(.61,.83,.68)}
def update():
    paths=assets.list_assets('/Game/Districts/'+os.environ.get('AERALIS_ADD_SECTOR',''),True,False)
    total=tinted=0
    missed=[]
    for key in sorted(str(k) for k in paths if '/Materials/' in str(k)):
        m=assets.load_asset(key)
        if not isinstance(m,u.MaterialInstanceConstant):continue
        options=e.get_vector_parameter_names(m)
        color=next((k for k in options if 'basecolorfactor' in str(k).lower().replace('_','').replace(' ','')),None)
        if not total:report('Vectors',list(map(str,options)))
        label=m.get_name().lower()
        if label in tints:
            if color is None or not e.set_material_instance_vector_parameter_value(m,color,u.LinearColor(*tints[label],1.0)):
                missed.append(label)
            else:tinted+=1
        e.set_material_usage_override(m,nano,True,True)
        e.update_material_instance(m)
        for i in range(6):
            if assets.save_loaded_asset(m,False):break
            time.sleep(.5+i*.15)
        else:raise RuntimeError('Save failed '+key)
        assert e.has_material_usage(m,nano),key
        total+=1
        if total%40==0:report('Saved',total)
    report('Total',total,'tinted',tinted,'unmatched',set(missed))
    assert total>0 and not missed
try:update()
except Exception:
    report(traceback.format_exc())
    raise
