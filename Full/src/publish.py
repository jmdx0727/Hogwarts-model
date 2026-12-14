"""Re-open and inspect the full master. Library collections live outside the production scene."""
import bpy,json,runpy
from pathlib import Path
from collections import Counter
B=Path(__file__).resolve().parents[1]
D=bpy.data;S=bpy.context.scene
assert D.filepath.endswith('Hogwarts_Full_ArtMaster_R16.blend')
print('REOPEN',S.name,S.render.engine,S.cycles.device,S.view_settings.view_transform,flush=True)
images={i.name:dict(type=i.source,packed=bool(i.packed_file),size=list(i.size),path=bpy.path.basename(i.filepath)) for i in D.images if i.source=='FILE'}
missing=[k for k,i in images.items() if not i['packed'] or not all(i['size'])]
print('IMAGES',len(images),'UNPACKED',missing,flush=True)
materials={m.name:dict(images=[n.image.name for n in m.node_tree.nodes if n.type in ('TEX_IMAGE','TEX_ENVIRONMENT') and n.image],nodeCount=len(m.node_tree.nodes)) for m in D.materials if m.use_nodes}
def library(name,data):
    path=B/'assets'/(name+'.blend')
    bpy.data.libraries.write(str(path),data,fake_user=True,compress=True)
    with D.libraries.load(str(path),link=False) as (src,_):
        print('LIBRARY',name,len(src.objects),len(src.collections),len(src.materials),len(src.images),flush=True)
        return dict(collections=sorted(src.collections),objectCount=len(src.objects),materialCount=len(src.materials),imageCount=len(src.images))
catalog=runpy.run_path(str(B/'src/catalog.py'))['catalog']
bins={key:D.collections.new('Exterior - '+key) for key in [*catalog,'Site','Stone Details','Botany','Ground','Lighting','Survey Cameras']}
for key,c in bins.items():
    c['zone']=catalog[key][0] if key in catalog else key
    c.asset_mark()
    c.asset_data.description=c['zone']+' / R16, world coordinates in metres'
    c.instance_offset=(0,0,0)
coll={}
for c in list(D.collections):
    for o in c.objects:coll[o.name]=c
for o in list(S.objects):
    c=coll.get(o.name)
    if o.hide_render or c and c.hide_render:continue
    if o.type=='CAMERA' and not o.name.startswith('Proof.'):continue
    ident=o.get('region') or o.name
    key=next((k for k,v in catalog.items() if ident.startswith(tuple(t for t in v[1].split('|') if t))),None)
    if o.type=='CAMERA':key='Survey Cameras'
    elif o.type=='LIGHT':key='Lighting'
    elif o.name.startswith(('Heather |','Grove.','Rooted | ','Black spruce','Moor grass','Ling heather','Bracken fern','Downy birch')):key='Botany'
    elif o.name.startswith(('Headland','Atmosphere','Ben.','Far corries','Submerged','BlackLake','Tracks','Outcrop | ','Schist | ','Weather.','Quay |')) or o.type=='MESH' and o.data.get('Source'):key='Ground'
    elif o.name.startswith('Conservation.'):key='Stone Details'
    elif c and c.name.startswith(('Study | 01','Study | 02','Study | 03','Carving |','r6 |','r10 |')) and key is None:key='Hall'
    elif 'Descent' in ident:key='Stepside'
    bins[key or 'Site'].objects.link(o)
print('LINKED',len(bins),flush=True)
record=dict(master=Path(D.filepath).name,render=S.render.engine,device=S.cycles.device,camera=S.camera.name,agx=S.view_settings.view_transform,images=images,unpacked=missing,materials=materials,inventory={key:len(c.objects) for key,c in bins.items()})
record['Architecture']=library('Architecture',{c for k,c in bins.items() if k not in ['Ground','Botany','Lighting','Survey Cameras']})
record['Landscape']=library('Landscape',{bins['Ground'],bins['Botany']})
record['Materials']=library('Materials',set(m for m in D.materials if m.use_nodes)|{S.world})
record['Cameras']=library('Cameras',{bins['Lighting'],bins['Survey Cameras'],S.world})
(B/'logs/reopen.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
print('PUBLISHED',len(record['materials']),flush=True)
