// Seeded policy simulation against the actual V4 Game class, no third-party dependencies.
const {Game}=require('./dist/core');
const fs=require('node:fs');
const nat=(v,max)=>Number.isSafeInteger(v)&&v>=0&&v<=max;
function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};}
function simulate(spec){
 const {config,policies,days=30,runs=100,actionsPerDay=10,seed=42,currency='coin',target=200}=spec;
 if(!nat(days,365)||!days||!nat(runs,1000)||!runs||!nat(actionsPerDay,100)||!actionsPerDay||days*runs*actionsPerDay>2e6||!nat(seed,4294967295)||!nat(target,Number.MAX_SAFE_INTEGER)||typeof currency!=='string'||!/^[a-z][a-z0-9_-]{0,63}$/.test(currency)||['constructor','prototype'].includes(currency)||!Array.isArray(policies)||!policies.length||policies.length>12||days*runs*actionsPerDay*policies.length>2e6)throw Error('invalid simulation limits');
 const names=new Set(); const output=[];
 for(const policy of policies){
  if(typeof policy.name!=='string'||!policy.name||names.has(policy.name)||!Array.isArray(policy.actions)||!policy.actions.length||policy.actions.length>50)throw Error('invalid policy');names.add(policy.name);
  let total=0;for(const a of policy.actions){if(!['craft','upgrade','claim'].includes(a.type)||typeof a.id!=='string'||!nat(a.weight,10000)||!a.weight)throw Error('invalid action');const table=config[{craft:'recipes',upgrade:'buildings',claim:'quests'}[a.type]];if(!table||!Object.hasOwn(table,a.id))throw Error('unknown action ID');total+=a.weight;}
  const daily=Array.from({length:days},()=>[]),finals=[],targetDays=[];let attempts=0,blocked=0,zero=0,hit=0;const actionStats={};
  for(let r=0;r<runs;r++){
   const random=rng((seed+r)>>>0),g=new Game(config);let reached=(g.snapshot().bag[currency]??0)>=target?0:null;
   for(let day=1;day<=days;day++){
    for(let step=0;step<actionsPerDay;step++){
     let draw=random()*total;const a=policy.actions.find(x=>(draw-=x.weight)<0);const k=a.type+':'+a.id;const before=g.snapshot();const ok=g[a.type](a.id);const after=g.snapshot();
     if(!ok&&JSON.stringify(before)!==JSON.stringify(after))throw Error('failed action mutated state');
     if(Object.values(after.bag).some(v=>!nat(v,Number.MAX_SAFE_INTEGER)))throw Error('resource invariant violated');
     const st=actionStats[k]??(actionStats[k]={attempted:0,blocked:0});st.attempted++;attempts++;if(!ok){blocked++;st.blocked++;}
     if(reached===null&&(after.bag[currency]??0)>=target)reached=day;
    }
    const balance=g.snapshot().bag[currency]??0;daily[day-1].push(balance);g.advanceDay();
   }
   const end=g.snapshot().bag[currency]??0;finals.push(end);if(end===0)zero++;if(reached!==null){hit++;targetDays.push(reached);}
  }
  const pct=(a,p)=>{const b=[...a].sort((x,y)=>x-y);return b[Math.floor((b.length-1)*p)];};
  output.push({name:policy.name,attempts,blocked,blocked_ratio:blocked/attempts,zero_balance_final:zero,target_reached:hit,target_reached_ratio:hit/runs,target_day_median:hit?pct(targetDays,.5):null,final:{p10:pct(finals,.1),median:pct(finals,.5),p90:pct(finals,.9)},daily:daily.map((a,i)=>({day:i+1,p10:pct(a,.1),median:pct(a,.5),p90:pct(a,.9)})),actions:actionStats});
 }
 return {schema:1,seed,days,runs,actionsPerDay,currency,target,policies:output,limitations:['weighted random policies, not human behaviour or optimal play','no graphics, device performance, real-time or multiplayer simulation','blocked actions may be expected, not necessarily bugs']};
}
module.exports={simulate};
if(require.main===module){try{const [input,output]=process.argv.slice(2);if(!input||!output)throw Error('usage: node simulate.cjs scenario.json report.json');const report=simulate(JSON.parse(fs.readFileSync(input,'utf8')));fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n',{flag:'wx'});console.log(output);}catch(e){console.error(e.message);process.exitCode=1;}}
