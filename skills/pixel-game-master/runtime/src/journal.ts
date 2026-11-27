/** Replay-based save format for deterministic local games, not anti-cheat or cloud storage. */
import {clone} from './genre-utils';
export type Action={name:string;args:unknown[]};
export type Adapter={snapshot:()=>unknown;apply:(a:Action)=>unknown};
export type Save={version:1;profile:string;actions:Action[];state:unknown};
const MAX=10000,MAX_BYTES=4_000_000;
function encode(v:unknown):string{const s=JSON.stringify(v);if(s===undefined||s.length>MAX_BYTES)throw Error('invalid JSON or size limit');return s;}
function checkAction(a:Action){if(!a||typeof a.name!=='string'||!Array.isArray(a.args)||a.args.length>8||encode(a).length>16384)throw Error('invalid action');}
export class Journal {
 private model:Adapter;private actions:Action[]=[];
 constructor(readonly profile:string,private factory:()=>Adapter){if(!profile||profile.length>128)throw Error('invalid profile');this.model=factory();}
 snapshot(){return clone(this.model.snapshot());}
 dispatch(a:Action){checkAction(a);if(this.actions.length>=MAX)throw Error('journal limit');const command=clone(a);try{const result=this.model.apply(command);this.actions.push(clone(command));return result;}catch(e){const candidate=this.factory();for(const old of this.actions)candidate.apply(clone(old));this.model=candidate;throw e;}}
 export():string{return encode({version:1,profile:this.profile,actions:this.actions,state:this.snapshot()});}
 restore(raw:string){if(typeof raw!=='string'||raw.length>MAX_BYTES)throw Error('save size limit');const s=JSON.parse(raw) as Save;if(!s||s.version!==1||s.profile!==this.profile||!Array.isArray(s.actions)||s.actions.length>MAX)throw Error('incompatible save');const candidate=this.factory();for(const a of s.actions){checkAction(a);candidate.apply(clone(a));}if(encode(candidate.snapshot())!==encode(s.state))throw Error('replay state mismatch');this.model=candidate;this.actions=clone(s.actions);}
}
export type Storage={getItem(k:string):string|null;setItem(k:string,v:string):void};
export class JournalStorage {constructor(private store:Storage,private key:string){if(!key)throw Error('missing storage key');}write(j:Journal){const data=j.export();this.store.setItem(this.key,data);}read(j:Journal){const raw=this.store.getItem(this.key);if(raw===null)return false;j.restore(raw);return true;}}
/** Explicit allowed command handlers, no arbitrary property access. */
export function adapter(snapshot:()=>unknown,handlers:Record<string,(args:unknown[])=>unknown>):Adapter{return {snapshot,apply(a){if(!Object.prototype.hasOwnProperty.call(handlers,a.name))throw Error('unknown action');return handlers[a.name](a.args);}};}

/** Explicit application-owned migration, old save untouched; transformed data must still pass replay verification. */
export function migrateSave(raw:string,from:number,transform:(legacy:unknown)=>unknown,target:Journal){if(raw.length>MAX_BYTES)throw Error('save size limit');const old=JSON.parse(raw);if(!old||old.version!==from||from===1)throw Error('wrong migration source');const next=encode(transform(clone(old)));target.restore(next);return next;}
