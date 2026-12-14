# Five physical exposures, one source of directional shadows. Keep the five existing HDR plates.
sky=next(n for n in S.world.node_tree.nodes if n.type=='TEX_SKY')
mix=next(n for n in S.world.node_tree.nodes if n.label=='HDR + single solar sky')
bg=next(n for n in S.world.node_tree.nodes if n.type=='BACKGROUND')
tint=next(n for n in S.world.node_tree.nodes if n.label=='Twilight skylight balance')
sun=O['Autumn sun']
S.cycles.max_bounces=9;S.cycles.diffuse_bounces=4;S.cycles.glossy_bounces=4
S.cycles.transmission_bounces=6;S.cycles.volume_bounces=1
S.cycles.use_light_tree=True
S.view_settings.view_transform='AgX'
for f,alt,az,pow0,col,ev,nishita,strength,dust,fil in [
    (60,8,-73,3.24,(1,.588,.269),.976,.087,1.34,2.52,(.857,1.019,1.257,1)),
    (180,32,14,5.36,(1.,.873,.699),.51,.22,1.379,1.14,(.99,1.,1.03,1)),
    (300,5,62,4.211,(1.,.47,.22),1.089,.167,1.336,2.88,(.851,1.02,1.328,1)),
    (420,32,-29,1.34,(.398,.62,1),.881,0.,1.13,1.,(.561,.79,1.259,1)),
    (540,18,-14,2.84,(.832,.923,1.),.384,.198,1.48,1.7,(.869,.969,1.122,1))]:
    S.frame_set(f);angle=radians(az)
    sun.rotation_euler=(radians(90-alt),0,angle);sun.keyframe_insert('rotation_euler',frame=f)
    sun.data.energy=pow0;sun.data.color=col;sun.data.angle=.036 if f==540 else .022
    for a in ['energy','color','angle']:sun.data.keyframe_insert(a,frame=f)
    S.view_settings.exposure=ev;S.view_settings.keyframe_insert('exposure',frame=f)
    sky.sun_elevation=radians(alt);sky.sun_rotation=angle-pi;sky.dust_density=dust
    for att in ['sun_elevation','sun_rotation','dust_density']:sky.keyframe_insert(att,frame=f)
    for sock,value in [(mix.inputs[0],nishita),(bg.inputs[1],strength),(tint.inputs[0],1.),(tint.inputs[2],fil)]:
        if not sock.is_linked:animate(sock,[(f,value)])
    for o in list(S.objects):
        if o.type!='LIGHT' or not o.name.startswith(('Hall lantern','West pier lamps')):continue
        o.data.energy={60:830,180:0,300:3360,420:2590,540:985}[f]
        o.data.keyframe_insert('energy',frame=f)
    print('STATE',f,S.view_settings.exposure,[(n.label,round(n.outputs[0].default_value,3)) for n in S.world.node_tree.nodes if n.type=='VALUE'],flush=True)

# Wind scoured snow uses world-space normals and a broken edge. Leave hand cast glass and vertical walls exposed.
for m0 in [slate,dress,ash,metal,oak,brass]+[mm for mm in D.materials if mm.name.startswith(('Plate • Lime','Plate • Roofing','Plate • Blue','Plate • Splay','Plate • Quoin')) or mm.get('snowable') or mm.name in ('coastal_cliff_02','coastal_cliff_04','coast_rocks_05','rock_face_01','mountainside')]:
    if not m0.use_nodes:continue
    bs=next((n for n in m0.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs:continue
    gx=node(m0,'NewGeometry',-743,1990)
    up=node(m0,'SeparateXYZ',-500,2090);link(m0,up,0,gx.outputs['True Normal'])
    nn=node(m0,'TexNoise',-499,1740);link(m0,nn,0,gx.outputs['Position']);values(nn,{'Scale':1.161,'Detail':3.43})
    ad=node(m0,'Math',-272,1932,operation='MULTIPLY_ADD');link(m0,ad,0,nn.outputs[0]);link(m0,ad,1,.637);link(m0,ad,2,up.outputs[2])
    msk=node(m0,'MapRange',-49,2036);link(m0,msk,0,ad.outputs[0])
    low=.549 if m0==slate else .78
    values(msk,{'From Min':low,'From Max':low+.209})
    rate=node(m0,'Math',143,2021,operation='MULTIPLY',label='Spindrift');link(m0,rate,0,msk.outputs[0])
    animate(rate.inputs[1],[(60,0.),(180,0.),(300,0.),(420,0.),(540,1.)])
    for i,(sock,v) in enumerate([('Base Color',(.716,.782,.827,1)),('Roughness',(.818,.818,.818,1))]):
        old=bs.inputs[sock];a=node(m0,'MixRGB',345+205*i,1990)
        link(m0,a,0,rate.outputs[0]);link(m0,a,2,v)
        if old.is_linked:link(m0,a,1,old.links[0].from_socket)
        else:
            c=old.default_value;link(m0,a,1,tuple(c) if i==0 else (c,c,c,1))
        link(m0,bs,sock,a.outputs[0])
for k in ['Day','Dusk','Night','Winter','Dawn']:
    camera(k,(265,-277,103),(6,6,78),36.5)
camera('High',(227,-149,392),(9,26,45),31)
camera('Water',(180,-331,8),(3,-12,79),36)
camera('Rear',(-258,334,152),(1,28,78),37)
camera('Left',(-421,-121,112),(-13,26,74),36)
camera('Right',(398,100,118),(11,36,76),36)
for mark in list(S.timeline_markers):S.timeline_markers.remove(mark)
for f,k in [(60,'Dawn'),(180,'Day'),(300,'Dusk'),(420,'Night'),(540,'Winter')]:S.timeline_markers.new(k,frame=f)
S['Note']='Static view studies • 60 Dawn / 180 Day / 300 Dusk / 420 Night / 540 Winter. Film proportions inferred. Review pending.'
S.frame_start=60;S.frame_end=540

S.frame_set(180)
run('catalog');run('survey')

