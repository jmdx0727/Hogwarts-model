"""Metre-scale fabric library. Keep the R10 geometry on disk and the existing plan origins."""
def pm(name):return D.materials['Plate • '+name]
ash,dress,slate,metal,brass,lead,oak,deep=[pm(k) for k in ('Bedded sandstone','Chiselled dressings','Welsh slate','Patinated lead','Gilt copper','Solder','Roof oak','Recess')]
pane=[pm('Hand cast '+str(i)) for i in range(7)]
kit=(base.parent/'source/study.py').read_text(encoding='utf-8-sig')
exec(kit[kit.index('class Part:'):kit.index('masters={}')])
exec(kit[kit.index('def point('):kit.index('def lancet_glass')])
exec(kit[kit.index('def node('):kit.index('def brick(')])
def values(n,settings):
    for t,v in settings.items():n.inputs[t].default_value=v
def animate(sock,arr):
    for f,v in arr:
        sock.default_value=v;sock.keyframe_insert('default_value',frame=f)
def glassback(i):
    k='School | leaded cavity '+str(i)
    if k in D.materials:return D.materials[k]
    m=D.materials.new(k);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    values(b,{'Base Color':[(.061,.10,.127,1),(.122,.138,.139,1),(.098,.125,.119,1)][i],'Roughness':.259,'Metallic':.29,'IOR':1.521})
    info=node(m,'ObjectInfo',-1040,150);r=node(m,'ValToRGB',-750,140)
    link(m,r,0,info.outputs['Random'])
    r.color_ramp.elements[0].position=.17;r.color_ramp.elements[0].color=(.027,.037,.048,1)
    r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=(1.,.473,.129,1)
    r.color_ramp.elements.new(.49).color=(.34,.119,.044,1)
    link(m,b,'Emission Color',r.outputs[0]);animate(b.inputs['Emission Strength'],[(1,.36),(180,0),(300,.49),(420,1.15),(540,.33)])
    return m
backs=[glassback(i) for i in range(3)]
mapping={'Ashlar':ash,'Buff':dress,'Parapet':dress,'Slate':slate,'Oak':oak,'Brass':brass,'Flashing':metal,'LeadedGlass':backs[1]}
def finish(p,title,frame,owner,width=0,cyl=False):
    if not p.f:return
    me=p.finish(title,0,cyl=cyl)
    ob=obj(title,me,group(stage+' | '+owner),frame)
    ob['region']=owner;ob['edition']=stage
    if width:
        md=ob.modifiers.new('Softened arrises','BEVEL');md.width=width;md.angle_limit=.64;md.segments=2
    return ob
def dress_shell(o,owner):
    if o.type!='MESH' or o.hide_render:return
    o['region']=owner;o['edition']=stage
    for k,m in enumerate(o.data.materials):
        if m and m.name in mapping:o.data.materials[k]=mapping[m.name]
    if len(o.data.vertices)<10000 and len(o.modifiers)==0:
        md=o.modifiers.new('Chisel arrises','BEVEL');md.width=.019;md.angle_limit=.61;md.segments=2
def mute(o):o.hide_viewport=True;o.hide_render=True
def reface(owner,skip=()):
    for o in list(S.objects):
        if (o.name==owner or o.name.startswith(owner+'.')) and o.type=='MESH' and not o.hide_render and not o.name.startswith(skip):
            if not o.data.name.startswith('Kit.'):dress_shell(o,owner)
def lancet(p,x,y,b,w,h,d=.10,stone=dress,mat=None,split=True):
    r=w*.5;z=b+h-r*sqrt(3)
    if mat:
        path=[(x-r,b),(x+r,b)]+[point(x,z,r,1,i/12) for i in range(13)]+[point(x,z,r,-1,i/12) for i in reversed(range(12))]
        p.prism(path,y+.041,.066,mat)
    arch(p,x,z,r,y,d*1.65,d,stone,base=b,n=11,sep=.009)
    if split:
        p.bar((x,y-.026,b),(x,y-.026,b+h),d*.37,lead,8)
        for i in range(1,max(2,round((z-b)/(w*.61)))+1):
            t=b+(z-b)*i/max(2,round((z-b)/(w*.61)))
            p.box(x,y-.016,t,w,.048,.038,lead)
    p.box(x,y,b-.107,w+d*3,.39,.113,stone)
