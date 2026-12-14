keys=['WoodenBridge','Boathouse','StoneBridge','Viaduct','Suspension','Owlery','Greenhouse','PalmHouse','Hagrid','Tracks','Stones.Circle','Shore.Bedrock','Quidditch']
for key in keys:reface(key,('Viaduct.Gate','Viaduct.Portal','Viaduct.Turret'))
fenestrate(keys)
for key,l,w,z,n in [('Viaduct',hypot(45,200)*.2926,5.35,49.85,9),('StoneBridge',104*.2926,5.64,50,3),('Suspension',hypot(58,41)*.2926,3.74,50,1)]:
    p=Part();step=l/n;r=step*.3825;spring=z-1.15-r*1.018
    for s in [-1,1]:
        y=s*(w*.49+.104)
        for j in range(n):
            x=step*(j+.5)-l/2
            for i in range(25):
                a=pi*(i+.017)/25;b=pi*(i+.983)/25
                d=.559 if i==12 else .385
                p.prism([(x+u*cos(t),spring+u*sin(t)) for u,t in [(r-.045,a),(r-.045,b),(r+d,b),(r+d,a)]],y,.258,dress if i%7 else ash)
            for rr in [r-.064,r+.453]:
                for i in range(24):
                    def at(j):return (x+rr*cos(j*pi/24),y+s*.119,spring+rr*sin(j*pi/24))
                    p.bar(at(i),at(i+1),.054,dress)
        for i in range(n+1):
            x=step*i-l/2
            p.lathe(x,s*w*.445,[(spring-2,.329),(spring-.82,.46),(spring-.24,.561),(spring,.45),(z-.91,.409),(z-.61,.53),(z-.38,.463),(z+.02,.227)],dress,8)
            for j in range(5):
                a=x+(j-2)*step/5
                if abs(a)>l/2:continue
                p.box(a,s*w*.514,z-1.427,.234,.481,.534,dress,1.641)
            if key=='Viaduct':
                for dx in [0,step*.5] if i<n else [0]:
                    shaft(p,x+dx,s*(w*.5+.16),z+.393,z+2.753,.119)
                    p.box(x+dx,s*(w*.5-.11),z+3.048,.571,.585,.177,dress)
                    if dx==0:bud(p,x,s*(w*.5-.11),z+3.213,.166)
            else:
                p.box(x,s*w*.46,z,.614,.731,1.683,dress)
                p.box(x,s*w*.46,z+1.633,.871,.87,.266,dress,.78)
        if key!='Viaduct':
            for j in range(int(l)):
                p.box((j+.5-int(l)*.5)*l/int(l),s*w*.46,z+1.551,l/int(l)-.013,.63,.187,dress)
        p.bar((-l/2,s*w*.54,z-.104),(l/2,s*w*.54,z-.104),.121,dress,9)
    finish(p,'Voussoirs and pier responds | '+key,O[key].matrix_world.copy(),key,.009)
key='WoodenBridge';l=233*.2926
def pt(i,y,z):
    t=i/22
    return V((l*(t-.5),.83*sin(tau*t)+y,z-.61*sin(pi*t)+.11*sin(5*pi*t)))
