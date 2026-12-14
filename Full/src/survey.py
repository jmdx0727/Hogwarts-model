"""Estimate texel use per occupied mesh. Actual tiled repeats not accounted for."""
from collections import Counter
audit={}
cache={}
def check(o):
    me=o.data
    if me.name not in cache:
        uv=me.uv_layers.active;size=len(me.loops)
        data=dict(uv=uv.name if uv else '',uvArea=None,area=None,finite=None,sourcepx=0,
                  mats=[m.name for m in me.materials if m])
        if uv and size:
            a=np.empty((size,2),np.float32);uv.data.foreach_get('uv',a.ravel());data['finite']=bool(np.isfinite(a).all())
            loops=np.empty((len(me.loop_triangles),3),np.int32)
            me.loop_triangles.foreach_get('loops',loops.ravel())
            aa,bb,cc=a[loops].transpose(1,0,2)
            ab,ac=bb-aa,cc-aa
            data['uvArea']=round(float(np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]).sum())*.5,4)
            ar=np.empty(len(me.polygons),'f');me.polygons.foreach_get('area',ar)
            data['area']=round(float(ar.sum()),3)
            data['sourcepx']=max([0]+[n.image.size[0] for m in me.materials if m and m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image])
        cache[me.name]=data
    return cache[me.name]
active=[o for o in S.objects if o.type=='MESH' and not o.hide_render]
membership={o.name:[] for o in active}
for coll in D.collections:
    for ob0 in coll.objects:
        if ob0.name in membership:membership[ob0.name].append(coll)
for key,(cn,tags,*_) in catalog.items():
    tags=tuple(t for t in tags.split('|') if t);obs=[]
    for o in active:
        if any(c.hide_render for c in membership[o.name]):continue
        if (o.get('region') or o.name).startswith(tags) or (key=='Hall' and membership[o.name][0].name.startswith(('Study | 01','Study | 02','Study | 03','Carving |','r6 |'))):
            if key=='Arches' and (o.get('region') or o.name).startswith(('Viaduct.G','Viaduct.T','ViaductCourt','Viaduct.P')):continue
            if key=='Landing' and 'Descent' in o.get('region',o.name):continue
            obs.append(o)
    meshes={o.data.name:check(o) for o in obs};density=[]
    for o in obs:
        d=meshes[o.data.name]
        if d['area'] and d['uvArea'] and d['sourcepx']:
            density.append(d['sourcepx']*sqrt(d['uvArea']/d['area'])/max(.0001,abs(o.matrix_world.to_3x3().determinant())**(1/3)))
    audit[key]=dict(label=cn,instances=len(obs),meshCount=len(meshes),noUV=[k for k,d in meshes.items() if not d['uv']],bad=[k for k,d in meshes.items() if d['finite']==False or d['uvArea']==0],estimatedMedianPxM=round(float(np.median(density)),1) if density else None,meshList=meshes)
(base/'logs/survey.json').write_text(json.dumps(audit,ensure_ascii=False,indent=1),encoding='utf8')
print('SURVEY',[(k,d['meshCount'],len(d['bad'])) for k,d in audit.items()],flush=True)