def bud(p,x,y,z,r,mat=dress):
    p.lathe(x,y,[(z,r*.71),(z+r*.35,r),(z+.62*r,r),(z+.8*r,r*.67),(z+r*2.09,.21*r),(z+2.32*r,.38*r),(z+2.62*r,.09*r)],mat,8)
def fin(p,x,y,z,h):
    p.lathe(x,y,[(z-.13,.173*h),(z+.25*h,.147*h),(z+.29*h,.194*h),(z+.34*h,.15*h),(z+.87*h,.034*h),(z+.92*h,.056*h),(z+h,.019*h)],dress,8)
    for j in range(4):
        a=j*pi/2
        for l in [.39,.515,.64,.756]:
            r=(1-l)*h*.209
            p.bar((x+r*sin(a),y+r*cos(a),z+l*h),(x+(r+.049*h)*sin(a),y+(r+.049*h)*cos(a),z+(l+.071)*h),.036*h,dress,6,.015*h)
def window(kind,mode):
    name='Study window | '+kind+' / '+str(mode)
    if D.meshes.get(name):return D.meshes[name]
    p=Part();wide=kind in ['Tracery','Oriel','Portal'];door=kind=='Portal'
    r=1 if wide else .5;h=5.10 if wide else 2.15;b=0;z=h-1.73205*r
    w=.145 if wide else .089
    path=[(-r,0),(r,0)]+[point(0,z,r,1,i/18) for i in range(19)]+[point(0,z,r,-1,i/18) for i in reversed(range(18))]
    p.prism(path,-.086,.033,oak if door else backs[mode])
    if not door:p.prism(path,-.12,.014,pane[[2,0,1][mode]])
    arch(p,0,z,r,-.134,.372,w,base=0,n=12,sep=.013)
    arch(p,0,z,r+w*.97,-.084,.276,w*.69,base=0,n=12,sep=.008)
    bead(p,0,z,r+.02,-.313,w*.326,base=0)
    p.box(0,-.162,-.122,2*r+4*w,.542,.137,dress,.985)
    p.box(0,-.121,-.21,2*r+3*w,.437,.087,ash)
    for s in [-1,1]:
        if wide:shaft(p,s*(r+.17),-.295,0,z,.077)
        p.box(s*(r+w*.81),-.2,z-.079,.26 if wide else .172,.323,.104,dress)
        if wide:bud(p,s*1.122,-.326,z,.123)
    if door:
        for i in range(-5,6):
            u=i*.174;cap=z+sqrt(4-(abs(u)+1)**2)
            p.box(u,-.115,0,.165,.089,cap-.1,oak)
        for q in [.39,1.85,3.12]:
            p.box(0,-.18,q,1.958,.066,.074,metal)
            for i in range(-4,5):p.bar((i*.192,-.214,q+.031),(i*.192,-.233,q+.031),.016,brass,8)
        p.hoop(.18,-.236,1.41,.095,.016,brass)
    elif wide:
        stems=3 if mode==1 else 2
        for i in range(stems):
            x=-1+(i+.5)*2/stems
            arch(p,x,3.24,1/stems-.062,-.201,.169,.068,base=.014,n=10,sep=.01)
            p.box(x,-.16,.01,.023,.043,3.58,metal)
        for i in range(1,stems):p.box(-1+i*2/stems,-.227,0,.108,.193,3.291,dress)
        for i in range(1,8):p.box(0,-.162,i*.45,1.95,.048,.028,metal)
        p.box(0,-.234,1.8,2.144,.174,.092,dress)
        if mode==1:rosette(p,0,-.299,4.117,.413,5)
        else:trefoil(p,0,-.292,4.29,.359)
    else:
        if kind=='Lancet':p.box(0,-.164,.02,.056,.086,1.90,dress)
        for i in range(1,4):p.box(0,-.156,i*.411,.99,.043,.027,metal)
        if mode==2:p.hoop(0,-.194,1.584,.195,.035,dress,18,6)
    return p.finish(name,0)
