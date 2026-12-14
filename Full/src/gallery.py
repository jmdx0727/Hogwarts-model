"""Read rendered PNGs; report dimensions and generate labeled inspection sheets only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,json,math,hashlib
root=Path(__file__).resolve().parents[1]
review=root/'review'
survey=json.loads((root/'logs/survey.json').read_text(encoding='utf8'))
rows=[r.split('|') for r in (review/'findings.txt').read_text(encoding='utf-8-sig').strip().splitlines()]
def getpic(k,dirs):
    for d in dirs.split():
        p=root/'shots'/d
        for f in (p/('plate_'+k+'.png'),p/(k+'.png')):
            if f.exists():return f
    raise FileNotFoundError((k,dirs))
def sheet(name,choices,n,w):
    size=round(w*9/16);h=size+37;im=Image.new('RGB',(n*w,h*math.ceil(len(choices)/n)),(17,23,29));g=ImageDraw.Draw(im)
    try:font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
    except OSError:font=ImageFont.load_default()
    for i,(title,f) in enumerate(choices):
        x,y=(i%n)*w,(i//n)*h
        with Image.open(f) as raw:
            src=raw.convert('RGB');src.thumbnail((w-3,size),Image.Resampling.LANCZOS)
            im.paste(src,(x+(w-src.width)//2,y+36))
        g.text((x+12,y+5),title,fill=(228,203,166),font=font)
    im.save(review/(name+'.jpg'),quality=94,subsampling=0)
audit=[['ID','项目','进度','影片参照与比例','几何、窗户、屋顶、石雕及材质','可见风险与接地','独立网格数','缺UV','非有限或零总UV面积','估计像素每米','远景','中景','近景']]
md=['# 逐栋复核','', '先检查远景遮挡、中景比例与地形交接，再检查近景材质。状态“渲染验证”只表明已检查这组图，仍保留缺陷。所有条目均未通过最终美术验收。','', '阶段词表依次为未重建、基础建模、精细建模、材质完成、渲染验证、美术验收通过。','', '像素密度是每个网格外接图像的最大宽度乘 UV 面积与局部表面积比值的平方根，再按世界矩阵体积比的立方根粗调，取实例中位数。瓦片平铺、节点缩放、三平面映射与实例非均匀缩放会使这个估数偏高或偏低。仅用于排查相对异常。没有逐三角形检查重叠和拉伸，没有把顶点坐标投影当成摄影实测。','', '石墙复用 R10 石材、粗糙度和天气痕迹。檐口和切石使用倒角或实体压顶。窗、瓦、磨损和湿气分布未逐栋独立雕刻。','']
for j in range(0,len(rows),7):
    ls=[];name='Survey-'+str(j//7+1);md+=['## [巡检图 '+str(j//7+1)+']('+name+'.jpg)','', '|建筑|状态|实拍记录|仍需处理|图像|','|---|---|---|---|---|']
    for k,ref,done,issue in rows[j:j+7]:
        a=survey[k];cn=a['label'];files=[];urls=[]
        for s,l in zip('FMN','远中近'):
            f=getpic(k+s,'B15 A15');files.append(str(f.relative_to(root).as_posix()))
            urls.append('['+l+'](../'+files[-1]+')');ls.append((cn+'   /   '+l+'景   '+f.parent.name,f))
        state='基础建模' if k in ('Pitch','Lodge','Train') else '精细建模' if k in ('Stepside','Hothouse','Link','Ravine','Front','Hospital','West','Turrets') else '渲染验证'
        audit.append([k,cn,state,ref,done,issue,a['meshCount'],len(a['noUV']),len(a['bad']),a['estimatedMedianPxM'],*files])
        md.append('|'+cn+'|'+state+'|'+done+'|'+issue+'|'+' · '.join(urls)+'|')
    md.append('');sheet(name,ls,3,575)
with (review/'Inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(audit)
(review/'Inventory.md').write_text('\n'.join(md),encoding='utf8')
for n,ks in enumerate(['Astro Cross Lake','Dial Inside Court','Timber Pier Owl','Gorge Backbank Steps','CloisterN StoneM LodgeM','Day Dusk Winter'],11):
    try:tiles=[('R'+str(n)+s+'    '+k,getpic(k,s+str(n))) for k in ks.split() for s in 'AB']
    except FileNotFoundError:continue
    sheet('R'+str(n),tiles,2,880)

if (root/'shots/B16/plate_Lake.png').exists():
    pairs=[]
    for key in ['Lake','Astro','Cross','Gate','Roofwalk']:
        take='D16'
        p,q=(json.loads((root/'shots'/d/'cameras.json').read_text(encoding='utf8'))[key] for d in ('start',take))
        delta=max(abs(i-j) for a,b in zip(p['matrix'],q['matrix']) for i,j in zip(a,b))
        assert delta<.00003 and p['lens']==q['lens']
        for stage,dir0 in [('R10','start'),('R16',take)]:
            pairs.append((stage+'     '+key+'   /   '+str(round(p['lens'],1))+' mm',getpic(key,dir0)))
    sheet('R10-R16',pairs,2,905)
if (root/'shots/Final/Winter.png').exists():
    sheet('Exposures',[(k,getpic(k,'Final')) for k in 'Day High Water Rear Left Right Dawn Dusk Night Winter'.split()],2,962)
if (root/'shots/Details/plate_PitchN.png').exists():
    for j in range(0,len(rows),8):
        sheet('Details-'+str(j//8+1),[(survey[k]['label']+'   /   R16',getpic(k+'N','Details')) for k,*_ in rows[j:j+8]],2,797)

if (root/'shots/C16/plate_Day.png').exists():
    sheet('Shoreline',[(k+'    /    '+d,getpic(k,d)) for k in ['Day','High','Water'] for d in ['B16','D16']],2,881)

if (root/'shots/D16/plate_Right.png').exists():
    sheet('Fixed-R16',[(k+'    /    '+d,getpic(k,d)) for k in ['Day','Right','Steps'] for d in ['C16','D16']],2,867)

if (root/'shots/Landing4K/plate_StepsideN.png').exists():
    sheet('Landing',[(title,getpic(k,src)) for title,k,src in [('R16   /   阶道原版','StepsideN','Details'),('R16   /   修正阶道','StepsideN','Landing4K'),('转角检查','StairTurn','Landing4K'),('通道俯视','StairPlan','Landing'),('R16   /   白天','Day','Final'),('R16   /   阶道补拍','Day','Landing4K')]],2,1024)
    sheet('Highlights',[(s,getpic(k,src)) for s,k,src in [('黄昏   /   黑湖','Dusk','Final'),('冬季   /   雪线','Winter','Final'),('天文塔   /   观测廊','ObservatoryN','Details'),('钟楼   /   西正面','ClockfaceN','Details'),('峡谷   /   木桥','TrestleN','Details'),('船屋   /   阶道转角','StairTurn','Landing4K')]],2,695)

