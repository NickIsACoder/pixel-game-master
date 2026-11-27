"""Read-only project analysis, dependency plans, solvable levels, evidence gates and development records."""
import argparse, collections, hashlib, json, math, random, re, sys
from pathlib import Path

SKIP={'.git','node_modules','library','temp','build','dist','.agents','.idea','__pycache__','local','logs'}
ID=re.compile(r'^[a-z][a-z0-9_-]{0,63}$')

def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,data):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
    return data

def scan(root):
    root=Path(root).resolve()
    if not root.is_dir(): raise ValueError('project directory required')
    counts=collections.Counter(); sizes=collections.Counter(); largest=[]; warnings=[]; metas=0; missing_meta=[]; files=0; incomplete=False
    for p in walk(root):
        if files>=100000: incomplete=True;break
        files+=1; ext=p.suffix.lower() or '(none)';size=p.stat().st_size
        counts[ext]+=1;sizes[ext]+=size
        if p.is_relative_to(root/'assets') and ext in {'.png','.jpg','.jpeg','.webp','.mp3','.wav','.ogg','.json','.tmx','.tsx','.prefab','.scene'}: largest.append((size,p.relative_to(root).as_posix()))
        if ext=='.meta': metas+=1
        if p.is_relative_to(root/'assets') and ext in {'.ts','.png','.jpg','.prefab','.scene','.tmx','.mp3','.wav'} and not Path(str(p)+'.meta').is_file(): missing_meta.append(p.relative_to(root).as_posix())
    markers={k:(root/k).exists() for k in ['assets','settings','package.json','tsconfig.json','art-style.json','game-design.md']}
    creator=None
    if (root/'package.json').is_file() and not (root/'package.json').is_symlink():
        try:
            pkg=read(root/'package.json'); c=pkg.get('creator');creator=c.get('version') if isinstance(c,dict) else None
        except (ValueError,AttributeError,OSError): warnings.append('package.json unreadable or invalid')
    if not markers['art-style.json']: warnings.append('art-style.json not found; confirm art rules before production')
    if missing_meta: warnings.append('some assets have no .meta; may be unimported, not necessarily broken')
    if incomplete: warnings.append('scan capped at 100000 files')
    return {'schema':1,'project':root.name,'creator_version_declared':creator,'markers':markers,'file_count':files,'extensions':dict(sorted(counts.items())), 'bytes_by_extension':dict(sorted(sizes.items())),'largest_assets':[{'path':p,'bytes':n} for n,p in sorted(largest,reverse=True)[:20]],'asset_bytes':sum(n for n,_ in largest),'meta_count':metas,'missing_meta_count':len(missing_meta),'missing_meta_sample':missing_meta[:30],'warnings':warnings,'incomplete':incomplete,'limitations':['static inventory only; no engine runtime, memory or FPS measurement','missing game features require manual source/design comparison']}

def walk(root):
    for p in sorted(root.iterdir()):
        if p.is_symlink() or p.name.startswith('.') or p.name.lower() in SKIP: continue
        if p.is_dir(): yield from walk(p)
        elif p.is_file(): yield p

def plan(doc):
    tasks=doc['tasks']; by={}
    if not isinstance(tasks,list) or not tasks or len(tasks)>1000: raise ValueError('1..1000 tasks required')
    for t in tasks:
        k=t['id']; deps=t.get('depends_on',[]); status=t.get('status','todo')
        if not isinstance(k,str) or not ID.fullmatch(k) or k in by: raise ValueError('invalid or duplicate task ID')
        if not isinstance(deps,list) or not all(isinstance(d,str) for d in deps) or len(set(deps))!=len(deps): raise ValueError('invalid dependencies')
        if status not in {'todo','doing','done','blocked'}: raise ValueError('invalid status')
        if not isinstance(t.get('acceptance'),list) or not t['acceptance'] or not all(isinstance(x,str) and x.strip() for x in t['acceptance']): raise ValueError('acceptance criteria required')
        by[k]={**t,'depends_on':deps,'status':status}
    for k,t in by.items():
        if any(d not in by for d in t['depends_on']): raise ValueError(f'unknown dependency: {k}')
        if t['status']=='done' and any(by[d]['status']!='done' for d in t['depends_on']): raise ValueError(f'done task has incomplete dependencies: {k}')
    pending=set(by); waves=[]; done_order=set()
    while pending:
        wave=sorted(k for k in pending if set(by[k]['depends_on'])<=done_order)
        if not wave: raise ValueError('dependency cycle: '+', '.join(sorted(pending)))
        waves.append(wave);done_order.update(wave);pending.difference_update(wave)
    ready=[k for wave in waves for k in wave if by[k]['status']=='todo' and all(by[d]['status']=='done' for d in by[k]['depends_on'])]
    return {'schema':1,'waves':waves,'ready':ready,'counts':dict(collections.Counter(t['status'] for t in by.values())),'tasks':[by[k] for wave in waves for k in wave]}

