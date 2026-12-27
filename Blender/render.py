import bpy,sys
from pathlib import Path
out=Path(__file__).resolve().parent/'views'
out.mkdir(exist_ok=True)
sc=bpy.context.scene
sc.render.use_stamp_filename=False
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='CUDA'
    p.refresh_devices()
    for d in p.devices:d.use=d.type=='CUDA'
    if any(d.use for d in p.devices):sc.cycles.device='GPU'
except Exception as ex:
    print(str(ex))
def arg(key,default):
    return sys.argv[sys.argv.index(key)+1] if key in sys.argv else default
sc.cycles.samples=int(arg('--samples','4'))
sc.render.resolution_percentage=int(arg('--pct','42'))
for f in arg('--cameras','12'):
    sc.frame_set(int(f))
    sc.render.resolution_x=900
    sc.render.resolution_y=1600
    if f in '3456':
        sc.render.resolution_x=1920
        sc.render.resolution_y=1080
    sc.render.filepath=str(out/(arg('--prefix','Frame')+f+'.png'))
    print(sc.camera.name,flush=True)
    bpy.ops.render.render(write_still=True)
