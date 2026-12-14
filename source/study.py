"""Edition 4. Build only in a disposable in-memory copy of the HBP master."""
import bpy,bmesh,sys,math,random,os,json
from math import sin,cos,pi,tau,sqrt,hypot,atan2,asin,radians,ceil,floor
from mathutils import Vector as V, Matrix as M
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'source'));import shoot
S=bpy.context.scene;D=bpy.data;O=D.objects
bpy.context.preferences.filepaths.save_version=0
S.frame_set(180)
hall=O['GreatHall.Nave'].matrix_world.copy()
tower=O['MarbleStaircase'].matrix_world.copy()
B=(R.parent/'Hogwarts3D'/'assets')
rng=random.Random(610)
def rot(a):return M.Rotation(a,4,'Z')
def tr(x=0,y=0,z=0):return M.Translation((x,y,z))
def collection(n):
    c=D.collections.new('Study | '+n);S.collection.children.link(c);return c
# Quarantine the exact originals, including every heritage dressing sharing their matrices.
original=collection('00 original subjects [muted]')
original.hide_render=True;original.hide_viewport=True
old=[o for o in S.objects if o.name.startswith(('GreatHall.Nave','MarbleStaircase','Conservation.Gutters','Conservation.Drum'))]
def mkey(o):return tuple(round(x,4) for row in o.matrix_world for x in row)
keys={mkey(o) for o in old}
old+=[o for o in S.objects if o.name.startswith('Conservation.') and mkey(o) in keys and o not in old]
for o in old:
    for c in list(o.users_collection):c.objects.unlink(o)
    original.objects.link(o)
print('Replaced subjects',len(old),flush=True)
def paint(name,col,rough=.58,metal=0):
    m=D.materials.new('Plate • '+name);m.use_nodes=True;m.diffuse_color=(*col,1)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    return m
def node(m,kind,x,y,**props):
    a=m.node_tree.nodes.new('ShaderNode'+kind);a.location=(x,y)
    for k,v in props.items():setattr(a,k,v)
    return a
def link(m,n,i,v):
    if hasattr(v,'is_output'):m.node_tree.links.new(v,n.inputs[i])
    else:n.inputs[i].default_value=v
def brick(name,scan,scale,tint,strength,wear):
    m=paint(name,tint)
    b=m.node_tree.nodes.get('Principled BSDF');b.location=(850,200)
    m.node_tree.nodes.get('Material Output').location=(1220,200)
    def act(kind,x,y,params={},**kwargs):
        t=node(m,kind,x,y,**kwargs)
        for i,v in params.items():link(m,t,i,v)
        return t
    g=act('NewGeometry',-1810,620).outputs['Position']
    uv=act('TexCoord',-1810,-130).outputs['UV']
    uv=act('VectorMath',-1580,-130,{0:uv,3:1/scale},operation='SCALE').outputs[0]
    def image(ch,y):
        fn=scan+'-'+ch+'.jpg'
        im=next((im for im in D.images if Path(im.filepath).name==fn),None)
        if scan=='rock_face_03' and ch=='Diffuse':
            im=D.images.load(str(R/'assets/rock_face_03_diff_4k.jpg'),check_existing=True)
        if not im:im=D.images.load(str(B/'phase2/pbr'/fn))
        if ch!='Diffuse':im.colorspace_settings.name='Non-Color'
        return act('TexImage',-1330,y,{0:uv},image=im,label=ch+' | '+scan).outputs[0]
    base=image('Diffuse',250);arm=image('arm',-80);normal=image('nor_gl',-430);height=image('Displacement',-780)
    parts=act('SeparateColor',-850,-100,{0:arm})
    def mult(a,b,x,y,f=1):return act('MixRGB',x,y,{0:f,1:a,2:b},blend_type='MULTIPLY').outputs[0]
    base=mult(base,(*tint,1),-920,310)
    base=mult(base,parts.outputs[0],-680,285,.58)
    base=mult(base,act('ObjectInfo',-770,680).outputs['Color'],-390,260)
    p=act('VectorMath',-1550,730,{0:g,1:(1.3,1.3,.22)},operation='MULTIPLY').outputs[0]
    r=act('TexNoise',-1280,790,{0:p,'Scale':1.28,'Detail':6.,'Roughness':.68},label='Rain paths').outputs[0]
    v=act('TexNoise',-1020,1180,{0:g,'Scale':.34,'Detail':5.},label='Exposure').outputs[0]
    weather=act('Math',-700,990,{0:r,1:v},operation='MULTIPLY').outputs[0]
    ramp=act('ValToRGB',-385,880,{0:weather},label='Damp masonry and lichen')
    e=ramp.color_ramp.elements;e[0].position=.135;e[0].color=(1,.98,.96,1);e[1].position=.415;e[1].color=(.22,.285,.175,1)
    e.new(.293).color=(.65,.59,.515,1)
    base=mult(base,ramp.outputs[0],-45,310,wear)
    if name=='Bedded sandstone':
        # Modulate the 3.22 m repeat with a larger, independently mapped stone scan.
        q=act('VectorMath',-1530,1620,{0:g,3:.097},operation='SCALE').outputs[0]
        stain=act('TexImage',-1190,1610,{0:q},image=next(i for i in D.images if Path(i.filepath).name=='rock_face_03-Diffuse.jpg'),projection='BOX',projection_blend=.42)
        patina=act('ValToRGB',-701,1630,{0:stain.outputs[0]})
        patina.color_ramp.elements[0].position=.058;patina.color_ramp.elements[0].color=(.221,.24,.235,1)
        patina.color_ramp.elements[1].position=.28;patina.color_ramp.elements[1].color=(1,.988,.923,1)
        base=mult(base,patina.outputs[0],291,504,.58)
    link(m,b,'Base Color',base)
    link(m,b,'Roughness',act('MapRange',-270,-95,{0:parts.outputs[1],'To Min':.24,'To Max':.93}).outputs[0])
    nm=act('NormalMap',-820,-470,{'Color':normal,'Strength':strength})
    bump=act('Bump',-452,-580,{'Height':height,'Normal':nm.outputs[0],'Strength':.53,'Distance':.027*strength},label='Surveyed relief')
    pore=act('TexNoise',-200,-790,{0:g,'Scale':113.,'Detail':3.})
    fine=act('Bump',275,-343,{'Height':pore.outputs[0],'Normal':bump.outputs[0],'Strength':.27,'Distance':.0019})
    link(m,b,'Normal',fine.outputs[0]);return m
