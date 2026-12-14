"""Package the corrected stair and only rock meshes affected by clearance trimming."""
import bpy,json
from pathlib import Path
D=bpy.data;B=Path(__file__).resolve().parents[1]
assert D.filepath.endswith('R16_Landing.blend')
check=json.loads((B/'logs/clearance.json').read_text(encoding='utf-8'))
disabled=['Boathouse.Descent','Descent | graded coping']
assert all(D.objects[name].hide_render for name in disabled)
c=D.collections.new('Replacement - boat landing')
names=['Landing | continuous mitred stair',*check['before']]
for k in names:
    o=D.objects[k];assert not o.hide_render and o.data.uv_layers.active
    c.objects.link(o)
c.asset_mark();c.asset_data.description='Stair and two cut beds / R16 / world metres. Disable older counterparts before use.'
assert all(i.packed_file for i in D.images if i.source=='FILE')
path=B/'assets/LandingCorrection.blend'
D.libraries.write(str(path),{c},fake_user=True,compress=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
with D.libraries.load(str(path),link=False) as (src,dst):dst.collections=src.collections
assert set(names)==set(o.name for o in dst.collections[0].objects)
assert all(i.packed_file for i in D.images if i.source=='FILE')
print('APPEND OK',names,'packed',len(D.images))
(B/'assets/replace.json').write_text(json.dumps({'disable':disabled+list(check['before']),'load':names},ensure_ascii=False,indent=2),encoding='utf8')

