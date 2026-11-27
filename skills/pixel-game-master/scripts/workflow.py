"""Persistent human-in-the-loop game workflow. Offline; never calls MCP or generates art."""
import argparse, copy, hashlib, json, os, re, sys, tempfile
from pathlib import Path
import maker_adapter as ma

QUESTIONS = {
 'name':'遊戲暫定名稱是什麼？（未定可使用代號）',
 'concept':'玩家扮演誰？遊戲主要目標是什麼？',
 'core_loop':'玩家反覆進行哪些操作？如何獲得收益／勝利？',
 'progression':'成長、關卡、失敗或長期目標如何設計？',
 'style':'希望什麼美術風格、視角？有參考圖嗎？',
 'engine':'使用 TapTap Maker（Lua/UrhoX）還是 Cocos Creator（TypeScript）？',
 'platform':'目標平台、直屏／橫屏及操作方式？',
 'scope':'首個可玩版本必須包含什麼？哪些留到後續？',
 'asset_mode':'素材使用外部生成、現有素材，還是其他明確授權方式？',
}
ID=re.compile(r'[a-z0-9][a-z0-9_]*\Z')

def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def write_new(p,obj):
    with Path(p).open('x',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
def nonempty(v): return isinstance(v,str) and bool(v.strip())
def valid_id(v): return isinstance(v,str) and bool(ID.fullmatch(v))
def hash_file(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def state_path(root): return Path(root).resolve()/'.pgm'/'workflow.json'
def state(root):
    s=read(state_path(root)); require(s.get('schema')==1,'unsupported workflow schema'); return s

def store(root,s):
    p=state_path(root); require(not p.is_symlink() and not p.parent.is_symlink(),'symlink state forbidden')
    fd,tmp=tempfile.mkstemp(prefix='.workflow-',dir=p.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(s,f,ensure_ascii=False,indent=2); f.write('\n')
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def init(root):
    root=Path(root).resolve(); require(root.is_dir(),'project directory must exist; no engine initialization here')
    p=state_path(root); require(not p.parent.is_symlink(),'symlink state forbidden'); p.parent.mkdir(exist_ok=True)
    s={'schema':1,'revision':1,'brief':{'asset_mode':'external'},'brief_approved':False,'plan':None,'plan_approved':False,'receipts':{},'done':{}}
    write_new(p,s); return s

def missing(s): return [k for k in QUESTIONS if not nonempty(s['brief'].get(k))]
def patch(root,answers):
    s=state(root); require(not s['brief_approved'],'brief locked; use explicit revise first')
    require(isinstance(answers,dict) and set(answers)<=set(QUESTIONS),'unknown brief field')
    require(all(nonempty(v) for v in answers.values()),'answers must be nonempty strings')
    if 'engine' in answers: require(answers['engine'] in ('maker','cocos'),'engine must be maker or cocos')
    if 'asset_mode' in answers: require(answers['asset_mode'] in ('external','existing','authorized_external'),'unsupported asset mode')
    s['brief'].update(answers); store(root,s); return s

def approve(root,kind):
    s=state(root)
    if kind=='brief':
        require(not missing(s),'missing brief fields: '+', '.join(missing(s)))
        require(s['brief']['engine'] in ('maker','cocos'),'engine unresolved')
        s['brief_approved']=True
    else:
        require(s['brief_approved'] and s['plan'] is not None,'approve brief and set plan first'); s['plan_approved']=True
    store(root,s); return s

def revise(root):
    s=state(root); p=state_path(root); archive=p.with_name(f'workflow-r{s["revision"]}.json')
    write_new(archive,s); s.update(revision=s['revision']+1,brief_approved=False,plan=None,plan_approved=False,receipts={},done={}); store(root,s); return s

def validate_plan(p):
    require(isinstance(p,dict),'plan object required'); profile=p.get('profile',{}); tasks=p.get('tasks'); assets=p.get('assets')
    require(isinstance(assets,list) and isinstance(tasks,list) and bool(tasks),'tasks and assets arrays required')
    require(ma.ints(profile.get('tile_size'),2) and ma.ints(profile.get('character_frame'),2) and sorted(profile.get('directions',[]))==['down','left','right','up'],'invalid asset profile')
    require(isinstance(profile.get('palette'),list) and all(isinstance(c,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',c) for c in profile['palette']),'invalid palette')
    require(nonempty(p.get('art_direction')),'art_direction required')
    ids=set(); filenames=set()
    for a in assets:
        aid=a.get('id'); kind=a.get('kind'); filename=a.get('file'); require(valid_id(aid) and aid not in ids,'invalid/duplicate asset id'); ids.add(aid)
        require(kind in ma.KINDS,'unknown asset kind'); require(filename==aid+('.wav' if kind=='audio' else '.png') and filename not in filenames,'file must match id'); filenames.add(filename)
        require(nonempty(a.get('purpose')) and nonempty(a.get('visual_description')),'asset purpose and description required')
        require(not ({'source','license','review'} & set(a)),'plan cannot pre-approve assets; use received manifest')
        if kind!='audio': require(ma.ints(a.get('size'),2),'image size required')
        if kind in ('character','effect','tileset'):
            g=a.get('grid',{}); cell=g.get('cell'); c=g.get('cols'); r=g.get('rows'); m=g.get('margin',0); gap=g.get('spacing',0)
            require(ma.ints(cell,2) and all(type(v) is int and 1<=v<=256 for v in (c,r)) and all(type(v) is int and 0<=v<=64 for v in (m,gap)),'invalid grid')
            require(a['size']==[2*m+c*cell[0]+(c-1)*gap,2*m+r*cell[1]+(r-1)*gap],'grid size mismatch')
            if kind=='character':
                require(cell==profile['character_frame'] and a.get('directions')==profile['directions'] and r==len(profile['directions']),'character direction/cell mismatch')
                require(nonempty(a.get('action')) and type(a.get('fps')) is int and 1<=a['fps']<=60 and type(a.get('loop')) is bool,'invalid animation settings')
                require(ma.ints(a.get('pivot'),2,0) and all(0<=v<cell[i] for i,v in enumerate(a['pivot'])),'invalid pivot')
            if kind=='tileset': require(cell==profile['tile_size'],'tile cell mismatch')
        if kind in ('building','prop'):
            require(ma.ints(a.get('footprint'),2) and ma.ints(a.get('pivot'),2,0) and all(v<a['size'][i] for i,v in enumerate(a['pivot'])),'invalid footprint or pivot')
        if 'insets' in a:
            i=a['insets']; require(kind=='ui' and ma.ints(i,4,0) and i[0]+i[2]<a['size'][0] and i[1]+i[3]<a['size'][1],'invalid insets')
    tids=set(); by={}
    for t in tasks:
        k=t.get('id'); require(valid_id(k) and k not in tids,'invalid/duplicate task id'); tids.add(k); by[k]=t
        require(nonempty(t.get('title')) and isinstance(t.get('acceptance'),list) and t['acceptance'] and all(nonempty(x) for x in t['acceptance']),'task acceptance required')
        for field in ('depends_on','assets'):
            require(isinstance(t.get(field),list) and all(valid_id(x) for x in t[field]) and len(set(t[field]))==len(t[field]),'invalid '+field)
        require(set(t['assets'])<=ids,'unknown asset dependency')
    for t in tasks: require(set(t['depends_on'])<=tids,'unknown task dependency')
    visited=set(); active=set()
    def visit(k):
        require(k not in active,'cyclic task dependency')
        if k in visited:return
        active.add(k)
        for d in by[k]['depends_on']:visit(d)
        active.remove(k); visited.add(k)
    for k in tids: visit(k)
    require(set().union(*(set(t['assets']) for t in tasks))==ids,'unassigned asset requests')

def set_plan(root,p):
    s=state(root); require(s['brief_approved'] and not s['plan_approved'],'approved brief and unlocked plan required'); validate_plan(p); s['plan']=p; store(root,s); return s

def status(root):
    s=state(root); p=s['plan']; out={'revision':s['revision'],'brief':s['brief'],'phase':'requirements','missing_questions':{k:QUESTIONS[k] for k in missing(s)},'ready':[],'waiting':[],'done':list(s['done']),'needed_assets':[]}
    if not s['brief_approved']:
        if not missing(s):out['phase']='confirm_brief'
        return out
    if not s['plan_approved']:out['phase']='confirm_plan' if p else 'plan'; return out
    # Evidence files and accepted assets must still match their recorded hashes. A stale receipt is not usable.
    def fresh(r):
        try:return Path(r['path']).is_file() and hash_file(r['path'])==r['sha256']
        except OSError:return False
    valid_assets={k for k,v in s['receipts'].items() if fresh(v)}
    valid_done=set()
    for _ in p['tasks']:
        for t in p['tasks']:
            k=t['id']; r=s['done'].get(k)
            if r and all(fresh(x) for x in r['evidence']) and set(t['depends_on'])<=valid_done and set(t['assets'])<=valid_assets:valid_done.add(k)
    out['done']=sorted(valid_done); out['stale_tasks']=sorted(set(s['done'])-valid_done); out['stale_assets']=sorted(set(s['receipts'])-valid_assets)
    needed=set()
    for t in p['tasks']:
        k=t['id']
        if k in valid_done:continue
        deps=sorted(set(t['depends_on'])-valid_done); assets=sorted(set(t['assets'])-valid_assets)
        if not deps and not assets:out['ready'].append(k)
        else:out['waiting'].append({'id':k,'tasks':deps,'assets':assets})
        if not deps:needed.update(assets)
    out['needed_assets']=sorted(needed)
    out['phase']='scope_complete' if len(valid_done)==len(p['tasks']) else 'development' if out['ready'] else 'waiting_assets' if needed else 'blocked'
    return out

def prompt(a,p):
    spec={k:v for k,v in a.items() if k not in ('purpose','visual_description')}
    kind=a['kind']; parts=[f'## {a["id"]} — {a["purpose"]}',f'生成可用於遊戲的獨立素材：{a["visual_description"]}',f'全局美術合約：{p["art_direction"]}。遵循已批准參考圖，保持視角、比例、光源、輪廓及角色身份一致。',f'檔名：{a["file"]}。']
    if kind=='audio':parts.append('交付 PCM16 WAV，44.1 或 48 kHz、mono/stereo；提供用途及 BGM 循環 sample 範圍（如適用）。')
    else:
        parts.append(f'最終原生尺寸 {a["size"][0]}×{a["size"][1]} px，RGBA PNG；禁止拉伸、模糊、文字、浮水印、鄰近物件殘留。')
        parts.append('地形／背景可不透明。' if kind in ('tileset','background') else '背景 alpha=0；不可將棋盤格畫進圖。')
        parts.append('允許半透明特效。' if a.get('allow_partial_alpha') else '普通像素 alpha 只用 0/255。')
        if p['profile']['palette'] and a.get('palette_lock',True):parts.append('鎖定色板：'+', '.join(p['profile']['palette']))
    if kind in ('character','effect','tileset'):
        g=a['grid'];parts.append(f'格子 {g["cell"][0]}×{g["cell"][1]} px；{g["cols"]} 列、{g["rows"]} 行；外邊距 {g.get("margin",0)}、間距 {g.get("spacing",0)} px。禁止跨格和畫入格線。')
        if kind=='character':parts.append(f'動作 {a["action"]}；方向由上至下 {", ".join(a["directions"])}；{a["fps"]} FPS；格內左上原點 pivot {a["pivot"]}；loop={a["loop"]}。每格完整、比例及腳底一致。另交 GIF 預覽。')
        if kind=='tileset':parts.append('提供格子索引、適用的道路 mask／地形過渡及至少 3×3 拼接預覽；相鄰邊無明顯接縫。')
    if kind in ('building','prop'):parts.append(f'佔地 {a["footprint"]} 格、左上原點 pivot {a["pivot"]}；獨立物件，不帶地面，附入口／碰撞說明（適用時）。')
    if kind=='ui':parts.append('文字與圖片分離；按鈕狀態一致。'+(f'九宮格 L,T,R,B={a["insets"]}。' if 'insets' in a else ''))
    parts.append('若生成器無法精準輸出尺寸，保留原稿並標明需加工，不宣稱已合格。提供來源、授權聲明及預覽，等待視覺審核。')
    return '\n\n'.join(parts)

def requests(root,out,all_assets=False):
    s=state(root); require(s['plan_approved'],'approve plan first'); p=s['plan']; st=status(root)
    ids={a['id'] for a in p['assets']} if all_assets else set(st['needed_assets'])
    selected=[a for a in p['assets'] if a['id'] in ids]; require(selected,'no assets requested at this stage')
    out=Path(out); out.mkdir(parents=True,exist_ok=False)
    (out/'prompts.md').write_text('# 外部素材製作單\n\n'+ '\n\n---\n\n'.join(prompt(a,p) for a in selected)+'\n',encoding='utf-8')
    m={'profile':p['profile'],'assets':[{**{k:v for k,v in a.items() if k not in ('purpose','visual_description')},'source':'','license':'pending','review':'pending'} for a in selected]}
    write_new(out/'external-manifest.json',m);return {'assets':[a['id'] for a in selected],'output':str(out)}

def receive(root,source,manifest):
    s=state(root); require(s['plan_approved'],'approve plan first'); p=s['plan']; m=read(manifest); require(m['profile']==p['profile'],'asset profile differs from approved plan')
    specs={a['id']:a for a in p['assets']}
    require(isinstance(m['assets'],list) and len({a['id'] for a in m['assets']})==len(m['assets']),'duplicate delivery IDs')
    for a in m['assets']:
        require(a['id'] in specs,'unexpected asset id'); expected={k:v for k,v in specs[a['id']].items() if k not in ('purpose','visual_description')}
        actual={k:v for k,v in a.items() if k not in ('source','license','review')}
        require(actual==expected,'asset specification differs: '+a['id'])
    report=ma.audit(source,manifest)
    # Partial delivery: retain only individually approved and passing entries. No implicit approval.
    for a in report['assets']:
        if not a['errors']:
            src=ma.safe_path(Path(source).resolve(),a['file'])
            s['receipts'][a['id']]={'path':str(src),'sha256':a['sha256'],'manifest':str(Path(manifest).resolve())}
    store(root,s);return report

def complete(root,tid,evidence):
    s=state(root); st=status(root); require(tid in st['ready'],'task is not ready or already complete')
    require(bool(evidence),'evidence required'); records=[]
    for x in evidence:
        p=Path(x).resolve();require(p.is_file() and p.stat().st_size>0,'nonempty evidence file required'); records.append({'path':str(p),'sha256':hash_file(p)})
    s['done'][tid]={'evidence':records};store(root,s);return status(root)

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('project'); sub=parser.add_subparsers(dest='cmd',required=True)
    for k in ('init','status','revise'):sub.add_parser(k)
    for k in ('brief','plan'):sub.add_parser(k).add_argument('json')
    sub.add_parser('approve').add_argument('kind',choices=['brief','plan'])
    q=sub.add_parser('requests');q.add_argument('output');q.add_argument('--all',action='store_true')
    q=sub.add_parser('receive');q.add_argument('source');q.add_argument('manifest')
    q=sub.add_parser('complete');q.add_argument('task');q.add_argument('evidence',nargs='+')
    a=parser.parse_args();r=a.project
    try:
        result={'init':lambda:init(r),'status':lambda:status(r),'revise':lambda:revise(r),'brief':lambda:patch(r,read(a.json)),'plan':lambda:set_plan(r,read(a.json)),'approve':lambda:approve(r,a.kind),'requests':lambda:requests(r,a.output,a.all),'receive':lambda:receive(r,a.source,a.manifest),'complete':lambda:complete(r,a.task,a.evidence)}[a.cmd]()
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result.get('passed',True) else 1
    except (ValueError,KeyError,TypeError,OSError,AttributeError) as e:print(str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
