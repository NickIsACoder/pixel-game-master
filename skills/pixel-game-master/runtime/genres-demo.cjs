/** Generate real deterministic examples, never overwrite a previous output folder. */
const fs=require('node:fs'),path=require('node:path');
const {FootballClub,generatePuzzle,replay,Shop,RPG,Farm,City}=require('./dist/genres');
function run(seed=42){
 const players=['GK',...Array(4).fill('DF'),...Array(4).fill('MF'),...Array(2).fill('FW')].map((role,i)=>({id:`p${i}`,role,skill:55+i,fitness:100,age:22+i%7,wage:2,value:30}));
 const club=new FootballClub('club',players,1000,[{id:'rival',rating:58},{id:'town',rating:65},{id:'east',rating:70}],seed);club.select(players.map(p=>p.id),{DF:4,MF:4,FW:2});while(club.playNext())club.rest();
 const puzzles=Array.from({length:60},(_,i)=>({level:i+1,...generatePuzzle(24+2*Math.floor(i/20),20+2*Math.floor(i/20),Math.min(12,3+Math.floor(i/6)),(seed+i)>>>0)}));if(!puzzles.every(p=>replay(p.board,p.solution)))throw Error('unverified puzzle');
 const shop=new Shop(2000,[{id:'tea',price:12,ingredients:{leaf:1},researchCost:0},{id:'milk',price:22,ingredients:{leaf:1,milk:1},researchCost:80}],seed);shop.restock('leaf',90,2);shop.restock('milk',90,3);shop.research('milk');shop.hire();shop.expand();shop.expand();shop.franchise();const days=[];for(let i=0;i<7;i++){shop.openDay();for(const o of shop.snapshot().orders)shop.serve(o.id);shop.closeDay();days.push(shop.snapshot());}
 const rpg=new RPG(seed);rpg.equip({id:'sword',power:9,cost:10});const combat=[];rpg.encounter({id:'slime',hp:25,attack:3,defense:1,xp:25,gold:12,drop:'gel'});while(rpg.snapshot().foe){combat.push(rpg.turn(rpg.snapshot().mp>=3?'skill':'attack'));}
 const farm=new Farm(8,200,[{id:'turnip',days:2,seedCost:4,sellPrice:10,season:1}],seed);farm.buyChicken();farm.buyFeed(4);for(let i=0;i<8;i++)farm.plant(i,'turnip');for(let d=0;d<3;d++){for(let i=0;i<8;i++)farm.water(i);farm.nextDay();}for(let i=0;i<8;i++)farm.harvest(i);farm.sell('turnip',8);farm.sellEggs(3);
 const city=new City(12,12,500);for(let y=0;y<10;y++)city.place('road',0,y);city.place('power',1,1);city.place('house',1,4);city.place('house',1,6);city.place('shop',1,8);city.nextDay();
 return {seed,football:{state:club.snapshot(),table:club.table()},puzzles,shop:{days,final:shop.snapshot()},rpg:{combat,state:rpg.snapshot()},farm:farm.snapshot(),city:{state:city.snapshot(),services:city.service()}};
}
if(require.main===module){const dest=process.argv[2];if(!dest)throw Error('usage: node genres-demo.cjs <new-output-folder> [seed]');const seed=process.argv[3]===undefined?42:Number(process.argv[3]);const data=run(seed);fs.mkdirSync(path.resolve(dest),{recursive:false});for(const [k,v] of Object.entries(data))fs.writeFileSync(path.join(dest,k+'.json'),JSON.stringify(v,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({seed,footballMatches:data.football.state.matches.length,verifiedPuzzles:data.puzzles.length,shopSold:data.shop.final.sold,rpgLevel:data.rpg.state.level,farmCash:data.farm.cash,cityPopulation:data.city.services.population}));}
module.exports={run};
