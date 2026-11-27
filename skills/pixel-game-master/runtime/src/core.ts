/** Engine-independent, deterministic gameplay state. All amounts are safe integer units. */
export type Bag = Record<string, number>;
export type Point = {x:number;y:number};
export type Recipe = {cost:Bag; reward:Bag};
export type Quest = {event:string; id?:string; target:number; reward:Bag};
export type Config = {initial:Bag; recipes:Record<string,Recipe>; buildings:Record<string,Bag[]>; quests:Record<string,Quest>};
export type State = {version:1; day:number; bag:Bag; buildings:Bag; progress:Bag; claimed:string[]; scene:string; position:Point};
export type GameEvent = {type:string; id?:string; amount?:number};
const own=(o:object,k:string)=>Object.prototype.hasOwnProperty.call(o,k);
const key=(k:string)=>/^[a-z][a-z0-9_-]{0,63}$/.test(k)&&!['constructor','prototype','__proto__'].includes(k);
const nat=(n:unknown):n is number=>typeof n==='number'&&Number.isSafeInteger(n)&&n>=0;
const copy=<T>(x:T):T=>JSON.parse(JSON.stringify(x)) as T;
function object(x:unknown):x is Record<string,unknown>{return !!x&&typeof x==='object'&&!Array.isArray(x);}
function bag(x:unknown):x is Bag{return object(x)&&Object.entries(x).every(([k,v])=>key(k)&&nat(v));}
function sum(a:number,b:number){const n=a+b;if(!nat(n))throw new Error('integer overflow');return n;}
function get(b:Bag,k:string){return own(b,k)?b[k]:0;}
function apply(b:Bag,cost:Bag,reward:Bag):boolean{
  if(!bag(cost)||!bag(reward))throw new Error('invalid resources');
  if(Object.entries(cost).some(([k,v])=>get(b,k)<v))return false;
  const next={...b};for(const [k,v] of Object.entries(cost))next[k]=get(next,k)-v;
  for(const [k,v] of Object.entries(reward))next[k]=sum(get(next,k),v);
  Object.assign(b,next);return true;
}
export class Events {
  private listeners=new Set<(e:GameEvent)=>void>();
  subscribe(fn:(e:GameEvent)=>void){this.listeners.add(fn);return ()=>{this.listeners.delete(fn);};}
  publish(e:GameEvent){for(const fn of [...this.listeners]){try{fn({...e});}catch{/* Observer errors cannot undo committed state. */}}}
}
export function validateConfig(c:Config){
  if(!object(c)||!bag(c.initial)||!object(c.recipes)||!object(c.buildings)||!object(c.quests))throw new Error('invalid config');
  for(const [k,r] of Object.entries(c.recipes))if(!key(k)||!object(r)||!bag(r.cost)||!bag(r.reward))throw new Error('invalid recipe');
  for(const [k,levels] of Object.entries(c.buildings))if(!key(k)||!Array.isArray(levels)||!levels.length||!levels.every(bag))throw new Error('invalid building');
  for(const [k,q] of Object.entries(c.quests))if(!key(k)||!object(q)||typeof q.event!=='string'||!q.event||(q.id!==undefined&&(typeof q.id!=='string'||!key(q.id)))||!nat(q.target)||q.target===0||!bag(q.reward))throw new Error('invalid quest');
}
export function validateState(s:unknown,c:Config):asserts s is State{
  if(!object(s)||s.version!==1||!nat(s.day)||s.day<1||!bag(s.bag)||!bag(s.buildings)||!bag(s.progress)||!Array.isArray(s.claimed)||typeof s.scene!=='string'||!key(s.scene)||!object(s.position)||!nat(s.position.x)||!nat(s.position.y))throw new Error('invalid save');
  for(const [k,v] of Object.entries(s.buildings))if(!own(c.buildings,k)||v>c.buildings[k].length)throw new Error('invalid building level');
  for(const [k,v] of Object.entries(s.progress))if(!own(c.quests,k)||v>c.quests[k].target)throw new Error('invalid quest progress');
  if(new Set(s.claimed).size!==s.claimed.length||s.claimed.some(k=>typeof k!=='string'||!own(c.quests,k)||get(s.progress as Bag,k)<c.quests[k].target))throw new Error('invalid claimed quests');
}
export class Game {
  private s:State; private config:Config; readonly events=new Events();
  constructor(config:Config,saved?:unknown){validateConfig(config);this.config=copy(config);if(saved!==undefined){validateState(saved,this.config);this.s=copy(saved);}else this.s={version:1,day:1,bag:copy(config.initial),buildings:{},progress:{},claimed:[],scene:'town',position:{x:0,y:0}};}
  snapshot():State{return copy(this.s);}
  private commit(next:State,e:GameEvent){
    for(const [id,q] of Object.entries(this.config.quests))if(q.event===e.type&&(q.id===undefined||q.id===e.id)){const old=get(next.progress,id);next.progress[id]=old+Math.min(q.target-old,e.amount??1);}
    this.s=next;this.events.publish(e);
  }
  trade(cost:Bag,reward:Bag){const n=this.snapshot();if(!apply(n.bag,cost,reward))return false;this.commit(n,{type:'trade'});return true;}
  craft(id:string){if(!own(this.config.recipes,id))return false;const r=this.config.recipes[id],n=this.snapshot();if(!apply(n.bag,r.cost,r.reward))return false;this.commit(n,{type:'craft',id});return true;}
  upgrade(id:string){if(!own(this.config.buildings,id))return false;const n=this.snapshot(),level=get(n.buildings,id),cost=this.config.buildings[id][level];if(!cost||!apply(n.bag,cost,{}))return false;n.buildings[id]=level+1;this.commit(n,{type:'upgrade',id});return true;}
  claim(id:string){if(!own(this.config.quests,id))return false;const q=this.config.quests[id],n=this.snapshot();if(n.claimed.includes(id)||get(n.progress,id)<q.target)return false;apply(n.bag,{},q.reward);n.claimed.push(id);this.commit(n,{type:'claim',id});return true;}
  advanceDay(){const n=this.snapshot();n.day=sum(n.day,1);this.commit(n,{type:'day'});}
  move(position:Point){if(!nat(position.x)||!nat(position.y))throw new Error('invalid position');const n=this.snapshot();n.position={...position};this.commit(n,{type:'move'});}
  enter(scene:string,position:Point){if(!key(scene)||!nat(position.x)||!nat(position.y))throw new Error('invalid scene');const n=this.snapshot();n.scene=scene;n.position={...position};this.commit(n,{type:'scene'});}
}
export interface StoragePort {getItem(k:string):string|null;setItem(k:string,v:string):void;}
/** One-key save; failed writes propagate. Never silently reset corrupt/unknown versions. */
export class Saves {
  constructor(private storage:StoragePort,private keyName='pgm.save'){}
  write(game:Game){this.storage.setItem(this.keyName,JSON.stringify(game.snapshot()));}
  read(config:Config):Game|null{const raw=this.storage.getItem(this.keyName);if(raw===null)return null;const parsed:unknown=JSON.parse(raw);return new Game(config,migrate(parsed));}
}
/** Explicit migration for documented V0 format only; reject unknown versions. */
export function migrate(s:unknown):unknown{
  if(!object(s))throw new Error('invalid save');if(s.version===1)return s;
  if(s.version===0){return {version:1,day:s.day,bag:s.bag,buildings:s.buildings,progress:s.progress,claimed:s.claimed,scene:'town',position:{x:0,y:0}};}
  throw new Error('unsupported save version');
}
export const demoConfig:Config={initial:{coin:100,tea:8},recipes:{brew:{cost:{tea:1},reward:{drink:1}},sell:{cost:{drink:1},reward:{coin:8}},restock:{cost:{coin:10},reward:{tea:5}}},buildings:{shop:[{coin:40},{coin:80}]},quests:{first_sales:{event:'craft',id:'sell',target:3,reward:{coin:15}},first_upgrade:{event:'upgrade',target:1,reward:{coin:10}}}};
