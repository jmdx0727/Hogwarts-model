# Continuous terrain, bed-parallel scans, toe debris. No camera facing cards.
from mathutils import noise
rng=random.Random(14033);rngf=rng.uniform
G=group('R14 | Structural crags');T=group('R14 | Exposed shore');F=group('R14 | Ledge ecologies')
assets={me['Source'].split('/')[-1]:me for me in D.meshes if me.get('Source')}
plants={o.name.split(' |')[0]:o.data for o in S.objects if ' | turf' in o.name}
print('NURSERY',list(plants),list(assets),flush=True)
for o in list(S.objects):
    if o.name.startswith('Plane | ') and o.users_collection[0].name.endswith('Corrie skyline'):mute(o)
    if ' | turf' in o.name and o.location.xy.length>300:mute(o)
for key in ['Ben.0','Ben.1','Far corries']:
    o=O[key];o['region']='Highlands'
    md=o.modifiers.new('Erosion | broad slopes','SUBSURF');md.render_levels=1;md.levels=1
    for scale,ht in [(64,14.75),(23,4.15)]:
        tx=D.textures.new(key+' | outcrop '+str(scale),'MUSGRAVE')
        tx.noise_scale=scale;tx.musgrave_type='RIDGED_MULTIFRACTAL';tx.octaves=3.5
        md=o.modifiers.new('Scarp lines','DISPLACE');md.strength=ht;md.texture=tx;md.texture_coords='GLOBAL';md.direction='Z'
    for f in o.data.polygons:f.use_smooth=True
for k in ('Headland','BlackLake','Tracks'):O[k]['region']=k
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
land=BVHTree.FromObject(O['Headland'],deps);path=BVHTree.FromObject(O['Tracks'],deps)
stair=BVHTree.FromObject(O['Boathouse.Descent'],deps)
def site(x,y,bvh=land):
    return bvh.ray_cast(V((x,y,225)),V((0,0,-1)))[:2]
def sample(x,y):
    a,b=site(x,y)
    return a.z if a else -18.
def slope(x,y):
    v=V((sample(x-3,y)-sample(x+3,y),sample(x,y-3)-sample(x,y+3)))
    return v.normalized(),v.length/6
def plant(k,x,y,z,s):
    if k not in plants:return
    o=obj('Rooted | '+k,plants[k],F,tr(x,y,z-.158*s)@rz(rngf(0,tau))@sc(s,s,s*rngf(.91,1.12)))
    o['region']='Ground cover'
def rock(k,loc,a,w,d,h,ds,G):
    me=assets[k];m=tr(*loc)@rz(a)@M.Rotation(ds,4,'Y')@sc(w,d,h)
    o=obj('Outcrop | '+k,me,G,m);o['region']='Foreland'
    return o
for k,me in assets.items():
    v=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',v);v.shape=(-1,3)
    print('SCAN',k,v.min(0),v.max(0),flush=True)
# Preserve the original ledge and the stair corridor. Traverse fall-lines at several heights.
patches=[]
for level in [31,14,40,22,6]:
    placed=[]
    for _ in range(16500):
        x,y=rngf(-197,151),rngf(-130,206)
        if -61<x<40 and -135<y<-66:continue
        if abs(sample(x,y)-level)>3:continue
        fall,q=slope(x,y)
        if q<1.16 or any((x-a)**2+(y-b)**2<12**2 for a,b in placed):continue
        if site(x,y,stair)[0] or site(x,y,path)[0]:continue
        placed.append((x,y));yaw=atan2(fall.y,fall.x)+pi/2
        w=rngf(13,23);h=min(46-level+6,rngf(13,22))
        if x>119 and y<-38:continue
        typ='rock_face_01' if level==40 else ('coastal_cliff_02' if rng.random()<.65 else 'mountainside')
        if typ=='rock_face_01':w/=6;h/=3.65;d=1.12
        elif typ=='coastal_cliff_02':w/=34;h/=10;d=rngf(.64,1.12)
        else:w/=11;h/=10;d=rngf(1.53,2.34)
        p=(x+fall.x*.65,y+fall.y*.65,level-h*(1.86 if typ=='rock_face_01' else 5.5))
        o=rock(typ,p,yaw,w,d,h,rngf(-.156,.115),G);patches.append(o)
print('STRATA',len(patches),flush=True)