def distances(grid,start):
    h=len(grid);w=len(grid[0]); q=collections.deque([start]); d={start:0}
    while q:
        x,y=q.popleft()
        for a,b in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if 0<=a<w and 0<=b<h and grid[b][a]==0 and (a,b) not in d: d[(a,b)]=d[(x,y)]+1;q.append((a,b))
    return d

def maze(size,rng):
    g=[[1]*size for _ in range(size)];g[1][1]=0;stack=[(1,1)]
    while stack:
        x,y=stack[-1]; ns=[(a,b) for a,b in [(x+2,y),(x-2,y),(x,y+2),(x,y-2)] if 0<a<size-1 and 0<b<size-1 and g[b][a]]
        if not ns: stack.pop();continue
        a,b=rng.choice(ns);g[(y+b)//2][(x+a)//2]=g[b][a]=0;stack.append((a,b))
    return g

def levels(count=12,seed=42,size=21):
    if not 1<=count<=60 or not 9<=size<=65 or size%2==0: raise ValueError('count 1..60; odd size 9..65')
    rng=random.Random(seed);out=[]
    for i in range(count):
        target=4+2*i
        for _ in range(100):
            g=maze(size,rng);d=distances(g,(1,1));choices=sorted(p for p,v in d.items() if v==target)
            if choices: break
        else: raise ValueError('cannot achieve target route length; increase size or reduce count')
        goal=rng.choice(choices);out.append({'id':i+1,'width':size,'height':size,'collision':g,'start':{'x':1,'y':1},'goal':{'x':goal[0],'y':goal[1]},'shortest_steps':d[goal],'reachable_cells':len(d)})
    return {'schema':1,'seed':seed,'difficulty_metric':'shortest four-direction route steps (proxy only)','levels':out}

def gate(spec,root):
    root=Path(root).resolve();checks=spec['checks']; seen=set();out=[]
    if not isinstance(checks,list) or not checks: raise ValueError('non-empty checks required')
    for c in checks:
        k=c['id'];status=c['status'];required=c.get('required',True); evidence=c.get('evidence')
        if not isinstance(k,str) or not ID.fullmatch(k) or k in seen or status not in {'pass','fail','not_run'} or not isinstance(required,bool): raise ValueError('invalid gate check')
        seen.add(k); valid=False;digest=None
        if isinstance(evidence,str) and evidence and not Path(evidence).is_absolute():
            p=(root/evidence).resolve()
            if p.is_relative_to(root) and p.is_file() and p.stat().st_size>0:
                valid=True;digest=hashlib.sha256(p.read_bytes()).hexdigest()
        out.append({'id':k,'required':required,'reported_status':status,'evidence':evidence,'evidence_sha256':digest,'effective_status':status if status!='pass' or valid else 'not_run'})
    return {'schema':1,'ready':all(c['effective_status']=='pass' for c in out if c['required']),'checks':out,'limitations':['evidence presence/hash only; reported status is not independently verified','no build, upload, engine or platform SDK executed']}

def record(doc, entry):
    entries=doc.get('entries',[])
    if not isinstance(entries,list) or not isinstance(entry,dict): raise ValueError('invalid record')
    for k in ('id','decision','reason'):
        if not isinstance(entry.get(k),str) or not entry[k].strip(): raise ValueError('record requires id, decision, reason')
    if any(e['id']==entry['id'] for e in entries): raise ValueError('duplicate record id')
    return {'schema':1,'entries':[*entries,entry]}

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('scan');a.add_argument('root');a.add_argument('output')
    a=s.add_parser('plan');a.add_argument('input');a.add_argument('output')
    a=s.add_parser('levels');a.add_argument('output');a.add_argument('--count',type=int,default=12);a.add_argument('--seed',type=int,default=42);a.add_argument('--size',type=int,default=21)
    a=s.add_parser('gate');a.add_argument('input');a.add_argument('root');a.add_argument('output')
    a=s.add_parser('record');a.add_argument('input');a.add_argument('entry');a.add_argument('output')
    args=p.parse_args()
    try:
        if args.cmd=='scan': result=scan(args.root)
        elif args.cmd=='plan': result=plan(read(args.input))
        elif args.cmd=='levels': result=levels(args.count,args.seed,args.size)
        elif args.cmd=='gate': result=gate(read(args.input),args.root)
        else: result=record(read(args.input),read(args.entry))
        write(args.output,result);print(args.output)
        return 2 if args.cmd=='gate' and not result['ready'] else 0
    except (ValueError,KeyError,TypeError,OSError) as e: print(f'error: {e}',file=sys.stderr);return 1
if __name__=='__main__': sys.exit(main())