def fenestrate(owners):
    records=[]
    for o in list(S.objects):
        if o.type!='MESH' or not o.data.name.startswith('Kit.') or o.hide_render:continue
        owner=next((n for n in owners if o.name.startswith(n+'.')),None)
        if not owner:continue
        k=o.data.name.split('.')[1]
        if k not in ('Arrow','Portal','Oriel','Tracery','Lancet'):continue
        mode=1 if owner.startswith(('Central','Durham','Bell')) else 2 if owner.startswith(('Clock','Quad','Astronomy')) else 0
        o.data=window(k,mode);o['region']=owner;o['edition']=stage;records.append(o)
    versions={tuple(round(a,3) for a in ob.location) for ob in records}
    for o in S.objects:
        if o.name.startswith(('Conservation.Tracery','Conservation.Lancet','Conservation.Arrow','Conservation.Oriel','Conservation.Portal')) and tuple(round(a,3) for a in o.location) in versions:mute(o)
    print('WINDOWS',stage,len(records),flush=True)
def rounddress(key,r,z,e,h,n=12):
    frame=O[key].matrix_world.copy();p=Part()
    for a,b in [(z+.21,.27),(e-3.12,.33),(e-.14,.22)]:
        u=r*(1.06 if a>e-1 else 1)
        p.lathe(0,0,[(a-.26,u-.07),(a-.1,u+b),(a,u+b+.045),(a+.06,u+b+.02),(a+.13,u-.02)],dress,64)
    for i in range(n*2):
        p.x=rz(i*pi/n)
        y=-r-.165
        p.box(0,y,e-3.82,.247,.476,.665,dress,1.52)
        p.box(0,y-.083,e-3.24,.436,.49,.135,dress)
        if i%2==0:p.bar((0,-r-.062,e-3.66),(0,-r-.264,e-3.51),.118,dress,8,.072)
    if h>4:
        for j in range(n):
            p.x=rz(j*tau/n)
            for a,b in zip([.01,.07,.83],[.07,.83,1]):
                def rad(t):return (1.07-(t-.01)*1.52 if t<=.07 else 1.05-1.08*t if t<=.83 else .155-.75*(t-.83))*r*1.065
                p.bar((0,-rad(a),e+h*a),(0,-rad(b),e+h*b),.051,metal,7,.034)
        p.x=M.Identity(4);p.lathe(0,0,[(e+h-.38,.204),(e+h,.168),(e+h+.19,.248),(e+h+.367,.094),(e+h+1.16,.049)],brass)
    return finish(p,'Corbel course | '+key,frame,key)
