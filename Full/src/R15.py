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

# Returns on the courtyard elevation. Lantern head and concentric water steps in the clock court.
key='Clock.Fountain';p=Part()
for z,r in [(50.18,3.11),(50.49,3.098),(50.811,2.989),(51.02,2.861)]:
    p.lathe(0,0,[(z-.082,r-.08),(z,r+.067),(z+.087,r+.083),(z+.158,r-.063)],dress,32)
p.lathe(0,0,[(51,.983),(51.247,1.176),(51.361,1.211),(51.52,1.036),(51.78,.923),(52.27,.811),(52.331,1.289),(52.481,1.35),(52.598,1.171)],dress,12)
for j in range(8):
    p.x=rz(pi*j/4);shaft(p,0,-.924,52.47,53.93,.119)
    p.bar((0,-1.01,52.227),(0,-1.451,52.41),.127,brass,10,.086)
    p.hoop(0,-1.068,53.43,.258,.047,dress,20,6)
    p.box(0,-1.073,53.852,.811,.319,.187,dress)
    p.bar((0,-1.164,54.04),(0,-.061,55.046),.072,dress,8)
p.x=tr();bud(p,0,0,54.948,.182,brass)
finish(p,'Clock court | carved fountain and spouts',O[key].matrix_world.copy(),key,.012)
camera('EntranceN',(44,-62,63),(32,-70,61),38)
camera('StairM',(150,-91,113),(16,-44,106),37)
camera('HospitalM',(-7,-18,78),(-31,-14,77),26)
camera('RavineM',(-11,24,81),(12,56,63),26)
camera('TurretsM',(-66,-131,99),(-37,-43,83),36)
camera('CloisterN',(-101,-22,54.44),(-91,-16,53),43)
# Remove exposed rectangular scanner margins by folding scan ends into the bed.
for me in [me for me in D.meshes if me.get('Source','').endswith(('mountainside','rock_face_01'))]:
    co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
    x,y,z=co.T
    k=np.clip(np.abs((x-np.min(x))/np.ptp(x)-.5)*6-2,0,1)
    t=np.clip((z/np.max(z)-.677)*3.096,0,1)
    z-=k**2*.14*z;y+=t*t*np.ptp(z)*.53
    me.vertices.foreach_set('co',co.ravel());me.update()
# Light from the open end of the ravine. Width tracks the aperture to sky.
for i,(x,y,h,sz,w) in enumerate([(1,30,76,18,7960),(30,13,78,17,4280)]):
    l=D.lights.new('Glen return '+str(i),'AREA');l.color=(.739,.861,1);l.shape='DISK';l.size=sz
    ob=obj(l.name,l,group('Court lighting'),tr(x,y,h))
    for f,k in [(60,.22),(180,1),(300,.18),(420,.027),(540,.94)]:
        l.energy=w*k;l.keyframe_insert('energy',frame=f)
bg=next(n for n in S.world.node_tree.nodes if n.type=='BACKGROUND')
if not bg.inputs[1].is_linked:bg.inputs[1].default_value=1.31
# A maintained clearing around the lodge, not a camera-specific exclusion.
for o in list(S.objects):
    if o.name.startswith(('Grove.Black','Grove.Downy')):
        bm=bmesh.new();bm.from_mesh(o.data)
        for v in list(bm.verts):
            if hypot(v.co.x+250,v.co.y-6)<23:bm.verts.remove(v)
        bm.to_mesh(o.data);bm.free();o.data.update()
    if o.name.startswith('Rooted | ') and hypot(o.location.x+250,o.location.y-6)<23 and ('spruce' in o.name or 'birch' in o.name):mute(o)
p=Part()
for i in range(16):
    a=i*pi/8;p.x=tr(83*cos(a),39*sin(a))@rz(a+pi/2)
    for j in range(4):
        p.x=tr(83*cos(a),39*sin(a))@rz(a+pi/2+j*pi/2)
        y=-3.419 if j%2 else -3.283
        for x in [-3.21,3.21]:
            p.bar((x,y,48),(x,y,64.096),.139,oak,8)
            p.bar((x,y,64),(0,0,70),.071,metal,7)
        for k in [49,52.937,56.1,59.28,62.34,63.96]:
            p.box(0,y,k,6.92,.226,.184,oak)
        for h in [54.11,57.28,60.39]:
            for x in [-2.08,0,2.08]:
                p.box(x,y-.081,h,1.618,.137,1.131,deep)
                for dx in [-.836,.836]:p.box(x+dx,y-.191,h,.115,.18,1.141,oak)
                p.box(x,y-.205,h-.129,1.926,.352,.145,oak)
                p.box(x,y-.192,h+.381,1.68,.113,.076,oak)
        for s in [-1,1]:p.bar((-3.31*s,y,48.2),(3.31*s,y,52.961),.132,oak,7)
finish(p,'Pitch | spectator boxes',O['Quidditch.Pitch'].matrix_world.copy(),'Quidditch.Pitch',.012)
camera('LodgeF',(-265,-39,71),(-250,7,37),36)
camera('LodgeM',(-259,-17,47),(-250,7,38),38)
camera('LodgeN',(-246,-7,39),(-249,4,37),35)
camera('PitchN',(-239,116,65),(-252,126,60),38)
run('survey')

