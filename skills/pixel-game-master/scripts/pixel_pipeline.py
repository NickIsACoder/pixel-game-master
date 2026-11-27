#!/usr/bin/env python3
"""Local, non-destructive pixel asset processing. Pillow only."""
import argparse
from collections import Counter, deque
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw


def rgba(path):
    with Image.open(path) as im:
        return im.convert('RGBA')


def images(folder):
    paths = sorted(Path(folder).glob('*.png'), key=lambda p: p.name.casefold())
    if not paths:
        raise ValueError('No PNG files found (non-recursive)')
    return paths


def new_dir(path):
    p = Path(path)
    p.mkdir(parents=True, exist_ok=False)
    return p


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def color(s):
    s = s.lstrip('#')
    if len(s) != 6:
        raise ValueError('Use RGB hex colors, e.g. #ff00ff')
    return tuple(bytes.fromhex(s))


def palette_file(path):
    data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if isinstance(data, dict):
        data = data['palette']
    if not isinstance(data, list) or not data:
        raise ValueError('Palette must be a nonempty array of RGB hex colors')
    return list(dict.fromkeys(map(color, data)))


def neighbours(i, w, h, diagonal=False):
    x, y = i % w, i // w
    for dx, dy in ((-1,0),(1,0),(0,-1),(0,1),*(((-1,-1),(-1,1),(1,-1),(1,1)) if diagonal else ())):
        xx, yy = x+dx, y+dy
        if 0 <= xx < w and 0 <= yy < h:
            yield yy*w+xx


def components(im):
    w,h = im.size
    visible = bytearray(v > 0 for v in im.getchannel('A').getdata())
    groups = []
    for i in range(w*h):
        if not visible[i]: continue
        visible[i] = 0
        q = [i]
        for j in q:
            for k in neighbours(j,w,h,True):
                if visible[k]:
                    visible[k]=0; q.append(k)
        groups.append(q)
    return sorted(groups,key=len,reverse=True)


