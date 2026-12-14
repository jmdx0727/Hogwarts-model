"""Blender 4.5 / Cycles. Independent static camera proofs, in metres, Z up."""
import bpy,bmesh,sys,os,time,math,json,random
import numpy as np
from pathlib import Path
from math import sin,cos,tau,radians,atan2,pi,sqrt,exp,hypot,floor
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
def run(key):
    p=base/'src'/(key+'.py')
    exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())
def tr(x=0,y=0,z=0):return M.Translation((x,y,z))
def rz(a):return M.Rotation(a,4,'Z')
def sc(x,y,z):return M.Diagonal((x,y,z,1))
def P(x,y,z=0):return V(((x-900)*.2926,(750-y)*.2926,z))
def group(key):
    if key in D.collections:return D.collections[key]
    c=D.collections.new(key);S.collection.children.link(c);return c
def obj(key,data,col,mat):
    o=O.new(key,data);col.objects.link(o);o.matrix_world=mat;return o
D=bpy.data;O=D.objects;S=bpy.context.scene
stage,roll,W,N,*views=sys.argv[sys.argv.index('--')+1:]
W=int(W);N=int(N);out=base/'shots'/roll;out.mkdir(parents=True,exist_ok=True)
S.frame_set(180);R=S.render;rig=group('Full | survey cameras')
def camera(key,eye,target,lens,stop=9):
    cam=O.get('Proof.'+key) or obj('Proof.'+key,D.cameras.new('Study '+key),rig,tr())
    cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
    c=cam.data;c.lens=lens;c.sensor_fit='HORIZONTAL';c.clip_start=.095;c.clip_end=6800
    c.dof.use_dof=True;c.dof.focus_distance=(V(target)-V(eye)).length;c.dof.aperture_fstop=stop
    cam['aim']=tuple(target)
    return cam
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type=os.environ.get('FULL_GPU','CUDA');pref.refresh_devices()
for d in pref.devices:d.use=d.type==pref.compute_device_type and '4060' in d.name
assert any(d.use for d in pref.devices)
print('OPEN',D.filepath,stage,[(d.name,d.type) for d in pref.devices if d.use],flush=True)
bpy.context.preferences.filepaths.save_version=0
S.render.engine='CYCLES';S.cycles.device='GPU';R.use_persistent_data=True
S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True
S.cycles.denoising_prefilter='ACCURATE';S.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
S.cycles.denoising_use_gpu=True;R.resolution_percentage=100;R.use_motion_blur=False
R.image_settings.file_format='PNG';R.image_settings.color_mode='RGB';R.image_settings.color_depth='16'
run('angles')
if stage=='before':
    inventory={o.name:[o.users_collection[0].name,len(o.data.vertices),[m.name for m in o.data.materials if m],[l.name for l in o.data.uv_layers],list(o.location),list(o.dimensions)] for o in S.objects if o.type=='MESH' and not o.hide_render and o.users_collection}
    (base/'logs/baseline.json').write_text(json.dumps(inventory,ensure_ascii=False),encoding='utf8')
if stage not in ['before','read']:
    run('stone');run(stage)
    S.frame_set(180);S.camera=O.get('Proof.Day') or O['Proof.Lake'];S.cycles.samples=128;S.cycles.adaptive_min_samples=16;S.cycles.adaptive_threshold=.016
    R.resolution_x=3840;R.resolution_y=2160;R.filepath='//../shots/manual/'
    S.name='Hogwarts | HBP full exterior '+stage
    S['Edition']=stage+' | Built on HallArt 12cf347, independent archive'
    bpy.context.view_layer.update();bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'masters'/('Hogwarts_Full_ArtMaster_'+stage+'.blend')),compress=True)
    print('MASTER',D.filepath,flush=True)
bpy.context.view_layer.update()
def shot(key):
    if key.startswith('@'):return next(o for o in S.objects if o.name.startswith('Plate.'+key[1:]+'_'))
    return O['Proof.'+key]
R.resolution_x=W;R.resolution_y=round(W*9/16);S.cycles.samples=N
S.cycles.adaptive_min_samples=3 if N<24 else 8;S.cycles.adaptive_threshold=.055 if N<24 else .020
if W<2000:R.image_settings.color_depth='8'
schedule={'Dawn':60,'Dusk':300,'Night':420,'Winter':540}
meta={}
for v in views:
    o=shot(v)
    meta[v]={'frame':schedule.get(v,180),'device':pref.compute_device_type,'lens':o.data.lens,'matrix':[list(r) for r in o.matrix_world],'source':Path(D.filepath).name,'w':W,'h':R.resolution_y,'samples':N}
(out/'cameras.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
def render_batch(keys):
    print('BATCH',keys,W,N,S.frame_current,S.view_settings.exposure,flush=True)
    begin=time.time()
    if len(keys)==1:
        R.use_multiview=False;S.camera=shot(keys[0]);R.filepath=str(out/(keys[0]+'.png'))
    else:
        R.use_multiview=True;R.views_format='MULTIVIEW';R.image_settings.views_format='INDIVIDUAL'
        for view in list(R.views):view.use=False
        for i,key in enumerate(keys):
            suffix='_'+key
            name='StillCam'+suffix
            cam=O.get(name) or obj(name,shot(key).data,rig,shot(key).matrix_world.copy())
            view=R.views.get(key) or R.views.new(key)
            view.use=True;view.camera_suffix=suffix;view.file_suffix=suffix
            if not i:S.camera=cam
        R.filepath=str(out/'plate.png')
    bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
    print('COMPLETE',keys,round(time.time()-begin,3),flush=True)
batch=21 if W<2000 else 3
for f in dict.fromkeys(schedule.get(v,180) for v in views):
    S.frame_set(f)
    targets=[v for v in views if schedule.get(v,180)==f]
    for j in range(0,len(targets),batch):render_batch(targets[j:j+batch])

if roll=='Final':
    # Reuse the allocated device session, no simultaneous Blender jobs on the GPU.
    views='HallN StairN EntranceN FrontN ObservatoryN CrossingN BelfriesN NaveN LibraryN WestN RavineN GatewayN GreatQuadN TurretsN HospitalN ClockfaceN CloisterN TrainN TrestleN StoneN LinkN ArchesN HothouseN OwlsN LandingN StepsideN LodgeN PitchN'.split()
    W=1920;N=20;S.frame_set(180);R.resolution_x=W;R.resolution_y=1080;S.cycles.samples=N
    S.cycles.adaptive_min_samples=6;S.cycles.adaptive_threshold=.028
    out=base/'shots'/'Details';out.mkdir(parents=True,exist_ok=True)
    meta={v:{'frame':180,'lens':shot(v).data.lens,'matrix':[list(row) for row in shot(v).matrix_world],'source':Path(D.filepath).name,'w':W,'h':1080,'samples':N,'device':pref.compute_device_type} for v in views}
    (out/'cameras.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    for j in range(0,len(views),8):render_batch(views[j:j+8])