def builtwing(key,l,w,z,e,h,bays,tiers,style=0):
    # Roof roll joints follow the true rake. Pier stringcourses are stepped at each change of section.
    m=O[key].matrix_world.copy();p=Part();pitch=atan2(h,w*.5+.183)
    for a in [0,pi]:
        p.x=rz(a);y=-w*.5
        for j in range(bays+1):
            x=l*(j/bays-.5)
            if key=='Quad.LakeRange' and abs(x)<5:continue
            for k in range(tiers+1):
                basez=z+(e-z)*k/tiers
                if k<tiers:
                    for s in [-1,1]:
                        p.bar((x+s*.273,y-.765,basez),(x+s*.24,y-.765,basez+(e-z)/tiers-.082),.084,dress,8,.076)
                p.box(x,y-.474,basez-.41,1.185,1.213,.206,dress,.932)
                p.box(x,y-.512,basez-.212,1.091,1.176,.148,dress,.851)
            if style and (style==2 or j%2==0):fin(p,x,y-.563,e-.13,2.7 if style==2 else 1.91)
            for k in range(1,round((e-z)/1.3)):
                zz=z+1.3*k;reach=.978 if (zz-z)/(e-z)<.38 else .839
                p.box(x,y-reach+.064,zz,.71,.134,.055,dress)
        for ii in range(int(l/.648)):
            x=(ii+.5-int(l/.648)/2)*.648
            p.box(x,y-.279,e-.985,.197,.438,.386,dress,1.52)
        p.bar((-l*.5,y-.616,e-.105),(l*.5,y-.616,e-.105),.106,metal,12)
        p.x=rz(a+pi/2)
        for s in [-1,1]:
            p.bar((s*(w*.5+.145),-l*.5-.347,e-.12),(0,-l*.5-.347,e+h+.07),.169,dress,10)
            for i in range(1,max(2,round(w/2))):
                t=i/round(w/2)
                p.bar((s*t*(w*.5+.145),-l*.5-.351,e+h*(1-t)-.128),(s*t*(w*.5+.145),-l*.5-.351,e+h*(1-t)+.13),.19,dress,9)
        if h>5:
            p.hoop(0,-l*.5-.44,e+h*.384,min(1.55,w*.077),.154,dress,40,8)
            p.bar((0,-l*.5-.386,e+h*.384),(0,-l*.5-.42,e+h*.384),min(1.55,w*.077),deep,44)
            trefoil(p,0,-l*.5-.516,e+h*.384,min(1.55,w*.077)*.85)
        if style==2:fin(p,0,-l*.5-.248,e+h-.223,2.4)
    p.x=M.Identity(4)
    for j in range(int(l)):
        x=j-l/2
        p.bar((x,0,e+h+.139),(x+.116,0,e+h+.139),.184,metal,10)
    return finish(p,'Roof and buttress masonry | '+key,m,key)
def towerbay(key,L,W,E,H):
    p=Part();m=O[key].matrix_world.copy()
    for j in range(4):
        p.x=rz(j*pi/2);l,w=(W,L) if j%2 else (L,W);y=-w/2
        for x in [-l*.424,l*.424]:
            for k in range(2):
                shaft(p,x,y-.92,E-19.3+k*9.6,E-10.02+k*9.6,.163)
                for s in [-1,1]:shaft(p,x+s*.27,y-.815,E-19.3+k*9.6,E-10.02+k*9.6,.096)
            fin(p,x,y-.67,E-.08,3.76)
        for x in [-l*.135,l*.135]:
            for k in range(2):
                z=E-19.28+k*9.31
                shaft(p,x,y-.261,z,z+8.96,.146)
                bud(p,x,y-.43,z+8.31,.249)
        for z in [E-.17,E-10.08,E-19.11]:
            p.box(0,y-.49,z,l+.84,.37,.108,dress,.992)
            for k in range(15):p.box((k-7)*l/15,y-.359,z-1.039,.269,.488,.344,dress,1.46)
        for s in [-1,1]:
            p.bar((s*l*.34,y-.47,E),(0,y-.47,E+H*.37),.188,dress,10)
            p.bar((s*(l/2+.33),y-.31,E),(s*.26,-.26,E+H),.102,metal,10)
        for i in range(10):
            x=(i-4.5)*l*.0901
            lancet(p,x,y-.22,E-22.43,l*.058,2.12,.078,dress,backs[2],False)
        p.box(0,y-.258,E-22.79,l,.582,.15,dress)
        p.box(0,y-.294,E-22.64,l+.12,.621,.086,dress)
    finish(p,'Bell chamber | '+key,m,key)