def inspect(im, small=3, pal=None):
    px = list(im.getdata()); w,h=im.size
    groups = components(im)
    b = im.getchannel('A').getbbox()
    colors = Counter(p[:3] for p in px if p[3])
    return {'size':[w,h], 'bbox':list(b) if b else None, 'opaque':sum(p[3]==255 for p in px),
            'transparent':sum(p[3]==0 for p in px), 'partial_alpha':sum(0<p[3]<255 for p in px),
            'hidden_rgb':sum(p[3]==0 and p[:3]!=(0,0,0) for p in px), 'color_count':len(colors),
            'off_palette_pixels':sum(n for c,n in colors.items() if c not in pal) if pal is not None else None,
            'edge_touch':bool(b and (b[0]==0 or b[1]==0 or b[2]==w or b[3]==h)),
            'component_count':len(groups), 'small_components':[{'pixels':len(g),'bbox':[min(i%w for i in g),min(i//w for i in g),max(i%w for i in g)+1,max(i//w for i in g)+1]} for g in groups[1:] if len(g)<=small]}


def clean(im, bg=None, tolerance=0, remove_small=0, alpha_threshold=None):
    w,h=im.size; px=list(im.getdata()); removed_bg=removed_small=0
    if bg is not None:
        # Flood only from the outside; enclosed matching colors survive.
        seen=bytearray(w*h); q=deque()
        def add(i):
            if not seen[i] and (px[i][3]==0 or max(abs(px[i][c]-bg[c]) for c in range(3))<=tolerance):
                seen[i]=1; q.append(i)
        for x in range(w): add(x); add((h-1)*w+x)
        for y in range(h): add(y*w); add(y*w+w-1)
        while q:
            i=q.popleft(); removed_bg+=px[i][3]>0; px[i]=(0,0,0,0)
            for j in neighbours(i,w,h): add(j)
    for i,p in enumerate(px):
        if alpha_threshold is not None:
            px[i]=(*p[:3],255) if p[3]>=alpha_threshold else (0,0,0,0)
        elif not p[3]: px[i]=(0,0,0,0)
    out=Image.new('RGBA',im.size); out.putdata(px)
    if remove_small:
        for g in components(out)[1:]:
            if len(g)<=remove_small:
                for i in g: px[i]=(0,0,0,0)
                removed_small+=len(g)
        out.putdata(px)
    return out,{'background_removed':removed_bg,'small_pixels_removed':removed_small}


def remap(im,pal):
    cache={}; out=[]; changes=0
    for r,g,b,a in im.getdata():
        if not a: out.append((0,0,0,0)); continue
        c=(r,g,b)
        if c not in cache: cache[c]=min(pal,key=lambda p:sum((x-y)**2 for x,y in zip(c,p)))
        new=cache[c]; changes+=new!=c; out.append((*new,a))
    result=Image.new('RGBA',im.size); result.putdata(out)
    return result,changes


def guessed_anchor(im):
    b=im.getchannel('A').getbbox()
    if b is None: raise ValueError('Empty frame; cannot infer anchor')
    return ((b[0]+b[2]-1)//2,b[3]-1)


def align(im, source, target):
    dx,dy=target[0]-source[0],target[1]-source[1]; b=im.getchannel('A').getbbox(); w,h=im.size
    if b is None: raise ValueError('Empty frame')
    if not (0<=source[0]<w and 0<=source[1]<h and 0<=target[0]<w and 0<=target[1]<h): raise ValueError('Anchor outside frame')
    if b[0]+dx<0 or b[1]+dy<0 or b[2]+dx>w or b[3]+dy>h: raise ValueError('Alignment would clip visible pixels')
    out=Image.new('RGBA',im.size); out.paste(im,(dx,dy))
    return out,[dx,dy]


def atlas(items,max_size=1024,padding=2):
    # Deterministic shelf packing; no trim, rotation, extrusion or scaling.
    placements=[]; x=y=padding; row_h=0; used_w=used_h=0
    for name,im in sorted(items,key=lambda t:(-t[1].height,-t[1].width,t[0])):
        w,h=im.size
        if w+2*padding>max_size or h+2*padding>max_size: raise ValueError(f'{name}: too large for atlas')
        if x+w+padding>max_size: x=padding; y+=row_h+padding; row_h=0
        if y+h+padding>max_size: raise ValueError('Atlas exceeds maximum size; split input into smaller batches')
        placements.append((name,im,x,y)); used_w=max(used_w,x+w+padding); used_h=max(used_h,y+h+padding)
        x+=w+padding; row_h=max(row_h,h)
    out=Image.new('RGBA',(used_w,used_h)); frames={}
    for name,im,x,y in placements:
        out.paste(im,(x,y)); w,h=im.size
        frames[name]={'frame':{'x':x,'y':y,'w':w,'h':h},'rotated':False,'trimmed':False,'spriteSourceSize':{'x':0,'y':0,'w':w,'h':h},'sourceSize':{'w':w,'h':h}}
    return out,{'frames':frames,'meta':{'image':'atlas.png','format':'RGBA8888','size':{'w':used_w,'h':used_h},'scale':'1','coordinateOrigin':'top-left','padding':padding}}


def contact(items,scale=2):
    columns=min(6,len(items)); rows=(len(items)+columns-1)//columns
    cw=max(i.width for _,i in items)*scale+12; ch=max(i.height for _,i in items)*scale+28
    out=Image.new('RGB',(cw*columns,ch*rows),'#444444'); draw=ImageDraw.Draw(out)
    for n,(name,im) in enumerate(items):
        x=(n%columns)*cw+6; y=(n//columns)*ch+6
        pic=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
        for yy in range(0,pic.height,8):
            for xx in range(0,pic.width,8):
                draw.rectangle((x+xx,y+yy,x+min(xx+7,pic.width-1),y+min(yy+7,pic.height-1)),fill='#b7b7b7' if (xx//8+yy//8)%2 else '#ededed')
        out.paste(pic,(x,y),pic); draw.text((x,y+pic.height+2),name[:max(1,cw//7-1)].encode('ascii','replace').decode(),fill='white')
    return out


def command(a):
    if a.cmd=='clean':
        paths=images(a.input) if Path(a.input).is_dir() else [Path(a.input)]
        out=new_dir(a.output); report=[]
        for p in paths:
            im=rgba(p); result,changes=clean(im,color(a.background) if a.background else None,a.tolerance,a.remove_small,a.alpha_threshold)
            result.save(out/p.name); report.append({'file':p.name,'before':inspect(im),'after':inspect(result),**changes})
        write_json(out/'report.json',report)
    elif a.cmd=='audit':
        paths=images(a.input) if Path(a.input).is_dir() else [Path(a.input)]
        pal=set(palette_file(a.palette)) if a.palette else None
        out=new_dir(a.output); items=[(p.name,rgba(p)) for p in paths]; records=[]
        for name,im in items:
            r=inspect(im,a.small,pal); flags=[]
            if r['bbox'] is None: flags.append('empty')
            if a.size and r['size']!=list(a.size): flags.append('size_mismatch')
            if r['partial_alpha']: flags.append('partial_alpha')
            if r['small_components']: flags.append('possible_stray_pixels')
            if r['off_palette_pixels']: flags.append('off_palette')
            if r['edge_touch']: flags.append('edge_touch_review')
            if r['hidden_rgb']: flags.append('hidden_rgb')
            if r['transparent']==0: flags.append('no_transparency_review')
            records.append({'file':name,**r,'flags':flags})
        write_json(out/'report.json',records)
        contact(items,a.scale).save(out/'contact.png')
        if a.strict and any(r['flags'] for r in records): return 1
    elif a.cmd=='palette':
        pal=palette_file(a.palette); paths=images(a.input) if Path(a.input).is_dir() else [Path(a.input)]
        out=new_dir(a.output); records=[]
        for p in paths:
            im=rgba(p); result,n=remap(im,pal); result.save(out/p.name); records.append({'file':p.name,'changed_pixels':n})
        write_json(out/'report.json',records)
    elif a.cmd=='align':
        paths=images(a.input); items=[(p.name,rgba(p)) for p in paths]
        if len({im.size for _,im in items})!=1: raise ValueError('All frame canvases must have the same dimensions')
        anchors=json.loads(Path(a.anchors).read_text(encoding='utf-8')) if a.anchors else None
        if anchors is not None and (not isinstance(anchors,dict) or any(name not in anchors for name,_ in items)): raise ValueError('Anchor JSON must map every filename to [x,y]')
        result=[]
        for name,im in items:
            source=anchors[name] if anchors is not None else guessed_anchor(im)
            if len(source)!=2 or any(type(v) is not int for v in source): raise ValueError('Anchor coordinates must be integer pairs')
            pic,shift=align(im,source,a.target); result.append((name,pic,{'file':name,'source':list(source),'target':list(a.target),'shift':shift}))
        out=new_dir(a.output)
        for name,pic,_ in result: pic.save(out/name)
        write_json(out/'report.json',{'anchor_mode':'explicit' if anchors is not None else 'bbox-heuristic-review-required','origin':'top-left','frames':[r for _,_,r in result]})
    elif a.cmd=='atlas':
        items=[(p.name,rgba(p)) for p in images(a.input)]
        im,manifest=atlas(items,a.max_size,a.padding); out=new_dir(a.output); im.save(out/'atlas.png'); write_json(out/'atlas.json',manifest)
    print(f'Output: {out}')
    return 0


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    def parser(name):
        s=sub.add_parser(name); s.add_argument('input'); s.add_argument('output',help='new output directory (must not exist)'); return s
    s=parser('clean'); s.add_argument('--background'); s.add_argument('--tolerance',type=int,default=0,choices=range(256),metavar='0..255'); s.add_argument('--remove-small',type=int,default=0); s.add_argument('--alpha-threshold',type=int,choices=range(1,256),metavar='1..255')
    s=parser('audit'); s.add_argument('--size',type=int,nargs=2); s.add_argument('--small',type=int,default=3); s.add_argument('--palette'); s.add_argument('--scale',type=int,default=2); s.add_argument('--strict',action='store_true')
    s=parser('palette'); s.add_argument('--palette',required=True)
    s=parser('align'); s.add_argument('--target',type=int,nargs=2,required=True); g=s.add_mutually_exclusive_group(required=True); g.add_argument('--anchors'); g.add_argument('--infer-bbox',action='store_true')
    s=parser('atlas'); s.add_argument('--max-size',type=int,default=1024); s.add_argument('--padding',type=int,default=2)
    a=p.parse_args()
    for attr in ('remove_small','small','padding'):
        if hasattr(a,attr) and getattr(a,attr)<0: p.error(f'{attr} must be nonnegative')
    if hasattr(a,'scale') and not 1<=a.scale<=8: p.error('scale must be 1..8')
    if hasattr(a,'max_size') and not 1<=a.max_size<=8192: p.error('max-size must be 1..8192')
    try: return command(a)
    except (OSError,ValueError,KeyError,TypeError) as exc: print(f'Error: {exc}',file=sys.stderr); return 2

if __name__=='__main__': sys.exit(main())
