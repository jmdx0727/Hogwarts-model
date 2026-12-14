"""Supplement to R16, preserving all plan control points and field units."""
path=[(1135,965,49.9),(1096,1017,44.4),(1112,1047,41.1),(1194,1038,34.2),(1204,1016,32.1),(1177,947,25.3),(1204,921,22),(1236,933,19),(1235,968,16),(1274,1026,10),(1290,1006,8.2),(1305,964,5),(1345,978,3.8),(1378,1013,2.04)]
for o in list(S.objects):
    if o.name=='Boathouse.Descent' or o.name.startswith('Descent | graded'):mute(o)
pts=[P(*u) for u in path]
side=[V((a.y-b.y,b.x-a.x,0)).normalized() for a,b in zip(pts,pts[1:])]
mit=[side[0]]+[(a+b)/(1+a.dot(b)) for a,b in zip(side,side[1:])]+[side[-1]]
def point_at(i,t,w,h):
    u=(pts[i]+mit[i]*w).lerp(pts[i+1]+mit[i+1]*w,t)
    u.z=h
    return tuple(u)
def strip(p,a,b,w,v,z1,z2,h1,h2,mat):
    p.stack([[point_at(i,a,w,z1),point_at(i,b,w,z2),point_at(i,b,v,z2),point_at(i,a,v,z1)],
             [point_at(i,a,w,h1),point_at(i,b,w,h2),point_at(i,b,v,h2),point_at(i,a,v,h1)]],mat)
p=Part()
for i,(a,b) in enumerate(zip(pts,pts[1:])):
    total=(a-b).xy.length;n=math.ceil((a.z-b.z)/.166)
    strip(p,0.,1.,-1.848,1.848,-2,-2,a.z-.236,b.z-.236,ash)
    for j in range(n):
        z=a.z+(b.z-a.z)*j/n
        strip(p,j/n,(j+1)/n,-1.609,1.609,z-.616,z-.616,z,z,dress)
        strip(p,(j+.85)/n,(j+1)/n,-1.582,1.582,z-.069,z-.069,z+.006,z+.006,ash)
    for sgn in [-1,1]:
        inner,outer=sorted([sgn*1.57,sgn*2.036])
        strip(p,0.,1.,inner,outer,a.z-.45,b.z-.45,a.z+1.151,b.z+1.151,ash)
        for z in [.815,1.12]:
            strip(p,0.,1.,inner-.038,outer+.038,a.z+z,b.z+z,a.z+z+.09,b.z+z+.09,dress)
        m=max(3,round(total/.835))
        for j in range(m):
            u=(j+.009)/m;t=(j+.991)/m
            z=a.z+(b.z-a.z)*u;h=a.z+(b.z-a.z)*t
            strip(p,u,t,inner-.095,outer+.095,z+1.196,h+1.196,z+1.441,h+1.441,dress)
        for j in range(1+int(total/5.84)):
            t=j/(1+int(total/5.84))
            x,y,z=point_at(i,t,sgn*1.813,a.z+(b.z-a.z)*t)
            p.lathe(x,y,[(z-.298,.422),(z+.121,.416),(z+.208,.352),(z+1.341,.343),(z+1.463,.442),(z+1.558,.396),(z+1.762,.175)],dress,8)
            if j==0:bud(p,x,y,z+1.7,.104,metal)
new=finish(p,'Landing | continuous mitred stair',tr(),'Boathouse.Descent',.015)
# Survey the centre and both shoulders for intruding rock. Only edit a local copy inside the walking corridor.
samples=[]
for i,(a,b) in enumerate(zip(pts,pts[1:])):
    for t in np.linspace(.025,.975,24):
        for w0 in (-1.16,0.,1.16):samples.append(V(point_at(i,float(t),w0,a.z+(b.z-a.z)*t)))
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def test(tests):
    bad={};trees={}
    for ob in tests:
        m=ob.matrix_world;inv=m.inverted();ext=[m@V(v) for v in ob.bound_box]
        lo=[min(v[i] for v in ext) for i in range(3)];hi=[max(v[i] for v in ext) for i in range(3)]
        if hi[0]<54 or lo[0]>143 or hi[1]<-91 or lo[1]>-47:continue
        if ob.data.name not in trees:trees[ob.data.name]=BVHTree.FromObject(ob,deps)
        ray=inv.to_3x3()@V((0,0,-1))
        for q in samples:
            if not lo[0]<=q.x<=hi[0] or not lo[1]<=q.y<=hi[1] or q.z+.22>hi[2]:continue
            pos,n0,_,_=trees[ob.data.name].ray_cast(inv@(q+V((0,0,65))),ray)
            if pos and (m@pos).z>q.z+.22:bad[ob.name]=bad.get(ob.name,0)+1
    return bad
obs=[o for o in S.objects if o.type=='MESH' and not o.hide_render and (o.name in ['Shore.Bedrock','Headland'] or o.data.get('Source'))]
before=test(obs);print('CLEARANCE',before,flush=True)
for k in before:
    ob=O[k]
    if ob.data.users>1:ob.data=ob.data.copy()
    m=np.array(ob.matrix_world,dtype='f')
    vv=np.empty((len(ob.data.vertices),3),'f');ob.data.vertices.foreach_get('co',vv.ravel())
    xyz=vv@m[:3,:3].T+m[:3,3];xy=xyz[:,:2];zz=xyz[:,2]
    for a,b in zip(pts,pts[1:]):
        d=np.array((b-a).xy)
        u=np.clip((xy-np.array(a.xy))@d/(d@d),0.,1.)
        dist=np.linalg.norm(xy-np.array(a.xy)-u[:,None]*d,axis=1)
        mask=np.clip((4.26-dist)/1.85,0,1)
        zz-=np.maximum(0,zz-(a.z+(b.z-a.z)*u-1.27))*mask**2*(3-2*mask)
    ob.data.vertices.foreach_set('co',((xyz-m[:3,3])@np.linalg.inv(m[:3,:3]).T).astype('f').ravel());ob.data.update()
bpy.context.view_layer.update()
after=test(obs)
(base/'logs/clearance.json').write_text(json.dumps({'before':before,'after':after,'points':len(samples)},indent=1),encoding='utf8')
print('AFTER',after,flush=True)
camera('StairPlan',(106,-68,65),(99,-65,18),31)
camera('StairTurn',(123,-75,25),(109,-80,11),38)
S['Note']='R16 supplement | continuous landing and additional metric layer'

