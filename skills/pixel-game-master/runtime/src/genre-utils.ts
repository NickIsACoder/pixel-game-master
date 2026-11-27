/** Shared deterministic helpers for V7 genre kernels. */
export function integer(n:number,min:number,max:number,label='value'):number {if(!Number.isSafeInteger(n)||n<min||n>max)throw new Error(`invalid ${label}`);return n;}
export function clone<T>(x:T):T{return JSON.parse(JSON.stringify(x)) as T;}
export function id(s:string):string {if(typeof s!=='string'||!/^[a-z][a-z0-9_-]{0,63}$/.test(s)||['constructor','prototype','__proto__'].includes(s))throw new Error('invalid id');return s;}
export function add(a:number,b:number):number {return integer(a+b,0,Number.MAX_SAFE_INTEGER,'balance');}
export class Random {private value:number;constructor(seed:number){this.value=integer(seed,0,4294967295,'seed')>>>0;} next(){this.value=(Math.imul(1664525,this.value)+1013904223)>>>0;return this.value/4294967296;} int(n:number){integer(n,1,Number.MAX_SAFE_INTEGER);return Math.floor(this.next()*n);} get state(){return this.value;}}
export const own=(obj:object,k:string)=>Object.prototype.hasOwnProperty.call(obj,k);