ash=brick('Bedded sandstone','old_stone_wall_02',3.22,(1.05,1.10,1.16),.83,.93)
dress=brick('Chiselled dressings','rock_face_03',1.934,(1.24,1.70,2.11),.462,.66)
slate=brick('Welsh slate','roof_slates_02',5.48,(.119,.184,.246),.614,.67)
metal=paint('Patinated lead',(.095,.112,.114),.43,.7)
lead=paint('Solder',(.086,.083,.077),.385,.74)
brass=paint('Gilt copper',(.45,.26,.087),.41,.83)
oak=paint('Roof oak',(.065,.032,.017))
deep=paint('Recess',(.022,.019,.015))
mortar=brick('Lime bedding','rock_face_03',.71,(.79,1.04,1.36),.36,.31)
# Leadwork oxides, grain and drip tracks in metres; retain PBR for both roof and wood.
def weathered(m,colors,sc,rough=.51,met=.58):
    b=m.node_tree.nodes.get('Principled BSDF')
    geo=node(m,'NewGeometry',-1090,380)
    tc=node(m,'VectorMath',-870,380,operation='MULTIPLY')
    link(m,tc,0,geo.outputs['Position']);link(m,tc,1,sc)
    o=node(m,'TexNoise',-664,380,label='Wet streaks')
    link(m,o,0,tc.outputs[0]);link(m,o,'Scale',3.1);link(m,o,'Detail',7.2);link(m,o,'Roughness',.72)
    pat=node(m,'ValToRGB',-430,385);link(m,pat,0,o.outputs[0])
    elems=pat.color_ramp.elements;elems[0].position=.26;elems[0].color=(*colors[0],1)
    elems[1].position=.731;elems[1].color=(*colors[2],1);elems.new(.529).color=(*colors[1],1)
    link(m,b,'Base Color',pat.outputs[0]);link(m,b,'Metallic',met)
    mul=node(m,'Math',-426,90,operation='MULTIPLY_ADD');link(m,mul,0,o.outputs[0]);link(m,mul,1,.56);link(m,mul,2,rough-.28)
    link(m,b,'Roughness',mul.outputs[0])
    matt=node(m,'Bump',-420,-156);link(m,matt,'Height',o.outputs[0]);link(m,matt,'Strength',.49);link(m,matt,'Distance',.009);link(m,b,'Normal',matt.outputs[0])
weathered(metal,[(.035,.041,.045),(.094,.124,.136),(.246,.255,.213)],(1.7,1.7,.53),.555)
weathered(brass,[(.048,.092,.082),(.22,.145,.056),(.392,.298,.122)],(4.9,4.9,2.8),.47,.737)
weathered(oak,[(.018,.008,.005),(.076,.04,.019),(.153,.093,.047)],(9,9,.48),.68,0)
def glass(col,k):
    m=paint('Hand cast '+str(k),col,.116)
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['IOR'].default_value=1.535;b.inputs['Transmission Weight'].default_value=.855
    geo=node(m,'NewGeometry',-1070,-125)
    waves=node(m,'TexNoise',-790,-130);link(m,waves,0,geo.outputs['Position']);link(m,waves,'Scale',5.67);link(m,waves,'Detail',2.1)
    bump=node(m,'Bump',-490,-174);link(m,bump,'Height',waves.outputs[0]);link(m,bump,'Distance',.012);link(m,bump,'Strength',.45);link(m,b,'Normal',bump.outputs[0])
    return m
