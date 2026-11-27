import {integer,clone,id,add,Random} from './genre-utils';
export type Crop={id:string;days:number;seedCost:number;sellPrice:number;season:number};
export type Plot={crop:string;growth:number;watered:boolean};
export class Farm {
 private cash:number;private day=1;private weather:'sun'|'rain'='sun';private plots:(Plot|null)[];private crops:Crop[];private animals=0;private feed=0;private eggs=0;private produce:Record<string,number>={};private rng:Random;
 constructor(size:number,cash:number,crops:Crop[],seed=1){this.cash=integer(cash,0,Number.MAX_SAFE_INTEGER);this.plots=Array(integer(size,1,256)).fill(null);if(new Set(crops.map(c=>c.id)).size!==crops.length)throw Error('duplicate crop');for(const c of crops){id(c.id);integer(c.days,1,28);integer(c.seedCost,1,10000);integer(c.sellPrice,1,10000);integer(c.season,0,4);}this.crops=clone(crops);this.rng=new Random(seed);}
 get season(){return Math.floor((this.day-1)/28)%4+1;}
 snapshot(){return clone({cash:this.cash,day:this.day,season:this.season,weather:this.weather,plots:this.plots,animals:this.animals,feed:this.feed,eggs:this.eggs,produce:this.produce,rng:this.rng.state});}
 plant(i:number,k:string){integer(i,0,this.plots.length-1);const c=this.crops.find(c=>c.id===k);if(!c||this.plots[i]||this.cash<c.seedCost||(c.season!==0&&c.season!==this.season))return false;this.cash-=c.seedCost;this.plots[i]={crop:k,growth:0,watered:false};return true;}
 water(i:number){integer(i,0,this.plots.length-1);const p=this.plots[i];if(!p||p.watered)return false;p.watered=true;return true;}
 harvest(i:number){integer(i,0,this.plots.length-1);const p=this.plots[i];if(!p)return false;const c=this.crops.find(c=>c.id===p.crop)!;if(p.growth<c.days)return false;this.produce[c.id]=add(this.produce[c.id]??0,1);this.plots[i]=null;return true;}
 sell(k:string,qty:number){integer(qty,1,100000);const c=this.crops.find(c=>c.id===k);if(!c||(this.produce[k]??0)<qty)return false;this.cash=add(this.cash,c.sellPrice*qty);this.produce[k]-=qty;return true;}
 buyChicken(){if(this.cash<40||this.animals>=100)return false;this.cash-=40;this.animals++;return true;}
 buyFeed(n:number){integer(n,1,10000);if(this.cash<n*2)return false;this.feed=add(this.feed,n);this.cash-=n*2;return true;}
 sellEggs(n:number){integer(n,1,10000);if(this.eggs<n)return false;this.cash=add(this.cash,n*6);this.eggs-=n;return true;}
 nextDay(){const fed=Math.min(this.animals,this.feed),eggs=add(this.eggs,fed);for(const p of this.plots){if(!p)continue;const c=this.crops.find(c=>c.id===p.crop)!;if(p.watered||this.weather==='rain')p.growth=Math.min(c.days,p.growth+1);p.watered=false;}this.feed-=fed;this.eggs=eggs;this.day++;this.weather=this.rng.next()<.25?'rain':'sun';this.plots=this.plots.map(p=>{if(!p)return null;const c=this.crops.find(c=>c.id===p.crop)!;return c.season===0||c.season===this.season?p:null;});}
}
