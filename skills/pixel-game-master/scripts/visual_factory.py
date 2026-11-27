"""V5 local visual production tooling. No network or model calls."""
import argparse, hashlib, json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))


def write(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write('\n')


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def positive_pair(v):
    return isinstance(v, list) and len(v) == 2 and all(type(i) is int and i > 0 for i in v)


def validate_style(s):
    require(isinstance(s, dict), 'style must be an object')
    for k in ['projection', 'lighting', 'outline']:
        require(isinstance(s.get(k), str) and s[k].strip(), f'missing {k}')
    require(type(s.get('tileSizePx')) is int and s['tileSizePx'] > 0, 'invalid tile size')
    for k in ['characterFramePx', 'designResolution']:
        require(positive_pair(s.get(k)), f'invalid {k}')
    require(s.get('sampling') == 'nearest', 'sampling must be nearest')
    p = s.get('characterPivotNormalized')
    require(isinstance(p, list) and len(p) == 2 and all(type(x) in (int, float) and 0 <= x <= 1 for x in p), 'invalid pivot')
    require(s.get('pivotOrigin') in ('bottom-left','top-left'), 'invalid pivot origin')
    d = s.get('directions')
    require(isinstance(d,list) and d and all(isinstance(x,str) and x for x in d) and len(set(d))==len(d), 'invalid directions')
    for k in ['walkFrames','walkFps']:
        require(type(s.get(k)) is int and s[k] > 0, f'invalid {k}')
    pal=s.get('palette')
    require(isinstance(pal,list) and pal and all(isinstance(c,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',c) for c in pal), 'provide nonempty #RRGGBB palette')
    require(len(set(c.lower() for c in pal))==len(pal),'duplicate palette colors')
    return s


def lock_style(style, out):
    s=validate_style(read(style)); obj={'schema':1,'sha256':digest(s),'style':s}; write(out,obj); return obj


def load_lock(path):
    obj=read(path); s=validate_style(obj['style']); require(obj.get('schema')==1 and digest(s)==obj.get('sha256'),'style lock digest mismatch'); return obj


def verify_style(style, lock):
    return digest(validate_style(read(style)))==load_lock(lock)['sha256']


def safe_path(root, rel):
    require(isinstance(rel,str) and rel and not Path(rel).is_absolute() and '\\' not in rel and ':' not in rel and '..' not in Path(rel).parts,'invalid relative asset path')
    root=Path(root).resolve(); p=(root/rel).resolve(); require(p.is_relative_to(root),'asset path escapes root'); return p


def image_read(p):
    with Image.open(p) as im: return im.convert('RGBA')


def asset_info(p):
    im=image_read(p); colors=im.getcolors(im.width*im.height) or []
    visible={(r,g,b) for n,(r,g,b,a) in colors if a>0}
    return {'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'size':list(im.size),'visible_colors':sorted('#%02x%02x%02x'%c for c in visible),'alpha_partial_pixels':sum(n for n,(_,_,_,a) in colors if 0<a<255),'transparent_pixels':sum(n for n,(_,_,_,a) in colors if a==0),'bbox':list(im.getchannel('A').getbbox() or [])}


KINDS={'character','building','tile','ui','effect','prop','background'}


def registry(root, manifest, lock, out, previous=None):
    root=Path(root); m=read(manifest); l=load_lock(lock); s=l['style']; palette=set(c.lower() for c in s['palette'])
    require(m.get('schema')==1 and isinstance(m.get('assets'),list) and m['assets'],'invalid or empty manifest')
    ids=set(); paths=set(); records=[]
    old={}
    if previous:
        prev=read(previous); require(prev.get('schema')==1 and isinstance(prev.get('assets'),list),'invalid previous registry')
        old={a['id']:a for a in prev['assets']}
    for a in m['assets']:
        ident=a['id']; rel=a['path']; kind=a['kind']; stage=a.get('stage','draft')
        require(isinstance(ident,str) and re.fullmatch(r'[a-zA-Z0-9_.-]+',ident) and ident not in ids,'invalid or duplicate id'); ids.add(ident)
        p=safe_path(root,rel); require(p not in paths,'duplicate path'); paths.add(p)
        require(kind in KINDS and stage in {'draft','candidate','approved','placeholder'},'invalid kind or stage')
        require(a.get('source') and isinstance(a['source'],str),'source provenance required')
        require(a.get('license') and isinstance(a['license'],str),'license status required')
        require(positive_pair(a.get('size')),'expected size required')
        issues=[]; warnings=[]
        rec={'id':ident,'path':rel,'kind':kind,'stage':stage,'source':a['source'],'license':a['license'],'expected_size':a['size']}
        if not p.is_file(): issues.append('missing file')
        else:
            try:
                info=asset_info(p); rec.update(info)
                if info['size']!=a['size']: issues.append('size mismatch')
                if kind=='tile' and any(x%s['tileSizePx'] for x in info['size']): issues.append('tile grid mismatch')
                if kind=='character' and info['size']!=s['characterFramePx']: issues.append('character frame mismatch')
                if not info['bbox']: issues.append('empty image')
                if a.get('transparent',kind in {'character','building','effect','prop'}) and not info['transparent_pixels']: issues.append('no transparent pixels')
                extra=sorted(set(info['visible_colors'])-palette)
                if extra and a.get('paletteStrict',True): issues.append(f'{len(extra)} colors outside palette')
                if info['alpha_partial_pixels'] and not a.get('allowPartialAlpha',False): issues.append('partial alpha')
                if kind=='character' and info['bbox'] and (0 in info['bbox'][:2] or info['bbox'][2]==info['size'][0] or info['bbox'][3]==info['size'][1]): warnings.append('frame touches edge; inspect cropping')
            except (OSError,ValueError) as e: issues.append(f'cannot inspect: {e}')
        if stage=='approved' and (not a.get('reviewedBy') or not a.get('reviewedAt') or a['license'].lower() in {'unknown','unverified','pending'}): issues.append('approval requires reviewer, date and verified license status')
        rec['issues']=issues; rec['warnings']=warnings
        prev=old.get(ident); unchanged=prev and all(prev.get(k)==rec.get(k) for k in ('sha256','path','kind','stage','source','license','expected_size','issues','warnings'))
        rec['version']=prev.get('version',1)+(not unchanged) if prev else 1
        if prev and stage=='approved' and not unchanged and prev.get('sha256')!=rec.get('sha256'): rec['issues'].append('changed approved pixels: reset to candidate and re-review')
        records.append(rec)
    obj={'schema':1,'style_sha256':l['sha256'],'assets':records,'removed_ids':sorted(set(old)-ids),'summary':{'total':len(records),'failed':sum(bool(a['issues']) for a in records),'warnings':sum(bool(a['warnings']) for a in records),'placeholders':sum(a['stage']=='placeholder' for a in records)}}
    write(out,obj); return obj


def new_dir(path):
    p=Path(path); p.mkdir(parents=True,exist_ok=False); return p


def nine_slice(source, out, borders, target):
    im=image_read(source); w,h=im.size; l,t,r,b=borders; tw,th=target
    require(all(type(n) is int and n>0 for n in borders),'all insets must be positive')
    require(l+r<w and t+b<h and l+r<tw and t+b<th,'insets leave no center')
    require(tw*th<=16_000_000,'target too large')
    p=new_dir(out); xs=[0,l,w-r,w]; ys=[0,t,h-b,h]; tx=[0,l,tw-r,tw]; ty=[0,t,th-b,th]
    canvas=Image.new('RGBA',(tw,th)); parts={}
    for j in range(3):
        for i in range(3):
            name=['top','middle','bottom'][j]+'-'+['left','center','right'][i]; box=(xs[i],ys[j],xs[i+1],ys[j+1]); patch=im.crop(box); patch.save(p/(name+'.png')); parts[name]=list(box)
            canvas.paste(patch.resize((tx[i+1]-tx[i],ty[j+1]-ty[j]),Image.Resampling.NEAREST),(tx[i],ty[j]))
    canvas.save(p/'preview.png'); im.save(p/'source.png'); meta={'sourceSize':[w,h],'previewSize':target,'insets':{'left':l,'top':t,'right':r,'bottom':b},'parts':parts,'coordinateOrigin':'top-left','cocosSpriteType':'SLICED','note':'generic metadata; configure SpriteFrame insets in actual editor'}; write(p/'nine-slice.json',meta); return meta


def visual_diff(before,after,out,threshold=0,max_ratio=0.0):
    require(0<=threshold<=255 and 0<=max_ratio<=1,'invalid diff limits')
    a,b=image_read(before),image_read(after); require(a.size==b.size,'images differ in size; compare matching viewports without rescaling')
    p=new_dir(out); w,h=a.size; diff=Image.new('RGBA',(w,h)); data=[]; changed=0
    for pa,pb in zip(a.getdata(),b.getdata()):
        # Ignore hidden RGB and compare premultiplied visible channels plus alpha.
        aa=tuple(round(v*pa[3]/255) for v in pa[:3])+(pa[3],); bb=tuple(round(v*pb[3]/255) for v in pb[:3])+(pb[3],)
        d=max(abs(x-y) for x,y in zip(aa,bb)); change=d>threshold; changed+=change
        data.append((255,60,90,255) if change else (0,0,0,0))
    diff.putdata(data); diff.save(p/'diff.png'); preview=Image.new('RGBA',(w*3,h),(40,44,50,255)); preview.alpha_composite(a,(0,0)); preview.alpha_composite(b,(w,0)); preview.alpha_composite(diff,(w*2,0)); preview.save(p/'comparison.png'); ratio=changed/(w*h)
    obj={'size':[w,h],'changed_pixels':changed,'changed_ratio':ratio,'threshold':threshold,'max_ratio':max_ratio,'passed':ratio<=max_ratio,'comparison_order':['before','after','diff']}; write(p/'diff.json',obj); return obj


def brief(lock, kind, name, out, details='', provider=None):
    require(kind in KINDS,'invalid asset kind'); l=load_lock(lock); s=l['style'];
    specs={'character':f"Single consistent identity, {s['characterFramePx']} px frame, directions {s['directions']}; anchor {s['characterPivotNormalized']} ({s['pivotOrigin']}); separate action/direction sheets; walk {s['walkFrames']} frames at {s['walkFps']} fps. No clipping, no extra elements.",'building':f"Isolated transparent building, {s['tileSizePx']} px footprint grid; define ground anchor, entrance, collision footprint and occlusion; each upgrade same orientation.",'tile':f"{s['tileSizePx']} px tiles, matching edge signatures; separate ground, roads, water, corners and transitions; no decorative overlap.",'ui':f"Target design resolution {s['designResolution']}; individual icons, panel, states and nine-slice safe margins; separate text and layout; no baked UI labels.",'effect':'Separate frames, declared duration and pivot; preserve intended disconnected particles.','prop':'One isolated object per image; ground anchor and footprint; no neighboring elements.','background':'Declare viewport, parallax and repeat rules; no baked interactive objects.'}
    routes=[]
    if provider:
        cfg=read(provider); require(isinstance(cfg.get('providers'),list),'invalid provider list')
        for q in cfg['providers']:
            if q.get('enabled') is True and kind in q.get('kinds',[]) and isinstance(q.get('id'),str): routes.append({'id':q['id'],'requiresPaidApproval':q.get('paid',True),'status':'candidate; verify live tool and authorization'})
    obj={'schema':1,'name':name,'kind':kind,'style_sha256':l['sha256'],'style':s,'requirements':specs[kind],'details':details,'provider_candidates':routes,'status':'brief only; no generation performed','qa':['inspect at native resolution and integer zoom','verify dimensions, palette, alpha, silhouette and reference match','record provenance and license; approve only after visual review']}; write(out,obj); return obj


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('lock'); q.add_argument('style');q.add_argument('out')
    q=sub.add_parser('verify');q.add_argument('style');q.add_argument('lock')
    q=sub.add_parser('registry');q.add_argument('root');q.add_argument('manifest');q.add_argument('lock');q.add_argument('out');q.add_argument('--previous')
    q=sub.add_parser('nine-slice');q.add_argument('source');q.add_argument('out');q.add_argument('--insets',type=int,nargs=4,required=True,metavar=('L','T','R','B'));q.add_argument('--target',type=int,nargs=2,required=True)
    q=sub.add_parser('diff');q.add_argument('before');q.add_argument('after');q.add_argument('out');q.add_argument('--threshold',type=int,default=0);q.add_argument('--max-ratio',type=float,default=0)
    q=sub.add_parser('brief');q.add_argument('lock');q.add_argument('kind',choices=sorted(KINDS));q.add_argument('name');q.add_argument('out');q.add_argument('--details',default='');q.add_argument('--providers')
    a=p.parse_args()
    try:
        if a.cmd=='lock': lock_style(a.style,a.out)
        elif a.cmd=='verify': return 0 if verify_style(a.style,a.lock) else 1
        elif a.cmd=='registry': return 1 if registry(a.root,a.manifest,a.lock,a.out,a.previous)['summary']['failed'] else 0
        elif a.cmd=='nine-slice': nine_slice(a.source,a.out,a.insets,a.target)
        elif a.cmd=='diff': return 0 if visual_diff(a.before,a.after,a.out,a.threshold,a.max_ratio)['passed'] else 1
        elif a.cmd=='brief': brief(a.lock,a.kind,a.name,a.out,a.details,a.providers)
        return 0
    except (ValueError, OSError, KeyError, TypeError) as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__=='__main__': sys.exit(main())
