"""Offline Maker routing, external asset contract and non-overwriting staging. No MCP or network."""
import argparse, hashlib, json, re, shutil, sys, tempfile, wave
from pathlib import Path, PurePosixPath
from PIL import Image

KINDS={'character':'sprites','tileset':'sprites','building':'image','prop':'image','ui':'image','icon':'image','effect':'sprites','background':'image','audio':'audio'}
NAME=re.compile(r'[a-z0-9][a-z0-9_.-]*\Z')
MAX_PIXELS=4096*4096

def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def dump(p,obj):
    with Path(p).open('x',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def route(path):
    p=Path(path).resolve()
    if not p.is_dir(): raise ValueError('project directory missing')
    for root in (p,*p.parents):
        maker=(root/'.maker-mcp/config.json').is_file()
        cocos=(root/'assets').is_dir() and (root/'settings').is_dir() and (root/'package.json').is_file()
        if maker or cocos:
            return {'engine':'ambiguous' if maker and cocos else 'maker' if maker else 'cocos_candidate','root':str(root),'maker_config_present':maker,'maker_project_json_present':(root/'.project/project.json').is_file(),'note':'Verify official status/engine version before modifying. No credentials read.'}
    return {'engine':'unknown','root':str(p),'note':'No confirmed project marker; do not initialize or guess engine.'}
def safe_path(root,rel):
    if not isinstance(rel,str) or '\\' in rel or ':' in rel or rel.startswith('/') or any(x in ('','.','..') for x in rel.split('/')): raise ValueError('unsafe relative path')
    p=root.joinpath(*PurePosixPath(rel).parts)
    for part in [p,*p.parents]:
        if part==root: break
        if part.is_symlink(): raise ValueError('symlink forbidden')
    if not p.resolve().is_relative_to(root): raise ValueError('path escapes root')
    return p

def ints(v,n,lo=1,hi=4096): return isinstance(v,list) and len(v)==n and all(type(i) is int and lo<=i<=hi for i in v)
def check_entry(root,a,profile):
    errors=[]; warnings=[]; info={}
    def require(ok,msg):
        if not ok: errors.append(msg)
    aid=a.get('id',''); kind=a.get('kind'); rel=a.get('file','')
    require(isinstance(aid,str) and bool(NAME.fullmatch(aid)) and aid not in ('.','..'),'invalid id')
    require(kind in KINDS,'unknown kind')
    require(isinstance(a.get('source'),str) and bool(a['source'].strip()),'source missing')
    require(isinstance(a.get('license'),str) and a['license'].strip().lower() not in ('','unknown','pending','unverified'),'license declaration missing')
    require(a.get('review')=='approved','visual/license review not approved')
    p=safe_path(root,rel)
    if not p.is_file(): raise ValueError('file missing')
    require(p.stat().st_size<=profile.get('max_file_bytes',16*1024*1024),'file size budget exceeded')
    require(p.stem==aid,'filename stem must equal asset id')
    info['sha256']=digest(p); info['bytes']=p.stat().st_size
    if kind=='audio':
        require(p.suffix=='.wav','offline audio validator accepts WAV only')
        if p.suffix=='.wav':
            with wave.open(str(p),'rb') as w:
                rate,ch,sw,n=w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes()
                require(rate in (44100,48000) and ch in (1,2) and sw==2 and n>0,'expected nonempty PCM16 WAV 44.1/48kHz mono/stereo')
                require(len(w.readframes(n))==n*ch*sw,'truncated WAV')
                info.update(sample_rate=rate,channels=ch,seconds=n/rate)
                if 'loop_samples' in a:
                    lp=a['loop_samples']; require(ints(lp,2,0,n) and lp[0]<lp[1],'invalid loop sample range')
        return errors,warnings,info
    require(p.suffix=='.png','PNG required')
    with Image.open(p) as src:
        require(src.format=='PNG','not actual PNG'); require(getattr(src,'n_frames',1)==1,'animated PNG not allowed')
        w,h=src.size; require(w*h<=MAX_PIXELS and max(w,h)<=profile.get('max_texture_px',2048),'texture budget exceeded')
        if w*h>MAX_PIXELS: return errors,warnings,info
        require(ints(a.get('size'),2) and a['size']==[w,h],'declared size mismatch')
        alpha_present='A' in src.getbands() or 'transparency' in src.info
        im=src.convert('RGBA'); im.load()
    alpha=im.getchannel('A'); mn,mx=alpha.getextrema(); info.update(size=[w,h],alpha_min=mn,alpha_max=mx)
    require(mx>0,'blank image')
    if kind not in ('background','tileset'):
        require(alpha_present and mn==0,'transparent background required')
    if not a.get('allow_partial_alpha',False): require(sum(alpha.histogram()[1:255])==0,'partial alpha not allowed')
    palette=profile.get('palette',[])
    if palette and a.get('palette_lock',True):
        allowed={tuple(bytes.fromhex(c.removeprefix('#'))) for c in palette}
        extra={px[:3] for px in im.getdata() if px[3] and px[:3] not in allowed}
        require(not extra,f'{len(extra)} colors outside locked palette')
    if kind in ('character','effect','tileset'):
        grid=a.get('grid',{}); cell=grid.get('cell'); cols=grid.get('cols'); rows=grid.get('rows'); margin=grid.get('margin',0); gap=grid.get('spacing',0)
        valid=ints(cell,2) and all(type(v) is int and 1<=v<=256 for v in (cols,rows)) and all(type(v) is int and 0<=v<=64 for v in (margin,gap))
        require(valid,'invalid grid')
        if valid:
            cw,ch=cell; match=(2*margin+cols*cw+(cols-1)*gap,2*margin+rows*ch+(rows-1)*gap)==(w,h); require(match,'grid dimensions mismatch')
            if kind=='tileset': require(cell==profile.get('tile_size'),'tileset cell differs from project tile size')
            if kind=='character':
                require(cell==profile.get('character_frame'),'character frame differs from project contract')
                dirs=a.get('directions'); require(dirs==profile.get('directions') and rows==len(profile['directions']),'direction row order mismatch')
                require(type(a.get('fps')) is int and 1<=a['fps']<=60,'invalid fps')
                require(isinstance(a.get('action'),str) and bool(a['action']),'action missing')
                require(ints(a.get('pivot'),2,0) and 0<=a['pivot'][0]<cw and 0<=a['pivot'][1]<ch,'pivot must be top-left pixel coordinate within cell')
            if match:
                covered=Image.new('1',(w,h)); empty=[]; edge=[]
                for y in range(rows):
                    for x in range(cols):
                        l=margin+x*(cw+gap); t=margin+y*(ch+gap); box=(l,t,l+cw,t+ch); covered.paste(1,box); bb=alpha.crop(box).getbbox()
                        if bb is None: empty.append([x,y])
                        elif bb[0]==0 or bb[1]==0 or bb[2]==cw or bb[3]==ch: edge.append([x,y])
                if kind!='tileset':
                    require(not empty,'empty animation cell'); require(not edge or a.get('allow_edge_touch') is True,'animation cell touches boundary; inspect clipping')
                if margin or gap: require(not any(v and not c for v,c in zip(alpha.getdata(),covered.getdata())),'visible pixels in sheet gutter')
                info.update(empty_cells=empty,edge_cells=edge)
    if kind in ('building','prop'):
        require(ints(a.get('footprint'),2),'footprint required'); require(ints(a.get('pivot'),2,0) and a['pivot'][0]<w and a['pivot'][1]<h,'invalid pivot')
    if kind=='ui' and 'insets' in a:
        ins=a['insets']; require(ints(ins,4,0) and ins[0]+ins[2]<w and ins[1]+ins[3]<h,'invalid nine-slice L,T,R,B')
    warnings.append('Semantic style, stray fragments, motion, seams, license and engine import require human/runtime review.')
    return errors,warnings,info

def audit(root,manifest):
    root=Path(root).resolve(); m=load(manifest); profile=m['profile']; entries=m['assets']
    if not root.is_dir() or not isinstance(entries,list) or not entries: raise ValueError('nonempty assets manifest required')
    if not ints(profile.get('tile_size'),2) or not ints(profile.get('character_frame'),2) or sorted(profile.get('directions',[]))!=['down','left','right','up']: raise ValueError('invalid profile')
    if not isinstance(profile.get('palette',[]),list) or any(not isinstance(c,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',c) for c in profile.get('palette',[])): raise ValueError('invalid palette')
    results=[]; ids=set(); files=set()
    for a in entries:
        aid=a.get('id'); rel=a.get('file')
        try:
            e,w,i=check_entry(root,a,profile)
            if aid in ids or rel in files: e.append('duplicate id or file')
            ids.add(aid); files.add(rel)
        except Exception as exc: e,w,i=[str(exc)],[],{}
        results.append({'id':aid,'file':rel,'kind':a.get('kind'),'errors':e,'warnings':w,**i})
    return {'passed':all(not a['errors'] for a in results),'assets':results,'scope':'offline structural QA, not engine validation or license verification'}

def stage(root,manifest,out):
    root=Path(root).resolve(); out=Path(out).resolve(); report=audit(root,manifest)
    if not report['passed']: raise ValueError('asset audit failed; run audit for details')
    if out.exists() or out.is_relative_to(root): raise ValueError('use a new staging directory outside source')
    out.parent.mkdir(parents=True,exist_ok=True)
    out.mkdir()
    try:
        for a in report['assets']:
            src=safe_path(root,a['file']); dst=out/'assets'/KINDS[a['kind']]/'pgm_external'/src.name
            dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
            if digest(dst)!=a['sha256']: raise ValueError('source changed during staging')
            a['destination']=dst.relative_to(out).as_posix()
        shutil.copyfile(manifest,out/'external-manifest.json'); dump(out/'asset-report.json',report)
    except Exception:
        shutil.rmtree(out); raise
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('route'); q.add_argument('project')
    for cmd in ('audit','stage'):
        q=sub.add_parser(cmd); q.add_argument('source'); q.add_argument('manifest'); q.add_argument('output')
    a=p.parse_args()
    try:
        if a.cmd=='route': r=route(a.project)
        elif a.cmd=='audit': r=audit(a.source,a.manifest); dump(a.output,r)
        else: r=stage(a.source,a.manifest,a.output)
        print(json.dumps(r,ensure_ascii=False,indent=2)); return 0 if r.get('passed',True) else 1
    except Exception as e: print(str(e),file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
