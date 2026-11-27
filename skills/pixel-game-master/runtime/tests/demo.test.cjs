const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
test('standalone HTML script with simulated DOM: buttons, storage and portal',()=>{
 const html=fs.readFileSync(path.join(__dirname,'../demo/play.html'),'utf8'),script=html.match(/<script>([\s\S]*)<\/script>/)[1];
 const els={},store=new Map();let tick;
 const get=id=>els[id]??=( {textContent:'',innerHTML:'',disabled:false,getContext:()=>({fillRect(){}}),getBoundingClientRect:()=>({left:0,top:0,width:320,height:192})});
 vm.runInNewContext(script,{document:{getElementById:get},localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)},setInterval:f=>{tick=f;}});
 const click=id=>get(id).onclick();for(let i=0;i<3;i++){click('brew');click('sell');}assert.match(get('quest').textContent,/3\/3/);click('claimSales');assert.equal(get('claimSales').disabled,true);click('upgrade');click('claimUpgrade');assert.equal(get('claimUpgrade').disabled,true);click('save');click('next');assert.match(get('day').textContent,/2/);click('load');assert.match(get('day').textContent,/1/);get('map').onclick({clientX:152,clientY:104});for(let i=0;i<30;i++)tick();click('portal');assert.match(get('msg').textContent,/成功/);click('save');assert.equal(JSON.parse(store.get('pgm-v4-demo')).scene,'shop');click('portal');click('save');assert.equal(JSON.parse(store.get('pgm-v4-demo')).scene,'town');
});
