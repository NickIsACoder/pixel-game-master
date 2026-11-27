/** Engine-neutral UI-space helpers. Map uses top-left, local UI uses bottom-left. */
import {Point} from './core';
import {clampCamera,visibleChunks} from './world';
const finite=(...ns:number[])=>{if(!ns.every(Number.isFinite))throw Error('nonfinite geometry');};
export class MapSpace {
 constructor(readonly width:number,readonly height:number,readonly tile:number){finite(width,height,tile);if(!Number.isInteger(width)||!Number.isInteger(height)||width<=0||height<=0||tile<=0)throw Error('invalid map');}
 local(p:Point):Point{finite(p.x,p.y);return {x:(p.x+.5)*this.tile,y:(this.height-p.y-.5)*this.tile};}
 cell(p:Point):Point|null{finite(p.x,p.y);if(p.x<0||p.x>=this.width*this.tile||p.y<0||p.y>=this.height*this.tile)return null;return {x:Math.floor(p.x/this.tile),y:this.height-1-Math.floor(p.y/this.tile)};}
}
export class CameraModel {
 private c:Point;private z=1;
 constructor(readonly map:Point,private view:Point,readonly minZoom=.5,readonly maxZoom=3){finite(minZoom,maxZoom);if(minZoom<=0||minZoom>1||maxZoom<1)throw Error('invalid zoom');this.map={...map};this.view={...view};this.c=clampCamera({x:map.x/2,y:map.y/2},this.map,this.viewport);}
 get viewport(){return {x:this.view.x/this.z,y:this.view.y/this.z};}
 get center(){return {...this.c};} get zoom(){return this.z;}
 focus(p:Point){this.c=clampCamera(p,this.map,this.viewport);}
 resize(v:Point){clampCamera(this.c,this.map,v);this.view={...v};this.focus(this.c);}
 pan(dx:number,dy:number){finite(dx,dy);this.focus({x:this.c.x-dx/this.z,y:this.c.y+dy/this.z});}
 /** anchor is relative to viewport center, y up. */
 zoomAt(z:number,anchor:Point={x:0,y:0}){finite(z,anchor.x,anchor.y);const old=this.z;this.z=Math.min(this.maxZoom,Math.max(this.minZoom,z));const d=1/old-1/this.z;this.focus({x:this.c.x+anchor.x*d,y:this.c.y-anchor.y*d});}
 chunks(size:number,margin=1){return visibleChunks(this.c,this.viewport,this.map,size,margin);}
}
export type Direction='up'|'down'|'left'|'right';
export type Motion='idle'|'walk'|'run'|'attack'|'hit'|'death';
export class AnimationState {
 private dir:Direction='down';private motion:Motion='idle';
 move(dx:number,dy:number,run=false){finite(dx,dy);if(this.motion==='death'||this.motion==='attack'||this.motion==='hit')return this.clip;if(dx||dy)this.dir=Math.abs(dx)>Math.abs(dy)?(dx>0?'right':'left'):(dy>0?'up':'down');this.motion=dx||dy?(run?'run':'walk'):'idle';return this.clip;}
 action(a:'attack'|'hit'|'death'){if(this.motion!=='death')this.motion=a;return this.clip;}
 finish(){if(this.motion!=='death')this.motion='idle';return this.clip;}
 get clip(){return `${this.motion}_${this.dir}`;}
}
/** Tracks one-finger drag or two-finger pinch, with no jump when fingers change. */
export class Gestures {
 private p=new Map<number,Point>();
 start(id:number,p:Point){finite(id,p.x,p.y);this.p.set(id,{...p});}
 end(id:number){this.p.delete(id);} clear(){this.p.clear();}
 move(id:number,p:Point){finite(id,p.x,p.y);const old=this.p.get(id);if(!old)return null;const before=[...this.p.values()];this.p.set(id,{...p});const after=[...this.p.values()];if(before.length===1)return {dx:p.x-old.x,dy:p.y-old.y,scale:1,anchor:{...p}};if(before.length!==2)return null;const mid=(a:Point[])=>({x:(a[0].x+a[1].x)/2,y:(a[0].y+a[1].y)/2}),dist=(a:Point[])=>Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);const a=mid(before),b=mid(after),d=dist(before);return {dx:b.x-a.x,dy:b.y-a.y,scale:d>0?dist(after)/d:1,anchor:b};}
}
/** Async lifecycle: stale results disposed, duplicate loads coalesced, failed loads retry on update. */
export class ChunkStream<T> {
 private desired=new Set<string>();private live=new Map<string,T>();private pending=new Map<string,Promise<void>>();private closed=false;
 constructor(private load:(id:string)=>Promise<T>,private dispose:(v:T)=>void,private report:(id:string,e:unknown)=>void=()=>{},private activate:(v:T)=>void=()=>{}){}
 async update(ids:string[]){if(this.closed)throw Error('stream closed');this.desired=new Set(ids);for(const [k,v] of this.live)if(!this.desired.has(k)){this.live.delete(k);this.dispose(v);}for(const k of this.desired)if(!this.live.has(k)&&!this.pending.has(k)){const task=Promise.resolve().then(()=>this.load(k)).then(v=>{if(this.closed||!this.desired.has(k))this.dispose(v);else {try{this.activate(v);this.live.set(k,v);}catch(e){this.dispose(v);throw e;}}}).catch(e=>this.report(k,e)).finally(()=>this.pending.delete(k));this.pending.set(k,task);}await Promise.all([...this.pending.values()]);}
 keys(){return [...this.live.keys()].sort();}
 close(){this.closed=true;this.desired.clear();for(const v of this.live.values())this.dispose(v);this.live.clear();}
}
/** Modal stack with explicit visibility, re-opening moves panel to top. */
export class ModalStack<T>{private stack:T[]=[];constructor(private show:(v:T,active:boolean)=>void){}open(v:T){const old=this.stack[this.stack.length-1];if(old!==undefined)this.show(old,false);this.stack=this.stack.filter(x=>x!==v);this.stack.push(v);this.show(v,true);}close(){const v=this.stack.pop();if(v!==undefined)this.show(v,false);const top=this.stack[this.stack.length-1];if(top!==undefined)this.show(top,true);return v;}clear(){for(const v of this.stack)this.show(v,false);this.stack=[];}get top(){return this.stack[this.stack.length-1];}}