# Find scree fans at the toe of the slope and ground every tree in the evaluated terrain.
for i in range(22400):
    x,y=rngf(-270,240),rngf(-184,307)
    pt,n=site(x,y)
    if not pt or pt.z<-.84:continue
    z=pt.z
    if z<5.39 and (x<126 or y>-39) and not site(x,y,stair)[0]:
        s=rngf(.41,2.34)
        rock('coast_rocks_05',(x,y,z-.32*s),rngf(0,tau),s,s*rngf(.68,1.27),s*rngf(.66,1.13),rngf(-.21,.23),T)
        continue
    if n.z<.636 or z<4 or site(x,y,path)[0] or site(x,y,stair)[0]:continue
    if -117<x<126 and -108<y<164 and z>44:continue
    if -178<x<-100 and -22<y<-10:continue
    if hypot(x+168,y-101)<7 or hypot(x+250,y-7)<12:continue
    v=sin(x*.048)+cos(y*.082)+.661*sin(.142*y-.093*x)
    if i%3==0 and v>.12 and (x<-137 or y>180 or x>129 and y>55) and z>14:
        k='Downy birch' if z<29 or i%7==0 else 'Black spruce '+str(i%2)
        plant(k,x,y,z,rngf(.52,1.284)*min(1,z/27))
    elif v>-.82 and (abs(x)<181 and -121<y<208):
        plant('Ling heather' if i%9==0 else 'Bracken fern' if i%4==0 else 'Moor grass',x,y,z,rngf(.23,.489) if i%9==0 else rngf(.71,1.9))
print('FELL',len(T.objects),len(F.objects),flush=True)
# Crosswind capillary waves over the existing lake shader.
lake=D.materials['Loch']
for b in list(lake.node_tree.nodes):
    if b.type!='BSDF_PRINCIPLED':continue
    tc=node(lake,'NewGeometry',-1420,-880)
    vec=node(lake,'VectorMath',-1220,-880,operation='MULTIPLY')
    link(lake,vec,0,tc.outputs['Position']);link(lake,vec,1,(.67,2.83,1))
    noise1=node(lake,'TexNoise',-1010,-900)
    link(lake,noise1,0,vec.outputs[0]);values(noise1,{'Scale':1.3,'Detail':3.3,'Roughness':.54})
    bump=node(lake,'Bump',-782,-800)
    link(lake,bump,'Height',noise1.outputs[0]);values(bump,{'Strength':.282,'Distance':.033})
    if b.inputs['Normal'].is_linked:link(lake,bump,'Normal',b.inputs['Normal'].links[0].from_socket)
    link(lake,b,'Normal',bump.outputs[0]);b.inputs['IOR'].default_value=1.333
# The owl knoll and exposed western and eastern returns above the normal scree limit.
for z,r,N0 in [(44,15,9),(52,11.68,8),(61,8.29,7)]:
    for i in range(N0):
        a=tau*(i+.23*(z-44))/N0
        x=-168.25+r*cos(a);y=101.47+r*sin(a)
        rock('mountainside',(x,y,z-2.8),a+pi/2,rngf(1.25,1.628),1.61,rngf(1.09,1.26),.105*sin(a),G)
for i in range(34):
    x,y=rngf(-184,-153),rngf(87,116)
    if 5.1<hypot(x+168,y-101)<8.84:
        plant('Ling heather',x,y,sample(x,y),rngf(.34,.92))
for a,b,yaw in [((73,-48,29),(85,-36,22),-.31),((98,-72,9),(83,-57,11),1.15),((-105,-34,28),(-49,-63,19),-.78),((51,-37,35),(68,-35,34),1.28)]:
    dist=(V(a)-V(b)).length
    for j in range(int(dist/6)+1):
        q=V(a).lerp(V(b),j/max(1,int(dist/6)))
        v=sample(q.x,q.y)
        if v<1 or v>44:continue
        rock('mountainside',(q.x,q.y,min(v-9,q.z-3)),yaw+rngf(-.168,.168),1.773,2.003,1.669,.071,G)
# Root vegetation with rays on exposed bed surfaces, accounting for their transformed normals.
deps=bpy.context.evaluated_depsgraph_get();trees={}
for o in patches:
    if o.data.name not in trees:trees[o.data.name]=BVHTree.FromObject(o,deps)
    m=o.matrix_world;inv=m.inverted()
    for _ in range(13):
        x,y=o.location.x+rngf(-7,7),o.location.y+rngf(-5,5)
        hit,n0,*_=trees[o.data.name].ray_cast(inv@V((x,y,100)),inv.to_3x3()@V((0,0,-1)))
        if hit is None or (inv.to_3x3().transposed()@n0).normalized().z<.62:continue
        z=(m@hit).z
        if z<1 or z>45.2 or sample(x,y)>z:continue
        plant('Ling heather' if x%3<.65 else 'Moor grass',x,y,z,.31 if x%3<.65 else 1.45)
del deps,land,path,stair,trees
camera('NorthSea',(279,289,113),(29,100,61),37)
camera('Highlands',(-232,-194,147),(1,41,48),33)
camera('Spurs',(-53,-243,38),(-56,-34,45),47)

