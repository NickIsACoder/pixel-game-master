import {FootballClub,Player,Club} from './football';
import {PixelPuzzle,Board} from './pixel-puzzle';
import {Shop,Product} from './shop';
import {RPG,Enemy,Weapon} from './rpg';
import {Farm,Crop} from './farm';
import {City,BuildingKind} from './city';
import {adapter,Journal} from './journal';
import {clone,id,integer} from './genre-utils';
export type Profile=({kind:'football';club:string;players:Player[];rivals:Club[];market:Player[];cash:number;seed:number}|{kind:'puzzle';board:Board}|{kind:'shop';cash:number;products:Product[];prices:Record<string,number>;seed:number}|{kind:'rpg';seed:number;enemies:Enemy[];weapons:Weapon[]}|{kind:'farm';size:number;cash:number;crops:Crop[];seed:number}|{kind:'city';width:number;height:number;cash:number}) & {revision:string};
const str=(x:unknown)=>{if(typeof x!=='string')throw Error('expected string');return id(x);};
const num=(x:unknown)=>{if(typeof x!=='number')throw Error('expected number');return integer(x,0,Number.MAX_SAFE_INTEGER);};
const arr=(x:unknown)=>{if(!Array.isArray(x))throw Error('expected array');return x.map(str);};
const use=(n:number,f:(a:unknown[])=>unknown)=>(a:unknown[])=>{if(a.length!==n)throw Error('invalid arity');return f(a);};
const zero=(f:()=>unknown)=>use(0,f);
const lookup=<T extends {id:string}>(a:T[],k:unknown)=>{const v=a.find(x=>x.id===str(k));if(!v)throw Error('unknown catalog id');return clone(v);};
// Revision plus deterministic content fingerprint prevents accidental config mismatch, not tamper protection.
function fingerprint(p:Profile){let h=2166136261;const s=JSON.stringify(p);for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return (h>>>0).toString(16);}
export function createGenreSession(input:Profile){const p=clone(input);if(typeof p.revision!=='string'||!p.revision||p.revision.length>70)throw Error('invalid revision');return new Journal(`${p.kind}:${p.revision}:${fingerprint(p)}`,()=>{
 switch(p.kind){
 case 'football': {const m=new FootballClub(p.club,p.players,p.cash,p.rivals,p.seed);return adapter(()=>m.snapshot(),{select:use(4,a=>m.select(arr(a[0]),{DF:num(a[1]),MF:num(a[2]),FW:num(a[3])})),train:use(1,a=>m.train(str(a[0]))),rest:zero(()=>m.rest()),sign:use(1,a=>m.sign(lookup(p.market,a[0]))),sell:use(1,a=>m.sell(str(a[0]))),youth:use(1,a=>m.youth(str(a[0]))),play:zero(()=>m.playNext())});}
 case 'puzzle': {const m=new PixelPuzzle(p.board);return adapter(()=>m.snapshot(),{tap:use(2,a=>m.tap({x:num(a[0]),y:num(a[1])})),undo:zero(()=>m.undo())});}
 case 'shop': {const m=new Shop(p.cash,p.products,p.seed);return adapter(()=>m.snapshot(),{restock:use(2,a=>{const k=str(a[0]);if(!Object.prototype.hasOwnProperty.call(p.prices,k))throw Error('unknown price');return m.restock(k,num(a[1]),p.prices[k]);}),research:use(1,a=>m.research(str(a[0]))),hire:zero(()=>m.hire()),expand:zero(()=>m.expand()),franchise:zero(()=>m.franchise()),open:zero(()=>m.openDay()),serve:use(1,a=>m.serve(num(a[0]))),close:zero(()=>m.closeDay())});}
 case 'rpg': {const m=new RPG(p.seed);return adapter(()=>m.snapshot(),{equip:use(1,a=>m.equip(lookup(p.weapons,a[0]))),encounter:use(1,a=>m.encounter(lookup(p.enemies,a[0]))),turn:use(1,a=>{const k=str(a[0]);if(k!=='attack'&&k!=='skill'&&k!=='guard'&&k!=='potion')throw Error('invalid move');return m.turn(k);}),recover:zero(()=>m.recover())});}
 case 'farm': {const m=new Farm(p.size,p.cash,p.crops,p.seed);return adapter(()=>m.snapshot(),{plant:use(2,a=>m.plant(num(a[0]),str(a[1]))),water:use(1,a=>m.water(num(a[0]))),harvest:use(1,a=>m.harvest(num(a[0]))),sell:use(2,a=>m.sell(str(a[0]),num(a[1]))),buyChicken:zero(()=>m.buyChicken()),buyFeed:use(1,a=>m.buyFeed(num(a[0]))),sellEggs:use(1,a=>m.sellEggs(num(a[0]))),nextDay:zero(()=>m.nextDay())});}
 case 'city': {const m=new City(p.width,p.height,p.cash);return adapter(()=>m.snapshot(),{place:use(3,a=>m.place(str(a[0]) as BuildingKind,num(a[1]),num(a[2]))),demolish:use(1,a=>m.demolish(num(a[0]))),nextDay:zero(()=>m.nextDay())});}
 default: throw Error('unknown genre');
 }
});}
