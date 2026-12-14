# Crossing and towers. The plan and D section are R10. Replace the stock window kit on all elevations.
ranges={'Durham.Nave':(320,30.2,49,77,8,14,2,1),'Durham.Clerestory':(296,14,75,84.3,9.5,12,1,0),'Durham.Transept':(190,22.2,49,81,10,8,2,2),'Ravine.Link':(180,22,48.95,66,8,8,2,1),'Viaduct.Gate':(166,14.68,47.9,74,11.6,6,2,2),'EntranceHall':(hypot(41,58),11.9,50,66.3,10,4,1,0)}
forts={'Viaduct.Turret.1031':(5.15,39,81.7,18.6),'Viaduct.Turret.1200':(5.15,39,81.7,18.6),'Gate.Stair.1031':(3.47,44,85,20),'Gate.Stair.1200':(3.47,44,85,20)}
owners=list(ranges)+list(forts)+['Central.Crossing','BellTower.1073','BellTower.1157','Astronomy.Keep','Viaduct.Portal']
for key in owners:reface(key)
fenestrate(owners)
for key,(size,*args) in ranges.items():builtwing(key,size*.2926,*args)
for key,spec in forts.items():rounddress(key,*spec)
towerbay('Central.Crossing',16.85,16.85,102,33)
for k in ['1073','1157']:towerbay('BellTower.'+k,13.25,13.25,96,29)
key='Astronomy.Keep';m=O[key].matrix_world.copy()
p=Part()
# Stepped rose moulding and paired cusps, bronze wheel, individually cut stones.
for i in range(48):
    a=(i+.016)*tau/48;b=(i+.984)*tau/48
    p.prism([(r*cos(t),136.84+r*sin(t)) for r,t in [(4.27,a),(4.27,b),(4.92,b),(4.92,a)]],-8.708,.497,dress)
for r,t,y in [(4.832,.092,-8.99),(4.36,.119,-9.017),(3.71,.046,-8.986),(1.40,.082,-8.981)]:p.hoop(0,y,136.84,r,t,metal if r==3.71 else dress,90,10)
for i in range(12):
    a=(i+.5)*pi/6
    p.hoop(2.181*cos(a),-8.971,136.84+2.181*sin(a),.478,.049,brass,24,6)
    p.bar((1.43*cos(a),-8.998,136.84+1.43*sin(a)),(3.45*cos(a),-8.998,136.84+3.45*sin(a)),.043,brass,9)
rosette(p,0,-9.02,136.84,1.237,8)
for sign in [-1,1]:
    for i in range(12):
        x=sign*(8.51-i*.67);hi=129.61+i*1.83
        p.bar((x,-8.95,hi-.161),(x,-8.95,hi+.161),.365,dress,9)
    for y in [-8,-.39]:
        shaft(p,sign*8.137,y,75.14,124.89,.188)
    p.bar((sign*8.313,-8.29,75.06),(sign*8.313,-8.29,123.9),.129,metal,10)
    for j in range(16):
        z=76+3*j;p.box(sign*8.12,-8.168,z,.695,.586,.143,dress)
for k in [122.16,122.5,128.62,128.96]:
    p.box(0,-8.686,k,17.711,1.14,.205,dress,.986)
for j in range(16):
    x=(j-7.5)*1.058
    p.box(x,-8.63,121.43,.416,.55,.702,dress,1.389)
    p.box(x,-8.481,121.04,.31,.495,.42,ash,1.34)
    lancet(p,x,-9.083,123.02,.642,4.804,.084,dress,ash,False)
    shaft(p,x-.46,-9.069,122.826,127.92,.087)
# D-shaped apse: respond to the round wall and leave the satellite turrets clear.
for j in range(13):
    a=pi*(j+.5)/13;p.x=rz(a+pi/2)
    if 1<j<6:continue
    for i in range(11):
        z=76.4+i*4.11
        if j==6:continue
        lancet(p,0,-8.319,z,.64,1.944,.091,dress,backs[i%3])
    for z in [82,99.8,119.91]:
        p.box(0,-8.248,z,2.079,.286,.135,dress)
# Timber and brass gallery, three mouldings per stone opening.
for i in range(12):
    a=i*pi/6;p.x=tr(5.65,5.6)@rz(a)@tr(0,-5.49)
    for x in [-1.45,1.45]:
        shaft(p,x,-.167,134.33,138.261,.142)
        p.lathe(x,-.185,[(135.59,.18),(135.64,.207),(135.7,.164)],brass,12)
    arch(p,0,137.84,1.216,-.242,.35,.106,base=134.342,n=14,sep=.011)
    bead(p,0,137.84,1.224,-.455,.056,base=134.355)
    p.bar((-1.516,-.49,135.55),(1.516,-.49,135.55),.078,brass,10)
    for j in range(-4,5):
        p.lathe(j*.307,-.48,[(134.27,.081),(134.51,.075),(134.59,.031),(135.23,.034),(135.337,.067),(135.52,.043)],metal,8)
    for j in range(-3,5):p.hoop((j-.5)*.307,-.48,135.29,.147,.021,brass,14,6)
    for s in [-1,1]:
        p.bar((s*1.57,-.427,139.87),(0,-.427,143.38),.091,metal,8)
    bud(p,0,-.413,143.16,.18,brass)
    p.box(0,-.449,133.87,3.195,.46,.264,dress)
    for s in [-1,1]:p.box(s*.846,-.43,133.175,.342,.684,.743,dress,1.56)
p.x=M.Identity(4)
for x,y,r,a,b in [(5.65,5.6,5.28,106.8,132.43),(8.9,9,2.26,118,160.5),(-8.2,-8,2.43,114,141.4)]:
    for z in (a+.43,b-3.4,b-.58):
        p.lathe(x,y,[(z-.133,r-.057),(z,r+.138),(z+.136,r+.138),(z+.238,r-.053)],dress,48)
    for j in range(14):
        an=j*tau/14;p.x=tr(x,y)@rz(an)
        p.box(0,-r,b-1.51,.227,.569,.848,dress,1.37)
    p.x=M.Identity(4)
finish(p,'Star gallery and rose | Observatory',m,key)

p=Part()
for sign in [-1,1]:
    p.x=rz(sign*pi/2)
    for k in range(7):
        x=-7.18+k*1.19
        p.box(x,-8.81,124.04,.497,1.015,1.946,dress,1.365)
    for z in [125.98,128.73]:p.box(-3.976,-9.047,z,8.58,.488,.164,dress)
    for j in range(3):
        x=sign*(j*1.25-2.43)
        lancet(p,x,-8.295,116.36,.76,3.668,.094,dress,backs[1])
# Extant thickened gable returns and paired lancets beneath the upper finial.
p.x=M.Identity(4)
for s in [-1,1]:
    lancet(p,s*.517,-8.655,143.13,.597,3.61,.106,dress,deep)
    p.bar((s*8.73,-8.796,128.664),(s*.11,-8.796,152.979),.124,metal,10)
finish(p,'Observatory | apse return',m,key)

