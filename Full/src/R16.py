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
    (60,9,-18,3.61,(1,.588,.269),1.07,.113,1.439,2.52,(.857,1.019,1.257,1)),
    (180,30,7,5.66,(1.,.873,.699),.306,.188,1.223,1.14,(.99,1.,1.03,1)),
    (300,5,62,4.211,(1.,.47,.22),1.157,.193,1.558,2.88,(.851,1.02,1.328,1)),
    (420,32,-29,1.34,(.454,.671,1),1.27,0.,1.37,1.,(.561,.79,1.259,1)),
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
        o.data.energy={60:830,180:0,300:3360,420:7120,540:985}[f]
        o.data.keyframe_insert('energy',frame=f)
    print('STATE',f,S.view_settings.exposure,[(n.label,round(n.outputs[0].default_value,3)) for n in S.world.node_tree.nodes if n.type=='VALUE'],flush=True)

# Wind scoured snow uses world-space normals and a broken edge. Leave hand cast glass and vertical walls exposed.
for m0 in [slate,dress,ash,metal,oak,brass]+[mm for mm in D.materials if mm.name.startswith(('Plate • Lime','Plate • Roofing','Plate • Blue','Plate • Splay','Plate • Quoin')) or mm.get('snowable') or mm.name in ('coastal_cliff_02','coastal_cliff_04','coast_rocks_05','rock_face_01','mountainside')]:
    if not m0.use_nodes:continue
    bs=next((n for n in m0.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs:continue
    gx=node(m0,'NewGeometry',-743,1990)
    up=node(m0,'SeparateXYZ',-500,2090);link(m0,up,0,gx.outputs['True Normal'])
    nn=node(m0,'TexNoise',-499,1740);link(m0,nn,0,gx.outputs['Position']);values(nn,{'Scale':.326,'Detail':3.147})
    ad=node(m0,'Math',-272,1932,operation='MULTIPLY_ADD');link(m0,ad,0,nn.outputs[0]);link(m0,ad,1,.603);link(m0,ad,2,up.outputs[2])
    msk=node(m0,'MapRange',-49,2036);link(m0,msk,0,ad.outputs[0])
    low=.431 if m0==slate else .78
    values(msk,{'From Min':low,'From Max':low+.183})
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
    camera(k,(284,-297,78),(6,4,64),29.55)
camera('High',(227,-149,392),(9,13,47),25.85)
camera('Water',(180,-331,8),(3,-12,71),32.7)
camera('Rear',(-258,334,152),(1,28,74),33)
camera('Left',(-421,-121,112),(-13,26,71),33)
camera('Right',(398,100,118),(11,36,73),31)
for mark in list(S.timeline_markers):S.timeline_markers.remove(mark)
for f,k in [(60,'Dawn'),(180,'Day'),(300,'Dusk'),(420,'Night'),(540,'Winter')]:S.timeline_markers.new(k,frame=f)
S['Note']='Static view studies • 60 Dawn / 180 Day / 300 Dusk / 420 Night / 540 Winter. Film proportions inferred. Review pending.'
S.frame_start=60;S.frame_end=540

S.frame_set(180)
# Conform the scan field to the supporting surface. Long shore-parallel striations instead of high contrast isolated blocks.
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
terrain=BVHTree.FromObject(O['Headland'],deps)
for g in (group('R14 | Structural crags'),group('r8 | Exposed rock and scree')):
    for o in list(g.objects):
        if o.type!='MESH' or not o.data.get('Source'):continue
        tag=o.data['Source'].split('/')[-1]
        if tag=='coast_rocks_05':continue
        a=o.matrix_world.copy();x,y,z=a.translation
        if g.name.startswith('r8'):
            if tag=='rock_face_01' and y<-110:mute(o)
            continue
        if tag=='mountainside' and x>42 and y>-34:
            mute(o);continue
        normal=V((a[0][1],a[1][1],0)).normalized()
        shift=.47 if tag=='rock_face_01' else 1.114
        a.translation+=normal*shift
        o.matrix_world=a@sc(1.28,.733,1.06)
# Add folded strata also to the continuous mesh. Weight by elevation and the true slope; level courtyards are locked.
land=O['Headland'];me=land.data
co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
no=np.empty_like(co);me.vertices.foreach_get('normal',no.ravel())
x,y,z=co.T
fac=np.clip((.891-abs(no[:,2]))*2.,0,1)*np.clip((46-z)*.227,0,1)*np.clip((z+1)*.2,0,1)
bed=z+.19*x-.137*y+1.27*np.sin(y*.163+x*.053)
dis=(1.24*np.sin(bed*.85)+.39*np.sin(bed*1.791)+.43*np.sin(.64*x-.451*y+bed*.767))*fac
co+=dis[:,None]*no
me.vertices.foreach_set('co',co.ravel());me.update()
# Fill the east abutment with overlapping long beds. No angular changes to the P1 plan.
rng=random.Random(1604)
scan=next(me for me in D.meshes if me.get('Source','').endswith('coastal_cliff_02'))
field=group('R16 | Shore bedding')
for (xx,yy),(x2,y2) in [((85,-12),(111,20)),((111,20),(141,61)),((141,61),(120,107)),((120,107),(111,163))]:
    angle=atan2(y2-yy,x2-xx)
    for j in range(3):
        for i in range(3):
            t=(i+.32+(.37 if j==1 else 0))/3
            x=xx+(x2-xx)*t;y=yy+(y2-yy)*t;z=(3,16,32)[j]+rng.uniform(-1,1)
            normal=V((sin(angle),-cos(angle),0));p=V((x,y,z))
            hit,*_=terrain.ray_cast(p+normal*40,-normal,73)
            if hit is None:continue
            sx=rng.uniform(.69,1.029);d=rng.uniform(.79,1.103)
            q=hit+normal*rng.uniform(.39,1.311);q.z-=6.73
            m=tr(*q)@rz(angle+rng.uniform(-.091,.119))@M.Rotation(rng.uniform(-.156,.123),4,'Y')@sc(sx,d,1.854 if j!=2 else 1.67)
            o=obj('Schist | return courses',scan,field,m);o['region']='Foreland'
del deps,terrain
# Remove the faceted pre-art shoreline and replace the highest talus with linked field assets.
shore=group('R16 | Talus fans')
bench=next(me for me in D.meshes if me.get('Source','').endswith('coast_rocks_05'))
for i,o in enumerate(list(S.objects)):
    if o.type!='MESH' or o.hide_render or not o.name.startswith('Conservation.Talus.'):continue
    mute(o)
    x,y,z=o.location
    if z>2.2 or i%4 or (117<x<180 and -108<y<-60):continue
    s=min(1.34,max(.26,o.dimensions.x*.213))
    q=obj('Shingle | toe',bench,shore,tr(x,y,z-.39*s)@rz(i*.753)@sc(s,1.39*s,1.11*s));q['region']='Foreland'
# The environment scan originally used an exposed planar lip on the south-west margin. Fold it below water level.
for o in list(S.objects):
    if o.name.startswith('coastal_cliff_02_a.002 | 6') or o.name.startswith('coastal_cliff_02_a.002 | 10'):
        o.location.y+=4.18;o.location.z-=2.517
    if o.type=='MESH' and o.name.startswith('Outcrop | ') and o.location.x>54 and o.location.y>-36:
        if o.data.get('Source','').endswith('coastal_cliff_02'):mute(o)
air=O['Atmosphere'].data.materials[0]
for nn in list(air.node_tree.nodes):
    if nn.type!='VOLUME_SCATTER' or not nn.inputs['Density'].is_linked:continue
    nc=node(air,'Math',nn.location.x-220,nn.location.y-440,operation='MULTIPLY',label='Clarity at water level')
    link(air,nc,0,nn.inputs['Density'].links[0].from_socket);link(air,nn,'Density',nc.outputs[0])
    animate(nc.inputs[1],[(60,.825),(180,.703),(300,.864),(420,.738),(540,.987)])
# Disrupt the horizontal construction joints by dipping all beds consistently
# with a fold axis beneath the northern wing. Scale length about scan centres.
for ob in list(field.objects):
    a=ob.matrix_world.copy();x,y,z=a.translation
    offset=3.51*sin(.084*y-.039*x)+1.57*sin(.165*y+.017*x)
    side=1 if cos(.053*y-.19*z)>-.113 else -1
    coeff=.918+.287*cos(.097*x+.037*y+.134*z)
    dip=.191*cos(.084*y-.039*x)+.074*cos(.165*y+.017*x)
    if z>18:offset=min(offset,1.74)
    a.translation.z+=offset
    ob.matrix_world=a@M.Rotation(-dip,4,'Y')@sc(side*coeff,1.131,.995+.069*sin(x))
# Root small communities at fractures and scatter fallen stones along breaks in the splash zone.
deps=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(next(iter(field.objects)),deps)
shrubs={o.name.split(' |')[0]:o.data for o in S.objects if ' | turf' in o.name}
forest=group('R16 | Ledge heath')
for ob in list(field.objects):
    m=ob.matrix_world;inv=m.inverted()
    for j in range(67):
        q=m@V((rng.uniform(-16,16),rng.uniform(-4.3,1.6),5))
        p,n0,_,_=tree.ray_cast(inv@V((q.x,q.y,80)),inv.to_3x3()@V((0,0,-1)))
        if p is None:continue
        hit=m@p
        if not 1<hit.z<42 or abs((inv.to_3x3().transposed()@n0).normalized().z)<.48:continue
        v=sin(.403*hit.x+.19*hit.z)+cos(.33*hit.y-.194*hit.z)
        if v<-.32:continue
        k='Ling heather' if v>.36 else 'Bracken fern'
        s=rng.uniform(.21,.56) if k=='Ling heather' else rng.uniform(.59,1.33)
        o=obj('Heather | rooted sill',shrubs[k],forest,tr(hit.x,hit.y,hit.z-.146)@rz(rng.uniform(0,tau))@sc(s,s,s*.82))
        o['region']='Ground cover'
del deps,tree
# Raise the aerial centreline to frame the entire tower group, with the boat landing as a limit point.
camera('High',(261,-198,440),(7,14,44),26.46)
run('catalog');run('survey')

