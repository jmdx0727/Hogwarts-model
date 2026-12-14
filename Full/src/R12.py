# Western transept and court. Align the dial with the bridge end, rather than the nave centre.
ranges={'Quad.LakeRange':(136,13.4,50,81.5,12.8,6,3,1),'Quad.North':(160,16.4,50,82,14.5,8,3,0),'Quad.South':(156,16.3,50,81,14,8,3,0),'Hospital.West':(108,16,50,82.6,14,6,3,1),'Hospital.Link':(65,5.7,50,66,4.5,5,1,0),'Library.Range':(173,14.4,49,72,10.4,8,3,2),'Middle.West':(167,14.7,49,70.8,11,9,2,1),'Training.CoveredWalk':(hypot(58,41),8.6,49,59,6,3,1,0)}
forts={'Gryffindor':(5.4,48,100,24),'Quad.SW':(5.28,48,90,22),'Quad.NE':(5.18,48,88,22),'Lookout':(3.1,48,88,18),'NorthStair':(3.14,48,84,16),'Courtyard.Battlement':(5.98,42,57,5.6),'Training.Gate':(4.69,42,65,12,8)}
keys=list(ranges)+list(forts)+['Clock.Transept','Clock.Court','Clock.Corner','Clock.Cloister','Clock.Fountain','Training.Curtain','Training.Ward','Quad.Retaining','Quad.Oriel','Quad.Gallery','ViaductCourt','Court.Corner','Durham.Cloister','Glasshouse.Parapet','Entrance.GreatDoor']
for o in list(S.objects):
    if o.name.startswith(('Clock.Belfry','Clock.Dial','Conservation.Clock.Belfry','Conservation.Clock.Dial')):mute(o)
for key in keys:reface(key)
fenestrate(keys)
for key,(l,*args) in ranges.items():builtwing(key,l*.2926,*args)
for key,args in forts.items():rounddress(key,*args)
key='Clock.Belfry';frame=tr(*O[key].location)@rz(-pi/2)
p=Part()
p.prism([(-5.68,49),(5.68,49),(5.68,93),(0,105.52),(-5.68,93)],-5.4,13.2,ash)
for s in (-1,1):
    p.box(10.68*s,-7.1,49.76,10.04,3.38,38.43,ash)
    for x in [7.65,10.71,13.77]:
        for j in range(6):
            z=52.32+5.57*j
            lancet(p,s*x,-8.95,z,.959,3.041,.126,dress,backs[j%3])
        for dx in [-1.5,1.5]:
            if dx<0 and x>8:continue
            p.box(s*(x+dx),-8.81,50.1,.412,.642,36.7,ash)
    p.box(s*10.83,-9,86.53,10.167,1.162,.392,dress)
    p.box(s*10.83,-9,86.96,10.306,1.241,.68,dress,1.05)
    for i in range(13):
        x=s*(6.14+i*.767)
        p.box(x,-9.05,85.27,.298,.721,1.26,dress,1.484)
        p.box(x,-8.973,84.95,.194,.52,.38,ash,1.5)
    for i in range(3):
        z=50.14+14.3*i
        p.box(s*5.54,-11.248,z,1.21,3.619,14.326,ash)
        p.box(s*5.54,-11.266,z+13.84,1.54,4.08,.44,dress,.92)
        for t in [-1,1]:shaft(p,s*5.54+t*.393,-13.046,z+.08,z+13.91,.134)
    fin(p,s*5.54,-12.274,93,5.39)
    p.bar((0,-12.35,105.61),(s*5.78,-12.35,92.92),.273,dress,10)
    for i in range(10):bud(p,s*(.36+i*.568),-12.329,105.17-i*1.253,.183)
    p.stack([[(0,-12.57,105.77),(s*6.042,-12.57,92.78),(s*6.042,-12.57,92.52),(0,-12.57,105.52)],[(0,1.32,105.77),(s*6.042,1.32,92.78),(s*6.042,1.32,92.52),(0,1.32,105.52)]],slate)
    for x in [3.65,4.37]:
        lancet(p,s*x,-12.163,69,.42,12.67,.081,dress,metal,False)
p.stack([[(x,-9.93,87.76),(x,2.23,102.32),(x,2.23,101.64),(x,-9.93,87.29)] for x in (-16.72,16.02)],slate)
for i in range(3):
    for j in (-14,-10,-6,6,10,14):
        if abs(j)==6 and i==0:continue
        z=89.22+i*3.99;y=-9.24+i*3.331
        p.prism([(j-.648,z),(j+.648,z),(j+.648,z+1.06),(j,z+2.09),(j-.648,z+1.06)],y+1.035,2.07,oak)
        lancet(p,j,y-.112,z+.031,.67,1.29,.078,dress,backs[1],False)
        for s in (-1,1):p.bar((j+s*.792,y-.203,z+1.046),(j,y-.203,z+2.27),.092,metal)
p.lathe(0,1.9,[(101,1.02),(105.3,1.09),(105.67,1.384),(106.19,1.072),(113.93,.097)],slate,12)
bud(p,0,1.9,113.91,.26,brass)
fin(p,0,-12.237,105.2,2.598)
for z in [64.44,68.19,83.61]:
    p.box(0,-12.251,z,10.687,.841,.397,dress)
    p.box(0,-12.364,z+.339,10.59,.92,.15,dress)