pane=[glass(c,k) for k,c in enumerate([(.69,.81,.75),(.82,.8,.61),(.60,.72,.74),(.50,.67,.73),(.82,.49,.15),(.39,.055,.026),(.058,.18,.39)])]
class Part:
    def __init__(s):s.v=[];s.f=[];s.m=[];s.mat=[];s.x=M.Identity(4);s.uv={}
    def stack(s,rings,m,cap=True,closed=False):
        if m not in s.mat:s.mat.append(m)
        i=s.mat.index(m);start=len(s.v);k=len(rings[0])
        for r in rings:
            s.v.extend([tuple(s.x@V(p)) for p in r])
        if cap:
            s.f.extend([tuple(reversed(range(start,start+k))),tuple(range(len(s.v)-k,len(s.v)))]);s.m.extend([i]*2)
        for j in range(len(rings)-1+int(closed)):
            a=start+j*k;b=start+((j+1)%len(rings))*k
            for h in range(k):
                l=(h+1)%k;s.f.append((a+h,a+l,b+l,b+h));s.m.append(i)
    def rect(s,x,y,z,w,d):return [(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    def box(s,x,y,z,w,d,h,m=dress,ratio=1):
        s.stack([s.rect(x,y,z,w,d),s.rect(x,y,z+h,w*ratio,d*ratio)],m)
    def prism(s,path,y,d,m=dress):
        s.stack([[(x,j,z) for x,z in path] for j in [y-d/2,y+d/2]],m)
    def lathe(s,x,y,zr,m=dress,n=16,offset=0):
        s.stack([[(x+r*cos(i*tau/n+offset),y+r*sin(i*tau/n+offset),z) for i in range(n)] for z,r in zr],m)
    def bar(s,a,b,r,m=metal,n=8,r2=None):
        p,q=V(a),V(b);d=(q-p).normalized();u=d.orthogonal().normalized();v=d.cross(u)
        s.stack([[c+t*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)] for c,t in [(p,r),(q,r if r2 is None else r2)]],m)
    def hoop(s,x,y,z,r,t,m=dress,n=48,k=10):
        s.stack([[(x+(r+t*cos(a*tau/k))*cos(j*tau/n),y+t*sin(a*tau/k),z+(r+t*cos(a*tau/k))*sin(j*tau/n)) for a in range(k)] for j in range(n)],m,False,True)
    def finish(s,key,bevel=.01,cyl=False,slope=False):
        me=D.meshes.new(key);me.from_pydata(s.v,[],s.f);me.update()
        for mat in s.mat:me.materials.append(mat)
        me.polygons.foreach_set('material_index',s.m)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update();bm.verts.index_update()
        uv=bm.loops.layers.uv.new('Metric')
        for f in bm.faces:
            ax=max([0,1,2],key=lambda k:abs(f.normal[k]))
            if cyl:
                p=f.verts[0].co;u=atan2(p.y,p.x)
            for loop in f.loops:
                x,y,z=loop.vert.co
                if cyl and ax!=2:coord=( (u+((atan2(y,x)-u+pi)%tau-pi))*14.96,z)
                elif slope:coord=(x,z*1.217)
                else:coord=(y,z) if ax==0 else (x,z) if ax==1 else (x,y)
                loop[uv].uv=s.uv.get(loop.vert.index,coord)
        bm.to_mesh(me);bm.free();me.update()
        me['bevel']=bevel
        return me
# One master modifier stack per module. Every occurrence follows live edits.
masters={}
def place(me,transform,col,tone=True):
    if me['bevel'] and me.name.startswith(('Quay','Dormer','Aisle','Flying','Stair | recessed','Stair | gallery','Tourelle','Great west')):
        if me in masters:
            src,base=masters[me]
            ob=O.new('Repeat | '+me.name,None)
            col.objects.link(ob);ob.instance_type='COLLECTION';ob.instance_collection=src
            ob.empty_display_size=.15;ob.matrix_world=transform@base.inverted()
            return ob
        src=D.collections.new('Carving | '+me.name);col.children.link(src)
        masters[me]=(src,transform.copy());col=src
    o=O.new(me.name,me);col.objects.link(o);o.matrix_world=transform
    if tone:
        f=rng.uniform(.85,1.0);o.color=(f,f*rng.uniform(.97,1.02),f*rng.uniform(.94,1.03),1)
    if me['bevel']:
        b=o.modifiers.new('Weathered arris','BEVEL');b.width=me['bevel'];b.segments=2;b.limit_method='ANGLE';b.angle_limit=.42;b.harden_normals=True
        b.use_clamp_overlap=True
    return o


fabric=collection('01 coursed ashlar and carved buttresses')
glazing=collection('02 tracery and quarried glass')
roofs=collection('03 overlapping slates and metalwork')
lanterns=collection('04 fleche and dormers')
drum=collection('05 staircase and machicolations')
inside=collection('06 interior bounce shell')
L=hypot(132,91)*.2926;bay=L/8
# Two-centred lancets. Normal-offset sections on each arris meet exactly at the apex.
def point(x,z,r,s,t,d=0):
    a=math.acos(r/(2*r+d))*t
    return (x+s*((2*r+d)*cos(a)-r),z+(2*r+d)*sin(a))
def arch(p,x,z,r,y,d,w,m=dress,base=None,n=16,sep=0):
    for sign in [-1,1]:
        if base is not None:
            p.box(x+sign*(r+w/2),y,base,w,d,z-base,m)
        for i in range(n):
            a=(i+sep)/n;b=(i+1-sep)/n
            p.prism([point(x,z,r,sign,t,h) for t,h in ((a,0),(b,0),(b,w),(a,w))],y,d,m)
def bead(p,x,z,r,y,w,m=dress,base=None):
    for s in (-1,1):
        if base!=None:p.bar((x+s*r,y,base),(x+s*r,y,z),w,m,12)
        def sample(i):
            u,v=point(x,z,r,s,i/24);return V((u,y,v))
        for j in range(24):
            a,b=sample(j),sample(j+1);q=(b-a).normalized()*.004
            p.bar(a-q,b+q,w,m,10)
def shaft(p,x,y,a,b,r):
    p.lathe(x,y,[(a,1.52*r),(a+.12,1.52*r),(a+.18,1.68*r),(a+.26,r),(a+.36,1.25*r),(a+.42,r),(b-.39,r),(b-.33,1.18*r),(b-.28,r),(b-.11,1.65*r),(b-.065,1.53*r),(b,1.76*r)],n=16)
def rosette(p,x,y,z,r,petals=6):
    for f,t,dy in [(1,.103,0),(.873,.044,-.056),(1.09,.05,-.036)]:p.hoop(x,y+dy,z,r*f,r*t,dress,64,12)
    for i in range(petals):
        a=i*tau/petals;v=x+r*.56*cos(a);w=z+r*.56*sin(a)
        p.hoop(v,y+.024,w,r*.279,r*.056,dress,24,8)
        p.bar((x+.19*r*cos(a),y,z+.19*r*sin(a)),(x+.29*r*cos(a),y,z+.29*r*sin(a)),r*.047,dress)
        p.bar((v,y+.127,w),(v,y+.141,w),r*.246,pane[[6,4,5][i%3]],24)
    for j in range(petals):
        a=j*tau/petals;u=x+r*.56*cos(a);v=z+r*.56*sin(a)
        p.hoop(u,y-.036,v,r*.212,r*.016,lead,32,6)
        for k in range(4):
            b=a+k*pi/2
            p.bar((u,y-.04,v),(u+r*.236*cos(b),y-.04,v+r*.236*sin(b)),.0068,lead,6)
        p.bar((u,y-.054,v),(u,y-.04,v),r*.056,brass,12)
    p.hoop(x,y,z,.22*r,.061*r,dress,32)
    p.bar((x,y+.132,z),(x,y+.146,z),.183*r,pane[4],24)
def trefoil(p,x,y,z,r):
    for i in range(3):
        a=pi/2+tau*i/3
        p.hoop(x+.46*r*cos(a),y,z+.46*r*sin(a),r*.402,r*.077,dress,32,10)
        p.bar((x+.46*r*cos(a),y+.042,z+.46*r*sin(a)),(x+.46*r*cos(a),y+.063,z+.46*r*sin(a)),r*.343,pane[4 if i==0 else 6],22)
        p.bar((x+.87*r*cos(a),y,z+.87*r*sin(a)),(x+1.015*r*cos(a),y,z+1.015*r*sin(a)),r*.085,dress)
    p.hoop(x,y,z,1.004*r,.082*r,dress,48,10)
    if z<64:
        for s in [-1,1]:p.bar((x+s*.23,y+.012,z+.095),(x+s*.431,y+.028,z-.076),.046,dress,10)
def lancet_glass(p,x,y,b,z,r):
    p.prism([(x-r,b),(x+r,b)]+[point(x,z,r,1,i/20) for i in range(21)]+[point(x,z,r,-1,i/20) for i in reversed(range(20))],y,.019,pane[2])
    # Clipped diamond lattice. Physical H-lead seams sit proud of the outer light.
    step=.227
    for s in [-1,1]:
        for j in range(-10,ceil((z-b+1.732*r)/step)+10):
            mid=b+j*step
            a=max(-r,(b-mid)/1.47);c=min(r,(z+1.733*r-mid)/1.47)
            if c<=a:continue
            def in_range(t):return mid+1.47*t<z+sqrt(max(0,4*r*r-(r+abs(t))**2))
            if not in_range(a):
                # Near the crown an oblique came can enter and leave along the curved head.
                inside=next((a+(c-a)*t/32 for t in range(1,33) if in_range(a+(c-a)*t/32)),None)
                if inside is None:continue
                lo,hi=a,inside
                for _ in range(12):
                    m=(lo+hi)*.5
                    if in_range(m):hi=m
                    else:lo=m
                a=hi
            if not in_range(c):
                low=a;high=c
                for _ in range(12):
                    m=(low+high)*.5
                    if in_range(m):low=m
                    else:high=m
                c=low
            if c-a>.004:p.bar((x+s*a,y-.014,mid+1.47*a),(x+s*c,y-.014,mid+1.47*c),.0095,lead,5)
    for i in range(1,19):
        h=b+i*.662
        if h<z:p.bar((x-r,y-.031,h),(x+r,y-.031,h),.0185,metal,8)
def buildbay():
    p=Part();r=1.71;z=63.79;bottom=52.12
    p.box(0,.49,48.2,bay,.98,bottom-48.2,ash)
    for s in (-1,1):
        p.box(s*(bay/2+r)*.5,.49,bottom,bay/2-r,.98,69-bottom,ash)
        path=[point(0,z,r,s,j/32) for j in range(33)]
        p.prism(path+[(0,69),(s*r,69)],.49,.98,ash)
    # Stone voussoirs, alternately recessed rolls and fillets
    for i,(rr,y,d,w) in enumerate([(1.63,.28,.5,.145),(1.695,.012,.34,.174),(1.85,-.086,.25,.24),(2.095,-.19,.295,.092)]):
        arch(p,0,z,rr,y,d,w,base=None,n=17,sep=.014)
        for s in (-1,1):
            for j in range(27):
                h=(z-bottom)/27
                p.box(s*(rr+w/2),y+rng.uniform(-.008,.008),bottom+j*h,w,d,h-.006)
    for rr,y,w in [(1.60,.076,.068),(1.79,-.175,.084),(2.09,-.258,.055),(2.196,-.333,.042)]:
        bead(p,0,z,rr,y,w,base=bottom)
    for s in (-1,1):
        shaft(p,s*1.955,-.223,bottom,z,.112)
        p.lathe(s*2.18,-.27,[(z-.38,.06),(z-.2,.157),(z-.09,.199),(z,.198)],n=8)
    for i in range(3):
        x=(i-1)*1.066;h=63.02+(.38 if i==1 else 0)
        arch(p,x,h,.466,.235,.353,.097,base=bottom,n=14)
        bead(p,x,h,.493,.037,.048,base=bottom)
        trefoil(p,x,.15,h+.284,.32)
    for s in (-1,1):
        shaft(p,s*.533,.024,bottom,63.05,.091)
        rosette(p,s*.972,.095,64.42,.386,4)
        bead(p,s*.789,64.695,.361,.12,.036)
    rosette(p,0,.063,65.078,.748,6)
    # Central ties & cusps connect the three lights to the carved head.
    for side in [-1,1]:
        p.bar((side*.55,.095,64.549),(side*.775,.095,64.736),.063,dress,12)
        p.bar((side*.232,.133,66.198),(side*.567,.133,66.236),.053,dress,12)
        p.bar((side*.266,.146,63.476),(side*.519,.146,63.384),.061,dress,12)
    p.bar((0,.121,65.815),(0,.121,65.918),.076,dress,12)
    trefoil(p,0,.084,66.15,.29)
    for a,w,d,h in [(51.71,4.76,.86,.16),(51.86,4.51,.64,.14),(52,4.29,.83,.121)]:
        p.box(0,-.061,a,w,d,h)
    for k in [55.97,60.12]:
        p.box(0,.216,k,3.37,.36,.095);p.box(0,.056,k-.046,3.37,.139,.114)
    p.box(0,-.1,68.26,bay,.42,.22);p.box(0,-.18,68.5,bay,.54,.28)
    shell=p.finish('Aisle | splayed stone reveals',.009)
    q=Part();lancet_glass(q,0,.432,bottom,z,r)
    return shell,q.finish('Light | lead and rolled glass',0)
def finial(p,x,y,z,h,r,m=dress):
    p.lathe(x,y,[(z+h*i,r*w) for i,w in [(0,.85),(.095,1),(.115,.95),(.18,.72),(.73,.178),(.754,.25),(.803,.154),(.94,.062),(1,.018)]],m,8,pi/8)
    for i in range(1,7):
        t=i*.082+.145
        for j in range(4):
            a=tau*j/4+pi/4;d=r*(.94-t*1.07);size=r*(.211-.144*t)
            p.bar((x+cos(a)*d*.81,y+sin(a)*d*.81,z+h*t),(x+cos(a)*d*1.34,y+sin(a)*d*1.34,z+h*t+h*.036),size,m,8,size*.6)
    p.bar((x-r*.34,y,z+h*.88),(x+r*.34,y,z+h*.88),r*.069,m)
def pier():
    p=Part()
    p.box(0,-.56,49.18,1.046,1.20,19.045,ash)
    p.box(0,-1.87,49,1.018,1.138,18.8,mortar)
    for j in range(48):
        z=49.12+j*.395
        w=1.416 if j<13 else 1.196 if j<34 else 1.084
        d=1.65 if j<13 else 1.444 if j<34 else 1.316
        d+=rng.uniform(-.012,.016)
        ww=w*.5+rng.uniform(-.008,.009);front=-1.873-d*.5
        # Individually bedded courses, rebated lime joints and surveying chips
        p.box(0,-1.873,z-.010,w-.029,d-.020,.021,mortar)
        a=rng.uniform(.008,.025);edge=rng.uniform(.006,.015)
        pts=[(-ww,-1.873+d/2),(-ww,front+a),(-ww+a,front)]
        for i in range(1,29):
            t=i/29
            pts.append(((2*t-1)*ww,front+rng.uniform(-.002,.002)))
        pts+=[(ww-a,front),(ww,front+a),(ww,-1.873+d/2)]
        rr=[]
        for k,(h,inset) in enumerate([(0,.006),(.012,0),(.375,0),(.388,.007)]):
            ring=[]
            for i,(u,v) in enumerate(pts):
                chip=(rng.random()**4)*.014 if k in [0,3] else 0
                ring.append((u*(1-inset),v+inset+chip,z+h+rng.uniform(-.003,.003)+chip*(1 if not k else -1)))
            rr.append(ring)
        start=len(p.v);p.stack(rr,dress)
        offu,offv=rng.uniform(0,2.02),rng.uniform(0,2.02)
        for k in range(start,len(p.v)):
            x1,y1,z1=p.v[k]
            p.uv[k]=(offu+x1+(1 if x1>0 else -1)*(y1-front),offv+z1)
    for z,w in [(49.74,1.85),(54.16,1.645),(58.38,1.552),(62.58,1.529),(65.44,1.533),(67.27,1.57)]:
        for j,(a,h,d,f) in enumerate([(-.14,.128,.87,1.13),(0,.093,1,1),(.094,.083,.944,1),(.18,.19,1,.73)]):
            p.box(0,-1.86,z+a,w*d,(w+.277)*d,h,dress,f)
    p.box(0,-1.88,67.6,.985,1.108,2.33)
    for s in [-1,1]:
        shaft(p,s*.489,-2.405,67.69,69.88,.096)
        shaft(p,s*.485,-1.381,67.69,69.88,.096)
        for k in range(4):
            z=50.14+4.205*k
            shaft(p,s*.55,-2.51,z,z+3.977,.096)
    for a in range(4):
        p.x=tr(0,-1.88,0)@rot(a*pi/2)
        p.box(0,-.572,67.8,.59,.07,1.404,deep)
        arch(p,0,69.17,.278,-.637,.133,.089,base=67.79,n=9)
        trefoil(p,0,-.635,69.282,.232)
        p.bar((0,-.628,67.82),(0,-.628,69.15),.038,dress)
    p.x=M.Identity(4)
    p.box(0,-1.88,69.886,1.3,1.4,.226,dress,.86)
    finial(p,0,-1.88,70.064,4.51,.714)
    # Real open spandrels beneath the swept struts
    for z in [53,57.15,61.44,65.4]:
        path=[(-1.29,z)]+[(-1.29+1.48*i/16,z+1.46*sqrt(1-(1-i/16)**2)) for i in range(1,17)]+[(.19,z+2.418),(-1.29,z+.813)]
        p.x=rot(pi/2);p.prism(path,0,.759)
        for side in [-.37,.37]:
            for a,b in zip(path[:16],path[1:17]):p.bar((a[0],side,a[1]),(b[0],side,b[1]),.071,dress)
        p.x=M.Identity(4)
    return p.finish('Flying pier | 48 lifts and crocketed niche',.012)
baymesh,quarries=buildbay();support=pier()
for sign in [0,pi]:
    side=hall@rot(sign)@tr(0,-9.45)
    for j in range(8):
        m=side@tr((j-3.5)*bay)
        place(baymesh,m,fabric);place(quarries,m,glazing)
    for j in range(9):place(support,side@tr((j-4)*bay),fabric)
# Gable lights and rose above the high table
p=Part();r=4.39;z=66.17
p.box(0,.493,48.5,18.9,.986,6.51,ash)
for s in (-1,1):
    p.box(s*(9.45+r)/2,.493,55,9.45-r,.986,14,ash)
    path=[point(0,z,r,s,i/30) for i in range(31)]
    p.prism(path+[(0,82.91),(s*r,76.5)],.493,.986,ash)
    p.prism([(s*r,68.96),(s*9.45,68.96),(s*r,76.5)],.493,.986,ash)
    p.bar((0,-.148,83.14),(s*9.89,-.148,68.75),.233,dress,10)
    p.box(s*6.21,-.11,49.78,1.41,1.37,23)
    finial(p,s*6.21,-.11,72.74,4.61,.876)
for rr in [4.22,4.4,4.61]:
    arch(p,0,z,rr,.11-(rr-4.22),.505,.18,base=55,n=24,sep=.01)
    bead(p,0,z,rr,.11-(rr-4.22)-.247,.096,base=55)
for j in range(7):
    x=(j-3)*1.19;h=67.86-abs(j-3)*.598
    arch(p,x,h,.49,.142,.393,.112,base=55)
    bead(p,x,h,.54,-.059,.07,base=55)
rosette(p,0,.026,70.11,1.44,8)
for s in (-1,1):rosette(p,s*2.155,.041,68.733,.672)
rosette(p,0,-.222,77.04,1.66,8)
for h in [55,59.81,64.004]:p.box(0,.026,h,8.64,.71,.256)
gable=p.finish('Great west window | seven lancets',.014)
p=Part();lancet_glass(p,0,.47,55,z,r)
gw=p.finish('Great west window | cames',0)
for a in [-pi/2,pi/2]:
    m=hall@rot(a)@tr(0,-L/2)
    place(gable,m,fabric);place(gw,m,glazing)
print('Stonework assembled',flush=True)


# Slate courses. Each module repeats after two bays. Head lap and independent tail chips.
p=Part();pitch=atan2(13.95,9.68);length=hypot(13.95,9.68)
p.x=M.Rotation(pitch,4,'X')
p.box(0,length*.5,-.156,L+.52,length,.153,deep)
deck=p.finish('Sarking',.008)
def tileField():
    p=Part()
    nr=71;nc=44;d=length/nr;w=2*bay/nc
    for i in range(nr):
        for j in range(nc):
            x=(j-(nc-1)*.5+.5*(i%2))*w;y=i*d+rng.uniform(-.007,.007)
            # slight lateral relief, irregular outer corners
            a=w*.494;chip=rng.uniform(.005,.029)
            pts=[(-a,chip),(-a+chip,0),(a*.32,rng.uniform(-.01,.006)),(a-chip*.65,0),(a,chip),(a,d*1.53),(-a,d*1.53)]
            z=rng.uniform(.028,.033)
            # Single-slate samples from the 4096 px diffuse, normal, relief and ARM sheets.
            u0,v0,u1,v1=rng.choice([(118,46,183,175),(215,36,253,180),(295,32,353,171),(378,39,407,177),(476,47,502,169),(275,235,363,315),(421,228,512,310),(53,371,129,476),(272,385,329,481),(275,379,321,463)])
            if rng.random()<.5:u0,u1=u1,u0
            idx=len(p.v)
            for n,(u,v) in enumerate(pts):
                uv=((u0+(u+a)/(2*a)*(u1-u0))*5.48/4096,(1-(v1-v/(d*1.53)*(v1-v0))/4096)*5.48)
                p.uv[idx+n]=uv;p.uv[idx+len(pts)+n]=uv
            p.stack([[(x+u,y+v,z-v*.104+h) for u,v in pts] for h in [-.018,0]],slate)
    return p.finish('Blue slate | dressed and double lapped',0)
field=tileField()
# Tile faces use one area of a real scan per shingle rather than repeat several seams per face.
p=Part()
for x in range(-23,24):
    p.bar((x-.485,0,82.91),(x+.492,0,82.91),.189,metal,16)
    p.bar((x+.489,0,82.91),(x+.557,0,82.91),.206,metal,16)
place(p.finish('Roll top ridge',.004),hall,roofs)
def dormer():
    p=Part();p.box(0,.83,0,1.29,1.66,1.641,oak)
    p.prism([(-.762,1.58),(.762,1.58),(0,2.823)],.895,1.819,oak)
    p.prism([(-.58,.106),(.58,.106),(.58,1.35),(0,2.45),(-.58,1.35)],-.046,.068,deep)
    p.box(0,-.074,.115,.885,.025,1.264,pane[1])
    arch(p,0,1.308,.46,-.165,.334,.124,base=.086)
    bead(p,0,1.308,.538,-.338,.049)
    trefoil(p,0,-.178,1.578,.419)
    p.box(0,-.21,.094,.075,.171,1.396)
    p.bar((0,-.097,1.588),(0,-.119,1.588),.409,pane[2],32)
    for j in range(7):p.box(0,-.125,.179+j*.183,.907,.027,.022,lead)
    for s in [-1,1]:
        p.prism([(s*.91,1.476),(s*.89,1.659),(0,3.08),(0,2.858)],.685,2.247,metal)
        p.bar((0,-.446,3.03),(s*.923,-.446,1.546),.064,metal,10)
        p.bar((s*.752,-.33,1.528),(s*.752,1.084,1.528),.053,metal)
        p.box(s*.641,-.138,.07,.134,.271,1.44)
    p.box(0,-.162,.008,1.583,.613,.158,dress,.91)
    # Folded lead aprons and standing seams interrupt the highlight on the cheeks.
    for side in [-1,1]:
        p.prism([(side*.671,.04),(side*.855,-.046),(side*.824,.178),(side*.654,.261)],.081,.69,metal)
        for n in range(5):
            v=-.412+n*.506
            p.bar((side*.887,v,1.665),(0,v,3.087),.024,metal,9)
        p.bar((side*.887,-.469,1.652),(0,-.469,3.084),.044,dress,12)
        for k in range(6):
            t=(k+.33)/6
            x=side*.89*(1-t);z=1.67+1.41*t
            p.bar((x,-.479,z),(x,-.521,z+.023),.021,brass,10)
    p.box(0,-.224,.16,1.67,.49,.043,metal)
    p.bar((0,-.445,3.052),(0,2.1,3.052),.061,metal,12)
    p.lathe(0,-.405,[(2.994,.075),(3.211,.052),(3.273,.101),(3.376,.034),(3.65,.011)],brass)
    return p.finish('Dormer | lead coping and cusps',.012)
luc=dormer()
for a in [0,pi]:
    m=hall@rot(a)
    edge=m@tr(0,-9.68,68.91)
    place(deck,edge,roofs)
    for i in [-3,-1,1,3]:
        place(field,edge@M.Rotation(pitch,4,'X')@tr(i*bay),roofs)
    p=Part()
    p.bar((-L/2,-9.778,68.89),(L/2,-9.778,68.89),.138,metal,16)
    for i in range(-23,24):p.bar((i-.048,-9.778,68.89),(i+.048,-9.778,68.89),.155,metal,12)
    for x in [-L/2+1.37,L/2-1.37]:
        p.bar((x,-9.798,49.94),(x,-9.798,68.88),.088,metal,12)
        for i in range(10):
            z=50.04+i*1.961;p.bar((x,-9.798,z),(x,-9.798,z+.13),.107,metal,12)
            p.bar((x,-9.803,z),(x,-9.4,z),.059)
    place(p.finish('Rainwater goods',.003),m,roofs)
    for h,count in [(1.856,6),(7.12,5)]:
        for i in range(count):
            x=(i-(count-1)/2)*(L-5.95)/(count-1)
            sc=1.04 if count==6 else .921
            place(luc,edge@tr(x,h*9.68/13.95-.073,h)@M.Scale(sc,4),lanterns)
def steeple(p,x,y,z,r,h,facets=16):
    p.lathe(x,y,[(z-.104,r*.98),(z,r*1.082),(z+h*.015,r*1.08),(z+h*.091,r*.9),(z+h*.92,r*.084),(z+h,.037*r)],slate,facets)
    for i in range(facets):
        a=i*tau/facets
        p.bar((x+.899*r*cos(a),y+.899*r*sin(a),z+h*.091),(x+.085*r*cos(a),y+.085*r*sin(a),z+h*.92),.026,metal,6,.012)
    p.lathe(x,y,[(z+h-.19,.081),(z+h+.282,.071),(z+h+.427,.166),(z+h+.551,.12),(z+h+.622,.054),(z+h+1.61,.007)],brass,12)
p=Part()
p.lathe(0,0,[(65.36,.085),(68.57,1.242),(69.33,1.35),(69.53,1.51),(69.68,1.313),(76.79,1.281),(77.02,1.412),(79.86,1.42),(80.09,1.613)],ash,16)
for j in range(8):
    p.x=rot(j*tau/8)
    p.box(0,-1.31,77.24,.414,.229,1.842,deep)
    arch(p,0,79,.2,-1.45,.264,.076,base=77.21,n=8)
    shaft(p,.476,-1.29,77.17,79.73,.081)
p.x=M.Identity(4);steeple(p,0,0,80.096,1.627,9.77)
corner=p.finish('Tourelle | eave lantern',.014)
for x in [-L/2,L/2]:
    for y in [-9,9]:place(corner,hall@tr(x,y),lanterns)
p=Part();p.lathe(0,0,[(79.46,1.86),(82.974,1.86),(83.251,2.149),(83.574,1.86),(86.997,1.934),(87.276,2.158)],ash,12)
for i in range(6):
    p.x=rot(i*tau/6)
    p.box(0,-1.877,83.6,.793,.231,2.33,deep)
    arch(p,0,85.914,.415,-1.983,.343,.089,base=83.6)
    shaft(p,.62,-1.769,83.506,86.961,.113)
    for j in range(11):p.box(0,-2,83.823+j*.185,.817,.18,.082,oak)
    finial(p,.908,-1.668,86.3,3.76,.337)
p.x=M.Identity(4);steeple(p,0,0,87.27,2.12,16.14,12)
place(p.finish('Fleche | openwork lantern',.012),hall,lanterns)
p=Part();p.box(0,0,49.493,L-1,18.1,.436,oak)
for i in range(9):
    x=(i-4)*(bay-.418)
    for s in [-1,1]:
        p.bar((x,s*8.49,62.8),(x,s*4.5,68.62),.235,oak)
        p.bar((x,s*8.49,68.27),(x,0,82.31),.246,oak)
    p.box(x,0,68.216,.482,17.19,.526,oak)
place(p.finish('Arch braces | interior proxy',.027),hall,inside)
print('Roof assembled',flush=True)


# Staircase shell with pierced, splayed slit windows, upper gallery and radiating corbels
N=20;R0=14.93
p=Part()
p.lathe(0,0,[(45,15.99),(49.6,15.35),(51.74,15.21),(52.07,15.04),(52.28,R0),(56.8,R0)],ash,160)
p.lathe(0,0,[(56.57,14.141),(101,14.141)],deep,120)
for z in [66.94,67.142,101.01,101.23,111.38,111.7,112.27]:
    r=15.27 if z<100 else 16.077
    p.lathe(0,0,[(z-.092,r-.395),(z,r),(z+.132,r),(z+.201,r-.116)],dress,160)
p.lathe(0,0,[(100.97,15.93),(112.43,15.93)],ash,160)
p.lathe(0,0,[(111.98,16.459),(112.71,16.87),(113.38,16.766),(116.1,15.402),(158.89,2.589),(166.7,.368)],slate,160)
for j in range(20):
    a=(j+.5)*tau/20
    p.bar((16.903*cos(a),16.903*sin(a),112.711),(15.416*cos(a),15.416*sin(a),116.1),.048,metal,7)
    p.bar((15.416*cos(a),15.416*sin(a),116.1),(2.605*cos(a),2.605*sin(a),158.89),.047,metal,7,.019)
p.lathe(0,0,[(166.51,.391),(167.62,.141),(167.96,.293),(168.386,.201),(168.724,.085),(170.7,.024)],brass)
place(p.finish('Stair | bellcast cone and drum',.018,True),tower,drum)
p=Part()
def wedge(a,b,z,h,m=ash):
    k=ceil((b-a)*90)
    for i in range(k):
        u=a+(b-a)*i/k;v=a+(b-a)*(i+1)/k
        p.stack([[(r*sin(t),-r*cos(t),zz) for r,t in [(14.19,u),(R0,u),(R0,v),(14.19,v)]] for zz in [z,z+h]],m)
z0=56.8
for j,(z,h) in enumerate([(59,2.415),(70.69,1.917),(76.94,2.025),(81.83,2.054),(86.62,2.01),(91.3,2.031),(96,1.98)]):
    wedge(-pi/N,pi/N,z0,z-z0)
    for sign in [-1,1]:
        a,b=sorted([sign*.0325,sign*pi/N])
        wedge(a,b,z,h)
    p.box(0,-14.324,z,.933,.069,h,pane[j%4])
    p.box(0,-14.72,z,.112,.421,h)
    p.box(0,-14.608,z+h*.55,.936,.189,.064,metal)
    for s in [-1,1]:p.box(s*.532,-14.825,z,.144,.364,h)
    p.box(0,-14.941,z-.132,1.346,.474,.151)
    p.box(0,-14.829,z+h,1.349,.307,.187)
    z0=z+h
wedge(-pi/N,pi/N,z0,101-z0)
seg=p.finish('Stair | recessed double light bay',.015,True)
for i in range(N):place(seg,tower@rot(tau*i/N),drum)
p=Part();step=2*15.91*math.tan(pi/52);rad=.569
p.box(0,-15.32,98.73,.416,1.532,.31,dress,1.3)
p.box(0,-15.287,99.044,.575,1.613,.693)
p.box(0,-15.42,99.731,.788,1.472,.227)
for j in range(12):
    a=pi*j/12;b=pi*(j+1)/12
    p.prism([(step/2+cos(i)*r,99.894+sin(i)*r) for i,r in [(a,rad),(b,rad),(b,.838),(a,.838)]],-15.421,1.291)
for s in [1,-1]:
    path=[(s*(step/2-rad*cos(j*pi/24)),99.894+rad*sin(j*pi/24)) for j in range(13)]
    p.prism(path+[(s*step/2,101.07),(0,101.07),(0,99.894)],-15.324,1.214,ash)
arcade=p.finish('Stair | gallery arch and corbel',.019)
for i in range(52):
    # Leave space where the southern stair turret ties into the gallery.
    angle=(i+.5)*tau/52
    if hypot(15.26*sin(angle)+7.2,-15.26*cos(angle)+11.3)<2.29:continue
    place(arcade,tower@rot(tau*i/52),drum)
for j in range(7):
    z=115.42+6.45*j;r=15.413-(z-116.1)*.2995
    for i in range(10):
        place(luc,tower@rot(i*tau/10+.102)@tr(0,-r-.063,z)@M.Scale(.735-.042*j,4),drum)
for x,y,b,t,r in [(-7.2,-11.3,95,136,3.35),(-10,-10.1,109,145,1.84),(-6.1,-14.2,115,143,1.76)]:
    p=Part()
    p.lathe(0,0,[(b,.211),(b+2.41,r*.59),(b+2.61,r*.681),(b+2.75,r*.606),(b+4.02,r*.819),(b+4.25,r*.867),(b+4.41,r*.821),(b+5.83,r),(b+6.041,r*1.085),(b+6.264,r),(t-5.808,r),(t-5.551,r*1.055),(t-5.344,r),(t-.61,r),(t-.184,r*1.119),(t,r*1.15)],ash,40)
    for j in range(8):
        p.x=rot(tau*j/8);p.box(0,-r,t-4.61,.613,.115,2.546,deep)
        arch(p,0,t-2.115,.291,-r-.084,.234,.108,base=t-4.66,n=9)
        p.box(0,-r-.059,t-4.825,.941,.316,.167)
    p.x=M.Identity(4);steeple(p,0,0,t,r*1.143,12.442,20)
    place(p.finish('Stair | satellite turret',.016),tower@tr(x,y),drum)
print('Drum assembled',flush=True)

# Lake terrace: pier pads, string courses and arched corbelling. All inside the study.
plinth=collection('08 Hall | lake terrace')
p=Part()
p.box(0,0,48.9,L+5.98,27.19,1.1,ash)
p.box(0,0,49.95,L+6.18,27.46,.223,dress)
p.box(0,0,49.41,L+6.12,27.39,.174)
p.box(0,0,48.46,L+5.81,26.98,.54,ash)
p.box(0,0,39.62,L+2.9,24.92,9.06,ash)
place(p.finish('Quay | outcrop plinth',.038),hall,plinth)
def console():
    p=Part()
    p.box(0,-.25,50.18,1.47,.52,.145)
    for j in [-.5,0,.5]:
        p.box(j,-.27,50.316,.17,.24,.566)
        p.box(j,-.27,50.851,.236,.314,.088)
    for j in [-.25,.25]:
        for k in range(9):
            p.prism([(j+r*cos(a),50.889+r*sin(a)) for a,r in [(pi*k/9,.151),(pi*k/9,.242),(pi*(k+1)/9,.242),(pi*(k+1)/9,.151)]],-.27,.246)
    p.box(0,-.27,51.042,1.47,.421,.133)
    p.box(0,-.27,51.157,1.472,.48,.069)
    p.x=rot(pi/2)
    pts=[(-.218,48.56),(-.218,48.204),(.061,48.167),(.119,47.878),(.246,47.71),(.272,47.479),(.51,47.42),(.733,46.89),(.831,46.48),(1.187,46.121),(1.63,46.121),(1.63,48.56)]
    p.prism(pts,0,.639,ash)
    p.x=M.Identity(4)
    p.box(0,.377,48.32,.781,1.56,.191)
    p.box(0,.61,47.702,.65,.94,.171)
    return p.finish('Quay | carved corbel and blind arcade',.013)
unit=console()
for a,half,count in [(0,13.303,36),(pi/2,(L+5.456)/2,18),(-pi/2,(L+5.456)/2,18)]:
    for i in range(count):
        x=(i-(count-1)/2)*1.47
        if a==pi/2 and x>0:continue
        place(unit,hall@rot(a)@tr(x,-half),plinth)


# Retain all original background architecture. Only purpose-built plates and rigs are active.
shoot.setup();shoot.cameras(hall)
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.cycles.max_bounces=10;S.cycles.diffuse_bounces=4;S.cycles.glossy_bounces=4;S.cycles.transmission_bounces=8
S.cycles.transparent_max_bounces=8;S.cycles.sample_clamp_indirect=8;S.cycles.samples=128;S.cycles.adaptive_threshold=.009
S.cycles.use_light_tree=True
for ob in list(S.objects):
    if ob.type=='LIGHT' or ob.name in ['Loch veils']:ob.hide_render=True
light=collection('07 photometric study')
def lamp(kind,key,t,colour,size):
    d=D.lights.new(key,kind);d.color=colour
    ob=O.new(key,d);light.objects.link(ob);ob.matrix_world=t
    if kind=='AREA':d.shape='DISK';d.size=size
    elif kind=='SUN':d.angle=size
    else:d.shadow_soft_size=size
    return ob
sun=lamp('SUN','Autumn sun',hall,(1,.89,.724),.049)
practicals=[]
for j in range(6):
    ob=lamp('POINT','Hall lantern',(hall@tr((j-2.5)*7.25,0,60.66)),(1,.565,.228),1.75)
    ob.visible_glossy=False;ob.visible_transmission=False
    practicals.append(ob)
# Warm reflected fill strikes hanging timber and a recessed inner plaster face.
p=Part()
p.box(0,5.7,50,L-2.45,.32,18.85,ash)
for i in range(13):
    x=(i-6)*3.45
    p.box(x,5.42,50,.238,.5,18.6,oak)
p.box(0,0,68.19,L-2.56,16.94,.23,oak)
place(p.finish('Bounce | interior screens and timber ribs',.025),hall,inside)
S.animation_data_clear()
for f,alt,az,color,power,ev,watts in [(180,32,-39,(1,.894,.758),5.23,.205,0),(300,14,-50,(1,.615,.33),2.83,.57,6200)]:
    S.frame_set(f)
    sun.rotation_euler=(radians(90-alt),0,hall.to_euler().z+radians(az))
    sun.data.energy=power;sun.data.color=color
    sun.keyframe_insert('rotation_euler',frame=f);sun.data.keyframe_insert('energy',frame=f);sun.data.keyframe_insert('color',frame=f)
    for ob in practicals:
        ob.data.energy=watts;ob.data.keyframe_insert('energy',frame=f)
    S.view_settings.exposure=ev;S.view_settings.keyframe_insert('exposure',frame=f)
# Keep exposure of inherited distant practicals under the warm indirect window light.
for key in ['ChoirGlass','LeadedGlass','Crystal']:
    m=D.materials.get(key)
    if not m:continue
    for b in list(m.node_tree.nodes):
        if b.type!='BSDF_PRINCIPLED':continue
        slot=b.inputs.get('Emission Strength')
        if not slot or not slot.is_linked:continue
        src=slot.links[0].from_socket
        gain=node(m,'Math',b.location.x-205,b.location.y-730,operation='MULTIPLY',label='Distant lamps')
        link(m,gain,0,src);link(m,gain,1,.072);link(m,b,'Emission Strength',gain.outputs[0])
# Use the original HDR skies with a cooler sky component at dusk; sun remains warm.
world=S.world
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
base=bg.inputs['Color'].links[0].from_socket
balance=node(world,'MixRGB',bg.location.x-210,bg.location.y-310,blend_type='MULTIPLY',label='Twilight skylight balance')
link(world,balance,1,base);link(world,balance,2,(.677,1.14,1.69,1));link(world,bg,'Color',balance.outputs[0])
for frame,k in [(180,.063),(300,1.)]:
    balance.inputs[0].default_value=k;balance.inputs[0].keyframe_insert('default_value',frame=frame)
S.frame_set(180);S.camera=O['Plate.09_HallDay']
S.render.resolution_x=2400;S.render.resolution_y=1395
S.render.filepath='//shots/hand/plate_'
S.name='Great Hall | HBP exterior study'
S['Note']='Day 180 / Twilight 300. 00 contains muted original assets. Art prototype only.'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.clip_end=6000;space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
gen=sys.argv[sys.argv.index('--')+1]
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(R/('GreatHall_ArtMaster.blend' if gen=='final' else 'Hall_'+gen+'.blend')),compress=True)
print('MASTER SAVED',gen,flush=True)
shoot.render()