p=Part()
for s in [-1,1]:
    y=2.092*s
    for j in range(22):
        for dx in [.232,.762]:
            p.bar(pt(j+dx,y,49.581),pt(j+dx,y,50.834),.071,oak)
        for level in [49.74,50.664,53.282,53.83]:
            p.bar(pt(j,y,level),pt(j+1,y,level),.069,oak)
        for dx in [.188,.5,.812]:
            p.bar(pt(j+dx,y,53.291),pt(j+dx,y,53.81),.052,oak)
        for u in [-1,1]:
            p.bar(pt(j+.50+u*.47,y,51.781),pt(j+.5+u*.173,y,53.582),.098,oak)
        for z in [49.7,50.771,53.411]:
            p.bar(pt(j,y,z),pt(j,2.267*s,z),.096,metal,8)
        p.bar(pt(j,2.731*s,53.769),pt(j+1,2.731*s,53.769),.107,metal,9)
    for j in range(1,21,4):
        for i in range(j,j+4,2):
            for h in [48.741,40.58,32.37]:
                if h<39 and (j==1 or j==17):continue
                p.bar(pt(i,y,h),pt(i+2,y,h),.203,oak,8)
                p.bar(pt(i,y,h),pt(i+2,y,h-8.16),.182,oak,8)
                p.bar(pt(i,y+.266*s,h-8.16),pt(i+2,y+.266*s,h),.169,oak,8)
                p.bar(pt(i,y,h),pt(i,y,h-8.16),.213,oak,8)
                p.bar(pt(i+1,y-.2*s,h-4.08),pt(i+1,y+.58*s,h-4.08),.139,metal,8)
                p.bar(pt(i,-y,h-8.16),pt(i,y,h-8.16),.158,oak)
                p.bar(pt(i,y,h-8.16),pt(i+2,y,h-8.16),.157,oak,8)
    for j in range(5,17,4):
        for i in range(j,j+4,2):
            p.bar(pt(i,y,24.21),pt(i+2,y,16.07),.168,oak)
            p.bar(pt(i,y,16.07),pt(i+2,y,24.21),.166,oak)
            p.bar(pt(i,y,16.07),pt(i+2,y,16.07),.191,oak)
            p.bar(pt(i,y,16.07),pt(i,y,24.21),.192,oak)
            p.bar(pt(i+1,y-.17*s,20.14),pt(i+1,y+.19*s,20.14),.133,metal)
    for j in [7,11,15]:
        x,yy,z=pt(j,y,0)
        p.lathe(x,yy,[(-4,1.066),(11+z,.812),(15.61+z,.643),(16.212+z,.898)],ash,8)
finish(p,'Raking trestles | crooked bridge',O[key].matrix_world.copy(),key)

builtwing('Boathouse',hypot(69,8)*.2926,11.9,1.8,9.6,7,5,1,0)
rounddress('Owlery',4.4,72,99,15)
p=Part()
for i in range(10):
    p.x=rz((i+.5)*tau/10)
    for j in (1,2):
        z=91.70+2.25*j
        lancet(p,0,-4.466,z,.771,1.39,.099,dress,deep,False)
        p.box(0,-4.69,z-.197,1.092,.716,.123,oak)
        for dx in [-.32,.32]:p.bar((dx,-4.381,z-.689),(dx,-4.946,z-.18),.058,oak)
    p.box(0,-4.335,97.521,.306,.611,.529,dress,1.519)
finish(p,'Owlery | flight ledges',O['Owlery'].matrix_world.copy(),'Owlery')
p=Part()
for y in [-4.7,4.7]:
    for x in range(32):p.box(12.62+x*.279,y,1.695,.268,2.33,.096,oak)
    for x in [16,19,21]:
        for z in [1.832,2.351]:p.lathe(x,y,[(z,.267),(z+.116,.268)],metal,12)
        p.bar((x,y,2.561),(x,y,2.67),.282,metal,12)
for s in [-1,1]:
    p.bar((10.916,s*5.53,9.39),(10.916,0,16.46),.116,oak)
    p.bar((10.91,s*4.3,8.83),(10.91,s*1.82,11.929),.162,oak)
    shaft(p,10.68,s*3.846,1.85,9.11,.173)
