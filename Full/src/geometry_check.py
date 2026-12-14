"""Check base geometry, in local units, across all catalogued modules. No editing or saving."""
import bpy,numpy as np,json
from pathlib import Path
b=Path(__file__).resolve().parents[1]
a=json.loads((b/'logs/survey.json').read_text(encoding='utf-8'))
log={};summary={}
for k,v in a.items():
    keys=list(v['meshList'])
    for name in keys:
        if name in log:continue
        mesh=bpy.data.meshes.get(name)
        if mesh is None:raise ValueError(name)
        pts=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pts.ravel())
        idx=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',idx)
        tris=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('loops',tris.ravel())
        uvs=np.empty((len(mesh.loops),2),'f')
        mesh.uv_layers.active.data.foreach_get('uv',uvs.ravel())
        assert bool(np.isfinite(pts).all() and np.isfinite(uvs).all())
        p,q,r=pts[idx[tris]].transpose(1,0,2);u,v0,w=uvs[tris].transpose(1,0,2)
        ar=.5*np.linalg.norm(np.cross(q-p,r-p),axis=1)
        ab,ac=v0-u,w-u
        uv=.5*np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])
        nz=ar>1.e-9;zw=uv<=1.e-10
        # Mesh edges with <=1 users or seams between shells are flags, not proof of rendering errors.
        loops=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('edge_index',loops)
        adj=np.bincount(loops,minlength=len(mesh.edges))
        log[name]=dict(triangles=len(ar),tiny=int((~nz).sum()),collapsedUV=int((nz&zw).sum()),flagAreaM2=round(float(ar[zw].sum()),5),openEdges=int((adj==1).sum()),overusedEdges=int((adj>2).sum()))
    summary[k]={s:round(sum(log[name][s] for name in keys),4) for s in log[keys[0]]}
print('CHECKED',len(log),'MESHES',len(summary),'ZONES')
print('UNIQUE',[(s,round(sum(a0[s] for a0 in log.values()),3)) for s in next(iter(log.values()))])
(b/'logs/geometry.json').write_text(json.dumps(dict(byMesh=log,byRegion=summary),ensure_ascii=False,indent=1),encoding='utf-8')
