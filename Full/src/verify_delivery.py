"""Inspect final PNG integrity, optics records, git baseline and frame data without Blender."""
from pathlib import Path
from PIL import Image
import numpy as np, json, subprocess, hashlib, struct
B=Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=B.parent).decode().strip()
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
    return h.hexdigest()
origin='GreatHall_ArtMaster_R10.blend'
backup=git('rev-parse','backup/R10-before-full:'+origin);assert backup==git('hash-object',origin)
assert len(list((B/'masters').glob('Hogwarts_Full_ArtMaster_R??.blend')))==6
logs=(B/'logs/Final.log').read_text(encoding='utf8',errors='replace')
assert 'NVIDIA GeForce RTX 4060 Laptop GPU' in logs and 'OPTIX' in logs and 'Blender quit' in logs
assert not any(k in logs for k in ['Traceback','CUDA error','Out of memory'])
summary={'backupBlob':backup,'renders':{},'masterSHA256':{},'counts':{},'control':{},'comparisons':{},'gpu':logs.splitlines()[0].split('read ')[-1]}
for d in sorted((B/'shots').iterdir()):
    if d.is_dir():summary['counts'][d.name]=len(list(d.glob('*.png')))
for m in sorted((B/'masters').glob('Hogwarts*.blend')):summary['masterSHA256'][m.name]=digest(m)
for name,res,count,target in [('Final',(3840,2160),10,32),('Details',(1920,1080),28,20)]:
    path=B/'shots'/name
    pics=list(path.glob('*.png'));assert len(pics)==count
    meta=json.loads((path/'cameras.json').read_text());assert len(meta)==count
    for p in sorted(pics):
        k=p.stem.removeprefix('plate_');v=meta[k]
        assert v['samples']==target and (v['w'],v['h'])==res and v['device']=='OPTIX'
        assert p.name in logs
        with p.open('rb') as fh:header=fh.read(26)
        assert header[24]==16 and header[25]==2
        with Image.open(p) as im:im.verify()
        with Image.open(p) as im:
            assert im.size==res;im.thumbnail((768,432));a=np.array(im.convert('RGB'),float)
        y=a@np.array([.2126,.7152,.0722]);assert y.std()>2.0
        summary['renders'][k]=dict(path=p.relative_to(B).as_posix(),sha256=digest(p),width=res[0],height=res[1],sampleLimit=target,frame=v['frame'],p01_50_99=np.percentile(y,[1,50,99]).round(1).tolist(),pctYbelow6=round(float(np.mean(y<6)*100),2),pctYabove249=round(float(np.mean(y>249)*100),2))
extra=B/'shots/Landing4K'
extra_log=(B/'logs/Landing4K.log').read_text(encoding='utf8',errors='replace')
extra_meta=json.loads((extra/'cameras.json').read_text())
summary['landing']={}
assert 'Blender quit' in extra_log and 'NVIDIA GeForce RTX 4060 Laptop GPU' in extra_log and 'CUDA' in extra_log
for k in ['StepsideN','StairTurn','Day']:
    path=extra/('plate_'+k+'.png')
    with Image.open(path) as im:
        assert im.size==(3840,2160);im.verify()
    with path.open('rb') as fd:assert fd.read(25)[24]==16
    assert path.name in extra_log and extra_meta[k]['samples']==32
    source='Details' if k=='StepsideN' else 'Final' if k=='Day' else 'Landing'
    q=json.loads((B/'shots'/source/'cameras.json').read_text())[k]
    assert q['lens']==extra_meta[k]['lens'] and np.allclose(q['matrix'],extra_meta[k]['matrix'])
    summary['landing'][k]=dict(file=str(path.relative_to(B)),sha256=digest(path),compared=source)
assert not json.loads((B/'logs/clearance.json').read_text())['after']
for k in ['Lake','Cross','Astro','Gate','Roofwalk']:
    a,c=(json.loads((B/'shots'/s/'cameras.json').read_text())[k] for s in ('start','D16'))
    err=float(np.max(np.abs(np.array(a['matrix'])-np.array(c['matrix']))))
    assert a['lens']==c['lens'] and err<.00003
    summary['control'][k]=dict(lens=a['lens'],maxMatrixDelta=err)
for n in range(11,17):
    first,last=[json.loads((B/f'shots/{prefix}{n}/cameras.json').read_text()) for prefix in ('AB' if n<16 else 'CD')]
    summary['comparisons'][str(n)+(' AB' if n<16 else ' CD')]=[k for k in first if k in last and first[k]['lens']==last[k]['lens'] and np.allclose(first[k]['matrix'],last[k]['matrix'])]
    assert len(list(summary['comparisons'].values())[-1])>0
summary['photoCount']=sum(summary['counts'].values())
(B/'logs/validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print('Verified 3 supplemental UHD plates plus',count,'details and 10 UHD panoramas, total PNG count',summary['photoCount'])
print('Same-lens controls',summary['comparisons'])
print('Median display levels',[(k,v['p01_50_99'][1])for k,v in summary['renders'].items()][:10])