for z in [9.09,9.391]:p.bar((10.907,-5.736,z),(10.907,5.736,z),.14,oak,8)
finish(p,'Loch landing | king post and decking',O['Boathouse.Pier'].matrix_world.copy(),'Boathouse',.009)
path=[(1135,965,49.9),(1096,1017,44.4),(1112,1047,41.1),(1194,1038,34.2),(1204,1016,32.1),(1177,947,25.3),(1204,921,22),(1236,933,19),(1235,968,16),(1274,1026,10),(1290,1006,8.2),(1305,964,5),(1345,978,3.8),(1378,1013,2.04)]
p=Part()
for a,b in zip(path,path[1:]):
    d=P(*b)-P(*a);p.x=tr(*P(*a))@rz(atan2(d.y,d.x))
    l=hypot(d.x,d.y);n=round(l/.84)
    for y in [-1.82,1.82]:
        for i in range(n):
            x=i*l/n;z=i*d.z/n
            p.prism([(x,z+1.411),(x+l/n-.013,z+d.z/n+1.411),(x+l/n-.013,z+d.z/n+1.642),(x,z+1.642)],y,.69,dress if i%6 else ash)
            if i%6==0:
                p.box(x,y,z-.381,.762,.81,2.123,ash)
                p.box(x,y,z+1.731,.918,.932,.18,dress,.81)
                p.box(x,y,z+1.904,.745,.763,.231,dress,.313)
finish(p,'Descent | graded coping',tr(),'Boathouse.Descent',.014)
glass=D.materials.new('School | crown glass over fernery');glass.use_nodes=True
bs=glass.node_tree.nodes['Principled BSDF']
values(bs,{'Base Color':(.204,.32,.282,1),'Transmission Weight':.329,'IOR':1.511,'Roughness':.175,'Coat Weight':.39,'Specular IOR Level':.69})
for ob in list(S.objects):
    if ob.type!='MESH' or not ob.name.startswith(('Greenhouse.','PalmHouse')) or ob.hide_render:continue
    for i,m in enumerate(ob.data.materials):
        if m and ('Crystal' in m.name or 'lass' in m.name):ob.data.materials[i]=glass
    p=Part()
    if ob.name=='PalmHouse':
        for z,r in [(50.11,5.472),(52.29,5.491),(54,5.796),(56,4.795),(57,3.64),(58.17,1.103)]:
            for i in range(16):
                a=i*pi/8;b=a+pi/8
                p.bar((r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),.092,metal)
        p.lathe(0,0,[(58.05,1.22),(58.34,1.379),(58.68,.686),(58.914,.738),(59.367,.113)],metal)
        bud(p,0,0,59.301,.216,brass)
    else:
        l,w=(31.6,6.32) if int(ob.name.split('.')[2]) in [249,283] else (28.2,6.15)
        for s in [-1,1]:
            for i in range(5):
                t=i/5
                p.bar((-l/2,s*(w*.5+.101)*t,55.091-t*2.362),(l/2,s*(w*.5+.101)*t,55.091-t*2.362),.053,metal)
            for z in [49.81,50.71,51.632,52.467]:p.box(0,s*w*.5,z,l,.141,.057,metal)
            for i in range(16):
                x=(i/16-.5+1/32)*l
                p.bar((x,s*w*.5,49.91),(x,s*w*.5,52.64),.052,metal)
                p.bar((x,s*(w*.5+.118),52.71),(x,0,55.079),.047,metal)
            p.x=rz(s*pi/2)
            for j in range(-4,5):
                p.box(.646*j,-l*.5-.104,49.8,.066,.242,5.206-abs(j)*.51,metal)
            p.x=tr()
        for i in range(17):bud(p,l*(i/16-.5),0,55.093,.107,metal)
    finish(p,'Growing frames | '+ob.name,ob.matrix_world.copy(),ob.name)
camera('Pier',(204,-99,10),(149,-82,8.4),42)
camera('Owl',(-216,84,102),(-168,101,94),41)
camera('Glass',(105,193,78),(74,152,53),42)
camera('Steps',(165,-129,42),(108,-57,22),51)

camera('OwlFull',(-235,68,94),(-168,101,92),32)
camera('BridgeWide',(199,15,61),(49,-7,49),49)
camera('Gorge',(-154,-124,44),(-132,-15,35),38)
camera('Firth',(-259,-316,78),(-13,3,62),34)
camera('Backbank',(-282,206,123),(-1,31,56),36)
camera('LochLow',(247,-264,9),(21,-19,68),37)