for z,r,h,mat in [(50.21,2.72,12.443,oak),(69,2.512,13.79,deep)]:
    lancet(p,0,-12.156,z,r*2,h,.413,dress,mat,False)
    for j in range(3):bead(p,0,z+h-r*sqrt(3),r+.17*j,-12.566,.089,dress,base=z)
    for s in [-1,1]:
        for i in range(2):shaft(p,s*(r+.579+.37*i),-12.391,z,z+h-r*sqrt(3),.187)
    if z<60:
        for j in range(-7,8):p.box(j*.336,-12.245,z,.287,.134,7.609,oak)
        for j in [1.1,3.86,6.998]:
            for s in [-1,1]:p.box(s*1.49,-12.336,z+j,2.252,.09,.173,metal)
    else:
        for j in range(-3,4):p.box(j*.717,-12.245,z,.056,.153,12.89-abs(j)*1.015,metal)
        for j in range(4):p.box(0,-12.42,z+j*2.05,5.17,.127,.078,brass)
        for j in range(-5,6):shaft(p,j*.432,-12.867,z-.246,z+1.29,.083)
        p.box(0,-12.851,z+1.29,5.382,.52,.209,dress)
z=89.04
p.bar((0,-11.89,z),(0,-12.3,z),4.18,metal,96)
for r,t,y,m in [(4.26,.371,-12.11,dress),(4.47,.083,-12.409,dress),(3.976,.08,-12.456,brass),(2.956,.073,-12.439,brass),(2.614,.058,-12.447,brass),(.656,.078,-12.528,brass)]:p.hoop(0,y,z,r,t,m,96,8)
for i in range(12):
    a=i*tau/12
    for t in [-.035,.035]:
        p.bar((3.12*sin(a+t),-12.524,z+3.12*cos(a+t)),(3.824*sin(a+t),-12.524,z+3.824*cos(a+t)),.051,brass,8)
for i in range(60):
    a=i*tau/60;ri=3.141 if i%5==0 else 3.61
    p.bar((ri*sin(a),-12.49,z+ri*cos(a)),(3.852*sin(a),-12.49,z+3.852*cos(a)),.099 if i%5==0 else .038,brass,8)
    if not i%5:
        p.hoop(2.041*sin(a),-12.441,z+2.041*cos(a),.517,.038,brass,22,6)
        p.bar((.648*sin(a),-12.506,z+.648*cos(a)),(1.532*sin(a),-12.506,z+1.532*cos(a)),.043,brass)
for a,r,y in [(-.965,2.914,-12.679),(1.068,3.81,-12.901)]:
    p.bar((-.65*sin(a),y,z-.65*cos(a)),(r*sin(a),y,z+r*cos(a)),.174,brass,10,.043)
p.bar((0,-12.31,z),(0,-13.051,z),.308,brass,24)
p.bar((0,-11.92,96.49),(0,-12.16,96.49),1.867,deep,48)
p.hoop(0,-12.31,96.49,1.884,.172,dress)
rosette(p,0,-12.41,96.49,1.677,6)
finish(p,'West front | clock and sound opening',frame,key,.012)
for name,z,n in [('Clock.Cloister',50.1,10),('Quad.Gallery',50,8),('Durham.Cloister',49,10),('ViaductCourt',49.85,10)]:
    for ob in list(S.objects):
        if ob.type!='MESH' or not ob.name.startswith(name) or ob.hide_render:continue
        p=Part();L=ob.dimensions.x-.28
        count=(3 if L<13 else (8 if L<30 else n))
        for i in range(count+1):
            for y in ([0] if name=='Quad.Gallery' else [-1.43,1.43]):
                for s in [-1,1]:shaft(p,(i/count-.5)*L,y+s*.312,z+.208,z+2.518,.101)
        for y in ([-.392,.392] if name=='Quad.Gallery' else [-1.871,1.871]):
            p.bar((-L/2,y,z+3.035),(L/2,y,z+3.035),.103,metal,9)
        finish(p,'Responds | '+ob.name,ob.matrix_world.copy(),name)
camera('Dial',(-111,-24,87),(-79,-16,86.5),36)
camera('Court',(-188,-37,74),(-77,-16,79),30)
camera('Inside',(-9,-18,59),(-16,-29,58),28)
camera('Books',(49,207,86),(24,119,68),52)
camera('Ward',(-129,113,91),(-39,136,59),38)
# Sky return within the enclosed quadrangle. Match the daylight key, go dark at night.
light=D.lights.new('Quad | soft sky return','AREA');light.shape='DISK';light.size=22;light.color=(.78,.862,1)
ob=obj('Quad | soft sky return',light,group('Court lighting'),tr(-9.7,-16.73,83))
for f,w in [(1,970),(180,9570),(300,1160),(420,125),(540,7160)]:
    light.energy=w;light.keyframe_insert('energy',frame=f)
for o in S.objects:
    if o.type=='MESH' and o.name.startswith('Quad.Oriel') and not o.hide_render:
        p=Part()
        for j in range(8):
            p.x=rz(j*tau/8+pi/8)
            for z in (68,73,78):lancet(p,0,-2.04,z,.805,3.097,.097,dress,backs[j%3])
            fin(p,.754,-1.94,82.981,1.41)
        p.x=tr()
        for z in [67.416,72.461,77.44,82.43]:
            p.lathe(0,0,[(z,1.942),(z+.113,2.263),(z+.31,2.278),(z+.479,2.033)],dress,8)
        finish(p,'Oriel | '+o.name,o.matrix_world.copy(),'Quad.Oriel')

