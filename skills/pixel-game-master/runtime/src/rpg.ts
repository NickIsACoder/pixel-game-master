import {integer,clone,id,add,Random} from './genre-utils';
export type Enemy={id:string;hp:number;attack:number;defense:number;xp:number;gold:number;drop:string};
export type Weapon={id:string;power:number;cost:number};
export class RPG {
 private hp=40;private maxHp=40;private mp=12;private xp=0;private level=1;private gold=30;private potions=2;private weapon:Weapon={id:'stick',power:4,cost:0};private foe:Enemy|null=null;private loot:Record<string,number>={};private rng:Random;
 constructor(seed=1){this.rng=new Random(seed);}
 snapshot(){return clone({hp:this.hp,maxHp:this.maxHp,mp:this.mp,xp:this.xp,level:this.level,gold:this.gold,potions:this.potions,weapon:this.weapon,foe:this.foe,loot:this.loot,rng:this.rng.state});}
 equip(w:Weapon){id(w.id);integer(w.power,1,1000);integer(w.cost,0,1000000);if(this.foe||this.hp===0||this.gold<w.cost)return false;this.gold-=w.cost;this.weapon=clone(w);return true;}
 encounter(e:Enemy){id(e.id);id(e.drop);integer(e.hp,1,10000);integer(e.attack,1,1000);integer(e.defense,0,1000);integer(e.xp,0,10000);integer(e.gold,0,100000);if(this.foe||this.hp===0)return false;this.foe=clone(e);return true;}
 turn(action:'attack'|'skill'|'guard'|'potion') {const e=this.foe;if(!e||this.hp===0)return null;if(!['attack','skill','guard','potion'].includes(action)||(action==='skill'&&this.mp<3)||(action==='potion'&&(this.potions===0||this.hp===this.maxHp)))return null;let damage=0,taken=0;if(action==='potion'){this.potions--;this.hp=Math.min(this.maxHp,this.hp+15);}else if(action!=='guard'){if(action==='skill')this.mp-=3;damage=Math.max(1,this.weapon.power+this.level+(action==='skill'?7:0)+this.rng.int(3)-e.defense);e.hp=Math.max(0,e.hp-damage);}if(e.hp===0){this.gold=add(this.gold,e.gold);this.xp=add(this.xp,e.xp);this.loot[e.drop]=add(this.loot[e.drop]??0,1);while(this.xp>=this.level*20){this.xp-=this.level*20;this.level++;this.maxHp+=5;this.hp=Math.min(this.maxHp,this.hp+5);}this.foe=null;return {damage,taken,result:'win' as const};}taken=Math.max(1,e.attack-(action==='guard'?5:0));this.hp=Math.max(0,this.hp-taken);if(!this.hp){this.foe=null;return {damage,taken,result:'lose' as const};}return {damage,taken,result:'continue' as const};}
 recover(){if(this.foe||this.gold<10)return false;this.gold-=10;this.hp=this.maxHp;this.mp=12;return true;}
}
