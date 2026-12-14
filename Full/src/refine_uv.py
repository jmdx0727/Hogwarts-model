"""Optional secondary metric UV channel for the millwork. Keep the active render layer intact."""
import bpy, numpy as np, json,hashlib
from pathlib import Path
B=Path(__file__).resolve().parents[1];D=bpy.data;S=bpy.context.scene
assert D.filepath.endswith('Hogwarts_Full_ArtMaster_R16.blend')
geo=json.loads((B/'logs/geometry.json').read_text(encoding='utf8'))['byMesh']
changed={}
def check(u):
    a0,b0,c0=u[tri].transpose(1,0,2)
    ab=b0-a0;ac=c0-a0
    return (np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])<=2e-10)&nz
def read_uv(uv):
    arr=np.empty((len(me.loops),2),'f');uv.data.foreach_get('uv',arr.ravel())
    return arr
for name,v in geo.items():
    if v['collapsedUV']==0:continue
    me=D.meshes[name]
    layers=me.uv_layers;idx=layers.active_index;render=next(i for i,l in enumerate(layers) if l.active_render)
    orig=read_uv(layers.active)
    xyz=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
    lp=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',lp)
    tri=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',tri.ravel())
    polygons=np.empty(len(tri),'i');me.loop_triangles.foreach_get('polygon_index',polygons)
    a,b,c=xyz[lp[tri]].transpose(1,0,2)
    norm=np.cross(b-a,c-a);nz=np.linalg.norm(norm,axis=1)>2e-9
    bad=check(orig)
    damaged=np.unique(polygons[bad])
    f0=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',f0)
    faceN=np.empty((len(me.polygons),3),'f');me.polygons.foreach_get('normal',faceN.ravel())
    axis=np.abs(faceN).argmax(axis=1)
    isbad=np.zeros(len(me.polygons),bool);isbad[damaged]=True
    loops=np.repeat(np.arange(len(f0)),np.diff(np.append(f0,len(lp))))
    corrected=orig.copy()
    for ax,axes in enumerate([(1,2),(0,2),(0,1)]):
        ci=np.flatnonzero((axis[loops]==ax)&isbad[loops])
        corrected[ci]=xyz[lp[ci]][:,axes]
    # Map residual warped n-gons to a non-axial plane, preserving per-face continuity.
    more=check(corrected)
    if more.any():
        isbad[:]=False;isbad[np.unique(polygons[more])]=True
        ci=np.flatnonzero(isbad[loops]);v0=xyz[lp[ci]]
        corrected[ci,0]=.8*v0[:,0]-.6*v0[:,1]
        corrected[ci,1]=.48*v0[:,0]+.64*v0[:,1]+.6*v0[:,2]
    layer=layers.new(name='FabricMetric',do_init=False)
    layer.data.foreach_set('uv',corrected.ravel())
    layers.active_index=idx;layers[render].active_render=True;me.update()
    assert np.array_equal(orig,read_uv(layers.active)) and layers[render].active_render
    changed[name]={'original':int(bad.sum()),'secondLayer':int(check(read_uv(layer)).sum()),'reprojectedFaces':len(damaged),'originalActive':layers[idx].name,'originalSHA256':hashlib.sha256(orig.tobytes()).hexdigest()}
D.objects['Boathouse.Descent']['region']='Boathouse.Descent'
S['UV audit']='FabricMetric secondary UV for collapsed trims. Render channel untouched. Tiling, not an atlas.'
summary={'meshes':len(changed),'sourceCollapsed':sum(z['original'] for z in changed.values()),'remaining':sum(z['secondLayer'] for z in changed.values())}
print('METRIC',summary,flush=True)
(B/'logs/metric.json').write_text(json.dumps(dict(summary=summary,changed=changed),ensure_ascii=False,indent=1),encoding='utf8')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(B/'masters/Hogwarts_Full_ArtMaster_R16_UV.blend'),compress=True)

