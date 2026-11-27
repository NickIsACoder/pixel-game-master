"""Read-only Cocos asset and build-output shape audit. Not an engine compiler."""
import argparse,json,os
from pathlib import Path

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def audit(root):
    root=Path(root).resolve();assets=root/'assets'
    if not assets.is_dir(): raise ValueError('assets directory missing')
    errors=[];warnings=[];uuids={};count=0
    for base,dirs,files in os.walk(assets,followlinks=False):
        dirs[:]=sorted(d for d in dirs if not (Path(base)/d).is_symlink())
        for name in sorted(files):
            p=Path(base)/name
            if p.is_symlink(): continue
            rel=p.relative_to(root).as_posix();count+=1
            if p.suffix=='.meta':
                try:
                    d=read(p);u=d.get('uuid')
                    if not isinstance(u,str) or not u: errors.append({'path':rel,'issue':'missing meta uuid'})
                    elif u in uuids:errors.append({'path':rel,'issue':'duplicate uuid','other':uuids[u]})
                    else:uuids[u]=rel
                except (ValueError,AttributeError,OSError): errors.append({'path':rel,'issue':'invalid meta JSON'})
            elif p.suffix in ('.ts','.js','.png','.jpg','.jpeg','.webp','.prefab','.scene','.json','.tmx','.wav','.mp3'):
                if not p.with_name(name+'.meta').is_file():warnings.append({'path':rel,'issue':'missing meta (may not yet be imported)'})
            if p.suffix in ('.scene','.prefab'):
                try:
                    d=read(p)
                    if not isinstance(d,list) or not d: raise ValueError('expected serialized object array')
                    stack=[d]
                    while stack:
                        v=stack.pop()
                        if isinstance(v,list):stack.extend(v)
                        elif isinstance(v,dict):
                            if '__id__' in v and (type(v['__id__']) is not int or not 0<=v['__id__']<len(d)):
                                errors.append({'path':rel,'issue':'invalid internal object reference','value':v['__id__']})
                            stack.extend(v.values())
                except (ValueError,OSError,RecursionError):errors.append({'path':rel,'issue':'invalid scene/prefab JSON'})
    return {'type':'static_asset_audit','files':count,'meta_uuids':len(uuids),'errors':errors,'warnings':warnings,'passed':not errors,'engine_verified':False}

def build_shape(root,target):
    root=Path(root).resolve()
    required={'web':['index.html'],'wechat':['game.js','game.json'],'douyin':['game.js','game.json']}[target]
    missing=[f for f in required if not (root/f).is_file() or (root/f).stat().st_size==0]
    invalid=[]
    if target!='web' and 'game.json' not in missing:
        try:
            if not isinstance(read(root/'game.json'),dict):raise ValueError()
        except (ValueError,OSError):invalid.append('game.json')
    return {'type':'build_shape_only','target':target,'required':required,'missing':missing,'invalid':invalid,'passed':not missing and not invalid,'engine_verified':False,'platform_verified':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('audit');a.add_argument('project');a.add_argument('output',type=Path)
    b=s.add_parser('build');b.add_argument('directory');b.add_argument('output',type=Path);b.add_argument('--target',choices=['web','wechat','douyin'],required=True)
    args=p.parse_args();r=audit(args.project) if args.cmd=='audit' else build_shape(args.directory,args.target)
    with args.output.open('x',encoding='utf8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    return 0 if r['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
