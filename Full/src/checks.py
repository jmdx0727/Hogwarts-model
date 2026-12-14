"""Independent library append & survey-angle checks. No rendering or file mutation in this process."""
from pathlib import Path
import bpy, json, math
root=Path(__file__).resolve().parents[1];D=bpy.data
checks={}
for item in ['Cameras','Materials','Architecture','Landscape']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with D.libraries.load(str(root/'assets'/(item+'.blend')),link=False) as (names,append):
        if item=='Materials':
            append.materials=names.materials
            append.worlds=names.worlds
        else:append.collections=[n for n in names.collections if n.startswith('Exterior - ')]
    if item=='Materials':assert len(D.materials)>=55
    else:
        for c in append.collections:
            assert c and c.asset_data and len(c.objects), str(c)
            bpy.context.scene.collection.children.link(c)
    ims=[i for i in D.images if i.source=='FILE'];bad=[i.name for i in ims if not i.packed_file]
    checks[item]=dict(objects=len(D.objects),images=len(ims),unpacked=bad,collections=len(D.collections),assetMarks=sum(bool(c.asset_data) for c in D.collections))
    assert not bad
    print('APPENDED',item,checks[item],flush=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'masters/Hogwarts_Full_ArtMaster_R16.blend'))
S=bpy.context.scene
assert S.camera.name=='Proof.Day' and S.render.engine=='CYCLES' and S.cycles.device=='GPU'
assert S.render.resolution_x==3840 and S.render.resolution_y==2160 and S.render.resolution_percentage==100
assert S.view_settings.view_transform=='AgX'
state={}
for f,v in [(60,'Dawn'),(180,'Day'),(300,'Dusk'),(420,'Night'),(540,'Winter')]:
    S.frame_set(f);m=D.materials['Plate • Welsh slate']
    rate=next(n for n in m.node_tree.nodes if n.label=='Spindrift').inputs[1].default_value
    light=D.objects['Autumn sun'];world=S.world
    wts={n.label:n.outputs[0].default_value for n in world.node_tree.nodes if n.label.startswith('Weight ')}
    assert rate==int(f==540) and wts['Weight '+v]>.01
    assert S.objects.get('Proof.'+v) and light.data.energy>0
    state[v]=dict(exposure=S.view_settings.exposure,snow=rate,hdri=wts,energy=light.data.energy,elevation=90-math.degrees(light.rotation_euler.x),aza=math.degrees(light.rotation_euler.z))
checks['presets']=state
assert len(set(round(u['exposure'],3) for u in state.values()))==5
checks['render']={p:getattr(S.cycles,p) for p in ['max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces','volume_bounces','denoiser','use_denoising','use_adaptive_sampling','samples']}
checks['linkedFiles']=[lib.name for lib in D.libraries]
checks['geoModules']=[o.name for o in S.objects if o.get('edition') and not o.hide_render]
print('MASTER',len(S.objects),len(checks['geoModules']),checks['render'],flush=True)
(root/'logs/check.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
