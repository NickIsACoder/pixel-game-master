"""Deterministic orthogonal demo maps. No external services; coordinates are top-left tile units."""
import argparse, csv, heapq, json, random, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw

# Stable GIDs; 0 is empty. Road bitmask N/E/S/W = 1/2/4/8.
GRASS, WATER, BANK_L, BANK_R, BRIDGE, SIDEWALK, TREE, HOUSE, SHOP, CLUB, MEDICAL, FENCE = range(1,13)
ROAD_BASE=17
PITCH_BASE=33 # edge flags 1 N,2 E,4 S,8 W; center stripe separate
PITCH_CENTER=49
NAMES={1:'grass',2:'water',3:'bank_left',4:'bank_right',5:'bridge',6:'sidewalk',7:'tree',8:'house',9:'shop',10:'club',11:'medical',12:'fence',49:'pitch_center'}
NAMES.update({ROAD_BASE+i:f'road_{i:02d}' for i in range(16)})
NAMES.update({PITCH_BASE+i:f'pitch_{i:02d}' for i in range(16)})
DIRS=((0,-1,1),(1,0,2),(0,1,4),(-1,0,8))

def grid(w,h,v=0): return [[v]*w for _ in range(h)]
def write_json(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def mask(x,y,cells): return sum(bit for dx,dy,bit in DIRS if (x+dx,y+dy) in cells)
def rect_cells(x,y,w,h): return {(a,b) for b in range(y,y+h) for a in range(x,x+w)}

def generate(w=96,h=64,seed=42,tile=32,chunk=16):
    if not 64<=w<=256 or not 48<=h<=256: raise ValueError('width 64..256, height 48..256')
    if tile not in (16,32,48,64): raise ValueError('tile size must be 16,32,48,64')
    if not 4<=chunk<=64: raise ValueError('chunk size 4..64')
    rng=random.Random(seed); terrain=grid(w,h,GRASS); roads=grid(w,h); props=grid(w,h); collision=grid(w,h)
    river_x=max(40,int(w*.66)); river_w=4
    road_y=[4,h//2+8,h-5]; road_x=[4,max(34,w//3),river_x+river_w+5,w-5]
    road_cells={(x,y) for y in road_y for x in range(4,w-4)} | {(x,y) for x in road_x for y in range(4,h-4)}
    # River banks and water, across entire map. Horizontal roads cross via bridges.
    for y in range(h):
        for x in range(river_x-1,river_x+river_w+1):
            terrain[y][x]=BANK_L if x==river_x-1 else BANK_R if x==river_x+river_w else WATER
            collision[y][x]=1
    for x,y in road_cells:
        roads[y][x]=BRIDGE if river_x-1<=x<=river_x+river_w else ROAD_BASE+mask(x,y,road_cells)
        collision[y][x]=0
    # Club parcel: pitch has a 21x14 tile playable rectangle (approx. 105:68).
    px,py,pw,ph=9,9,21,14
    pitch=rect_cells(px,py,pw,ph)
    for x,y in pitch:
        flags=(1 if y==py else 0)+(2 if x==px+pw-1 else 0)+(4 if y==py+ph-1 else 0)+(8 if x==px else 0)
        # center line runs through center tile column, including boundary joins.
        terrain[y][x]=PITCH_CENTER if x==px+pw//2 and not flags else PITCH_BASE+flags
    reserved=rect_cells(6,6,road_x[1]-7,road_y[1]-7)
    objects=[]
    def place(kind,x,y,bw,bh,gid):
        cells=rect_cells(x,y,bw,bh)
        if any(not(0<=a<w and 0<=b<h) or collision[b][a] or roads[b][a] or (a,b) in pitch or props[b][a] for a,b in cells): return False
        for a,b in cells: props[b][a]=gid; collision[b][a]=1
        objects.append(dict(id=len(objects)+1,kind=kind,x=x,y=y,width=bw,height=bh,solid=True)); return True
    place('club',9,25,8,4,CLUB); place('medical',20,25,6,4,MEDICAL)
    # Walkable sidewalks inside the club entrance area.
    for x in range(7,road_x[1]-1):
        if not collision[24][x] and not roads[24][x]: terrain[24][x]=SIDEWALK
    # Populate city parcels, leaving a one-tile clearance from roads and other buildings.
    def clear(cells):
        return all(1<=x<w-1 and 1<=y<h-1 and not collision[y][x] and not roads[y][x] and (x,y) not in reserved and (x,y) not in pitch for x,y in cells)
    for y in range(7,h-6,7):
        for x in range(7,w-6,7):
            bw,bh=rng.choice([(3,3),(4,3),(5,4)])
            if clear(rect_cells(x-1,y-1,bw+2,bh+2)):
                kind,gid=rng.choice([('house',HOUSE),('shop',SHOP),('house',HOUSE)])
                place(kind,x,y,bw,bh,gid)
    for _ in range(w*h//40):
        x,y=rng.randrange(1,w-1),rng.randrange(1,h-1)
        if clear(rect_cells(x-1,y-1,3,3)): place('tree',x,y,1,1,TREE)
    # Road network and club landmarks are guaranteed accessible in the demo layout.
    landmarks={'spawn':[4,4],'club_entrance':[12,24],'pitch_center':[px+pw//2,py+ph//2], 'east_gate':[w-5,h-5]}
    return dict(version=3,projection='orthogonal',width=w,height=h,tileSize=tile,chunkSize=chunk,seed=seed,coordinates='top-left; x right, y down; tiles',layers={'terrain':terrain,'roads':roads,'props':props,'collision':collision},objects=objects,landmarks=landmarks,pitch=dict(x=px,y=py,width=pw,height=ph),river=dict(x=river_x,width=river_w),roadRows=road_y)

def astar(collision,start,goal):
    h=len(collision); w=len(collision[0]); start,goal=tuple(start),tuple(goal)
    def valid(p): return 0<=p[0]<w and 0<=p[1]<h and collision[p[1]][p[0]]==0
    if not valid(start) or not valid(goal): return None
    def heuristic(p): return abs(p[0]-goal[0])+abs(p[1]-goal[1])
    q=[(heuristic(start),0,start)]; costs={start:0}; prev={}
    while q:
        _,g,p=heapq.heappop(q)
        if g!=costs[p]: continue
        if p==goal:
            path=[p]
            while p!=start: p=prev[p]; path.append(p)
            return [list(p) for p in reversed(path)]
        for dx,dy,_ in DIRS:
            n=(p[0]+dx,p[1]+dy)
            if valid(n) and g+1<costs.get(n,float('inf')):
                costs[n]=g+1; prev[n]=p; heapq.heappush(q,(g+1+heuristic(n),g+1,n))
    return None

def validate(m):
    w,h=m['width'],m['height']; layers=m['layers']; errors=[]
    for name,layer in layers.items():
        if len(layer)!=h or any(len(r)!=w for r in layer): errors.append('invalid dimensions: '+name)
        if any(v not in ({0,1} if name=='collision' else {0,*NAMES}) for r in layer for v in r): errors.append('invalid ID: '+name)
    if errors: return {'ok':False,'errors':errors}
    road,coll=layers['roads'],layers['collision']; cells={(x,y) for y in range(h) for x in range(w) if road[y][x]}
    for x,y in cells:
        if road[y][x]!=BRIDGE and road[y][x]!=ROAD_BASE+mask(x,y,cells): errors.append(f'road mask at {x},{y}')
        if coll[y][x]: errors.append(f'blocked road at {x},{y}')
    for y in range(h):
        for x in range(w):
            if layers['terrain'][y][x] in (WATER,BANK_L,BANK_R) and not road[y][x] and not coll[y][x]: errors.append(f'walkable water/bank {x},{y}')
    occupied=set()
    for o in m['objects']:
        for x,y in rect_cells(o['x'],o['y'],o['width'],o['height']):
            if not(0<=x<w and 0<=y<h) or (x,y) in occupied or not coll[y][x] or not layers['props'][y][x]: errors.append(f'object footprint {o["id"]}')
            occupied.add((x,y))
    p=m['pitch']; ratio=p['width']/p['height'];
    if not 1.45<=ratio<=1.65: errors.append('pitch ratio')
    routes={}
    for name,goal in m['landmarks'].items():
        path=astar(coll,m['landmarks']['spawn'],goal); routes[name]=None if path is None else len(path)-1
        if path is None: errors.append('unreachable: '+name)
    return {'ok':not errors,'errors':errors,'objects':len(m['objects']),'roadTiles':len(cells),'pitchRatio':ratio,'routesSteps':routes}

def demo_tiles(tile):
    # 8 columns, 7 rows. Transparent road/prop overlays on grass or water.
    sheet=Image.new('RGBA',(8*tile,7*tile)); s=tile
    for gid in NAMES:
        im=Image.new('RGBA',(s,s)); d=ImageDraw.Draw(im); mid=s//2; q=s//4
        if gid==GRASS:
            d.rectangle((0,0,s-1,s-1),fill='#83ad60'); d.point([(q,q),(s-q-1,s-q-1)],fill='#71994f')
        elif gid in (WATER,BANK_L,BANK_R):
            d.rectangle((0,0,s-1,s-1),fill='#528da9' if gid==WATER else '#b7ac7a');
            if gid==WATER: d.line((q,mid,s-q-1,mid),fill='#6da3b9')
        elif gid==BRIDGE:
            d.rectangle((0,q,s-1,s-q-1),fill='#9c8a70'); d.line((0,q,s-1,q),fill='#d5c7a0',width=2); d.line((0,s-q-1,s-1,s-q-1),fill='#d5c7a0',width=2)
        elif ROAD_BASE<=gid<ROAD_BASE+16:
            m=gid-ROAD_BASE; color='#626b75'; d.rectangle((q,q,s-q-1,s-q-1),fill=color)
            for dx,dy,bit in DIRS:
                if m&bit:
                    box=(q,0,s-q-1,mid) if dy==-1 else (q,mid,s-q-1,s-1) if dy==1 else (0,q,mid,s-q-1) if dx==-1 else (mid,q,s-1,s-q-1)
                    d.rectangle(box,fill=color)
        elif PITCH_BASE<=gid<=PITCH_CENTER:
            d.rectangle((0,0,s-1,s-1),fill='#538f4f'); line='#e8efd2';
            if gid==PITCH_CENTER: d.line((mid,0,mid,s-1),fill=line,width=max(1,s//16))
            else:
                m=gid-PITCH_BASE
                for bit,coords in [(1,(0,0,s-1,0)),(2,(s-1,0,s-1,s-1)),(4,(0,s-1,s-1,s-1)),(8,(0,0,0,s-1))]:
                    if m&bit: d.line(coords,fill=line,width=max(1,s//16))
        elif gid==SIDEWALK: d.rectangle((0,0,s-1,s-1),fill='#c5c3ad'); d.line((0,0,s-1,0),fill='#a7aa99')
        elif gid==TREE: d.rectangle((mid-1,mid,mid+1,s-1),fill='#795e40'); d.ellipse((2,1,s-3,s-5),fill='#376e43',outline='#28553b')
        elif gid in (HOUSE,SHOP,CLUB,MEDICAL,FENCE):
            d.rectangle((0,0,s-1,s-1),fill={HOUSE:'#bd875b',SHOP:'#af7474',CLUB:'#597baf',MEDICAL:'#d1d4cc',FENCE:'#7a644e'}[gid]); d.rectangle((1,1,s-2,s-2),outline='#625b56')
        sheet.paste(im,(((gid-1)%8)*s,((gid-1)//8)*s))
    return sheet

def preview(m,sheet):
    s=m['tileSize']; im=Image.new('RGBA',(m['width']*s,m['height']*s)); tiles={g:sheet.crop((((g-1)%8)*s,((g-1)//8)*s,((g-1)%8+1)*s,((g-1)//8+1)*s)) for g in NAMES}
    for layer in ('terrain','roads','props'):
        for y,row in enumerate(m['layers'][layer]):
            for x,g in enumerate(row):
                if g: im.alpha_composite(tiles[g],(x*s,y*s))
    return im

def export(m,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=False); s=m['tileSize']; w,h=m['width'],m['height']; report=validate(m)
    if not report['ok']: raise ValueError(report)
    sheet=demo_tiles(s); sheet.save(out/'tiles.png'); preview(m,sheet).save(out/'preview.png')
    write_json(out/'map.json',m); write_json(out/'report.json',report)
    write_json(out/'tile-manifest.json',{'firstgid':1,'columns':8,'tileCount':56,'tileSize':s,'image':'tiles.png','tiles':NAMES,'note':'Demo tiles, replace with project art in the same slots.'})
    root=ET.Element('map',version='1.10',tiledversion='1.10.2',orientation='orthogonal',renderorder='right-down',width=str(w),height=str(h),tilewidth=str(s),tileheight=str(s),infinite='0',nextlayerid='6',nextobjectid=str(len(m['objects'])+len(m['landmarks'])+1))
    ts=ET.SubElement(root,'tileset',firstgid='1',name='demo',tilewidth=str(s),tileheight=str(s),tilecount='56',columns='8'); ET.SubElement(ts,'image',source='tiles.png',width=str(8*s),height=str(7*s))
    # collision has invisible tile layer with separate GID 57 (not confused with grass).
    cimg=Image.new('RGBA',(s,s),(255,0,0,120)); cimg.save(out/'collision.png')
    cts=ET.SubElement(root,'tileset',firstgid='57',name='collision',tilewidth=str(s),tileheight=str(s),tilecount='1',columns='1'); ET.SubElement(cts,'image',source='collision.png',width=str(s),height=str(s))
    for i,(name,layer) in enumerate(m['layers'].items(),1):
        el=ET.SubElement(root,'layer',id=str(i),name=name,width=str(w),height=str(h));
        if name=='collision': el.set('visible','0')
        ET.SubElement(el,'data',encoding='csv').text='\n'+',\n'.join(','.join(str(57 if v and name=='collision' else v) for v in row) for row in layer)+'\n'
    og=ET.SubElement(root,'objectgroup',id='5',name='objects')
    for o in m['objects']:
        ET.SubElement(og,'object',id=str(o['id']),name=o['kind'],type=o['kind'],x=str(o['x']*s),y=str(o['y']*s),width=str(o['width']*s),height=str(o['height']*s))
    for i,(name,p) in enumerate(m['landmarks'].items(),len(m['objects'])+1):
        e=ET.SubElement(og,'object',id=str(i),name=name,type='landmark',x=str(p[0]*s+s/2),y=str(p[1]*s+s/2)); ET.SubElement(e,'point')
    ET.indent(root); ET.ElementTree(root).write(out/'world.tmx',encoding='utf-8',xml_declaration=True)
    chunks=out/'chunks'; chunks.mkdir(); size=m['chunkSize']; index=[]
    for y in range(0,h,size):
        for x in range(0,w,size):
            cw,ch=min(size,w-x),min(size,h-y); name=f'{x//size}_{y//size}.json'; index.append({'file':name,'x':x,'y':y,'width':cw,'height':ch})
            write_json(chunks/name,{'x':x,'y':y,'width':cw,'height':ch,'layers':{k:[r[x:x+cw] for r in v[y:y+ch]] for k,v in m['layers'].items()}})
    write_json(chunks/'index.json',index)
    write_json(out/'routes.json',{k:astar(m['layers']['collision'],m['landmarks']['spawn'],v) for k,v in m['landmarks'].items()})
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    g=sub.add_parser('generate'); g.add_argument('output'); g.add_argument('--width',type=int,default=96); g.add_argument('--height',type=int,default=64); g.add_argument('--seed',type=int,default=42); g.add_argument('--tile',type=int,default=32); g.add_argument('--chunk',type=int,default=16)
    a=sub.add_parser('path'); a.add_argument('map'); a.add_argument('--start',nargs=2,type=int,required=True); a.add_argument('--goal',nargs=2,type=int,required=True)
    v=sub.add_parser('validate'); v.add_argument('map')
    e=sub.add_parser('export'); e.add_argument('map'); e.add_argument('output')
    args=p.parse_args()
    if args.command=='generate': result=export(generate(args.width,args.height,args.seed,args.tile,args.chunk),args.output)
    else:
        m=json.loads(Path(args.map).read_text(encoding='utf-8')); result=validate(m) if args.command=='validate' else export(m,args.output) if args.command=='export' else {'path':astar(m['layers']['collision'],args.start,args.goal)}
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 1 if result.get('ok') is False or ('path' in result and result['path'] is None) else 0
if __name__=='__main__': raise SystemExit(main())
