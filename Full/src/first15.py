run('catalog')
for key,(cn,tags,center,direction,width,target,eye) in catalog.items():
    c=V(center);v=V(direction).normalized()
    camera(key+'F',c+v*width*2.17,c,41)
    camera(key+'M',c+v*width*1.064,c,39)
    camera(key+'N',eye,target,48)
# Keep the frame & original exposure information separate from changes to the stonework.
logs={}
for f in (1,180,300,420,540):
    S.frame_set(f)
    lights={o.name:[tuple(round(x,3) for x in o.rotation_euler),round(o.data.energy,4)] for o in S.objects if o.type=='LIGHT' and not o.hide_render and o.data.type in ['SUN','AREA']}
    world={str(n.name)+' '+str(n.label):[str(a.default_value)[:45] for a in n.inputs if hasattr(a,'default_value')][:3] for n in S.world.node_tree.nodes if n.type in ['BACKGROUND','MIX_RGB','TEX_ENVIRONMENT','TEX_SKY']}
    logs[f]=[S.view_settings.exposure,S.view_settings.view_transform,lights,world]
(base/'logs/keys.json').write_text(json.dumps(logs,ensure_ascii=False),encoding='utf8')
S.frame_set(180)

