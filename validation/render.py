"""Reopen the sealed scene. Only working-memory properties are changed."""
import bpy as B,sys,math
from pathlib import Path
C=B.context;S=C.scene;D=B.data
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
ctl=D.objects['VANE | settings']
rig=D.objects['VANE | rig']
views={o.name[:2]:o for o in S.objects if o.type=='CAMERA'}
assert len(views)==7
def picture(key,prefix,wind=6,bearing=28,blink=0,smile=0,tilt=0,turn=0):
    S.camera=views[key]
    ctl['Wind']=float(wind);ctl['Bearing']=float(bearing)
    ctl['Blink.R']=float(blink);ctl['Smile']=float(smile)
    rig.pose.bones['Forearm.L'].rotation_euler.x=math.radians(tilt)
    rig.pose.bones['Head'].rotation_euler.y=math.radians(turn)
    rig.update_tag();ctl.update_tag();C.view_layer.update()
    S.render.filepath=str((out/(prefix+key+'.png')).resolve())
    B.ops.render.render(write_still=True)
    print('PLATE',key,S.cycles.device,S.cycles.samples,S.render.resolution_percentage,wind,bearing,blink,smile,tilt,turn,flush=True)
if '--preview'in args:
    S.cycles.device='CPU';S.cycles.samples=4;S.render.resolution_percentage=15
    picture('01','preview')
else:
    if '--optix' in args:
        cfg=C.preferences.addons['cycles'].preferences
        cfg.compute_device_type='OPTIX';cfg.refresh_devices()
        for d in cfg.devices:d.use=d.type=='OPTIX'
        assert any(x.use for x in cfg.devices)
        S.cycles.device='GPU';S.cycles.denoiser='OPTIX'
    picture('01','edition')
    picture('02','edition',blink=1,smile=.8)
    picture('03','edition',wind=17,bearing=77,tilt=10,turn=14)
    picture('04','edition')
    picture('05','edition',wind=17,bearing=80)
