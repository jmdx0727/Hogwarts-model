"""Validate on-disk alternate UVs. Publish only an extra architecture file, preserving the reviewed files."""
import bpy,json,runpy,hashlib,numpy as np
from pathlib import Path
B=Path(__file__).resolve().parents[1];D=bpy.data;S=bpy.context.scene
assert D.filepath.endswith('R16_UV.blend')
rep=json.loads((B/'logs/metric.json').read_text(encoding='utf8'))
for name,r in rep['changed'].items():
    me=D.meshes[name];assert me.uv_layers.active.name==r['originalActive']
    uv=np.empty((len(me.loops),2),'f')
    me.uv_layers.active.data.foreach_get('uv',uv.ravel())
    assert r['originalSHA256']==hashlib.sha256(uv.tobytes()).hexdigest()
    new=me.uv_layers['FabricMetric'];assert not new.active_render
    new.data.foreach_get('uv',uv.ravel());assert np.isfinite(uv).all()
    xyz=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
    lp=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',lp)
    tri=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',tri.ravel())
    a,b,c=xyz[lp[tri]].transpose(1,0,2)
    nz=np.linalg.norm(np.cross(b-a,c-a),axis=1)>2e-9
    u,v,w=uv[tri].transpose(1,0,2);p,q=(v-u),(w-u)
    assert not np.any((np.abs(p[:,0]*q[:,1]-p[:,1]*q[:,0])<=2e-10)&nz),name
print('SECONDARY UV VERIFIED',len(rep['changed']),flush=True)
src=(B/'src/publish.py').read_text(encoding='utf-8-sig')
exec(src[src.index('def library('):src.index("record=dict(master")])
print(library('Architecture_UV',{c for k,c in bins.items() if k not in ['Ground','Botany','Lighting','Survey Cameras']}),flush=True)

