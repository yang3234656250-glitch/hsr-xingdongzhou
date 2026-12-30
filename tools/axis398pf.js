/* node tools/axis398pf.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    globalThis.inspect={byId,marks,actions,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,wave397,xqAt,enemySlots})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
const init=structuredClone(get());

const dummy="霜晶造物",boss="可可利亚，虚妄之母",add="无尽寒冬之槊";
function test(rows,initCase=null,waveCase=null,end=250){
 const a={id:"a",name:"a",kind:"ally",spd:1,base:100,effects:[]};
 const units=[a,...rows.map(([name,wave397,opt],i)=>{
  let z={id:"x"+i,kind:"enemy",effects:[]};
  applyMon(z,MON.m.findIndex(m=>m.n===name));assert(z.mon,name);
  return Object.assign(z,{wave397,spd:100,base:100,opening:0,ehp:1000,atkWho:"rot"},opt);
 })];
 set({...structuredClone(init),cycles:1,c0:end,cn:100,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false,eHp:true}});
 ctx.initCase=initCase;ctx.waveCase=waveCase;
 const r=simulate(),p=ctx.inspect;
 return {current:p.get().wave397,at:p.get().t,actions:r.actions.map(x=>[x.uid,Math.round(x.t),x.eskill]),live:p.attackable().map(x=>x.id),flags:Object.values(p.byId).filter(x=>x.kind==="enemy").map(z=>[z.id,z.gone,z.waitWave397,z.smwW,z.ehc,z.ph,z.spawnedBy,z.isPlay397,z.dollBoss397]),marks:r.marks.filter(x=>["登场","波次登场","召唤"].includes(x.label)).map(x=>[x.uid,x.t,x.label])}
}
const kill=({killEnemy,byId:z})=>killEnemy(z.x0,z.a);
let checks=0;
function eq(actual,expected,label) {
 assert.deepEqual(JSON.parse(JSON.stringify(actual)),expected,label);
 checks++;
}

const cards=JSON.parse(src.match(/const pfTable398=(.+);/)[1]);
eq(Object.keys(cards).length,48,"两期虚构各四层两侧三波");
eq(Object.values(cards).filter(x=>x.conflict).length,7,"差异名单");
for(const group of Object.values(cards)){
 eq(group.cards.length<=group.cap && group.cards.length>=5 && group.cards.every(z=>z.n===MON.m[z.i].n && z.hp397>0 && z.mid397!==8003060),true,"过滤集合体及逐位核对 "+group.waveID);
}
const rows=[[dummy,1,{pfWave398:1}],[dummy,1,{pfWave398:1}],[dummy,1,{pfWave398:1,pfReserve398:1}],[dummy,1,{pfWave398:1,pfReserve398:2}],[dummy,2,{pfWave398:2}],[dummy,2,{pfWave398:2,pfReserve398:1}]];
let result=test(rows);
eq(result.live,["x0","x1"],"只有首发参与");
eq(result.actions.map(x=>x[0]),["x0","x1","x0","x1"],"候补不行动");
result=test(rows,kill);
eq(result.live,["x2","x1"],"补入原位");
eq(result.marks.map(x=>x[0]),["x2"],"首次补位只触发一次");
result=test(rows,p=>{kill(p);p.killEnemy(p.byId.x1,p.byId.a);});
eq(result.live,["x2","x3"],"同次清场先补位后判定过波");
let seen=[];
ctx.atTurn=p=>{
 const ids=p.attackable().map(z=>z.id).join(",");
 if(!ids || seen.includes(ids))return;
 seen.push(ids);
 for(const z of p.attackable())p.killEnemy(z,p.byId.a);
};
result=test(rows,null,null,600);
eq(seen,["x0,x1","x2,x3","x4","x5"],"依次推进并清空有限队列");
eq(result.live,[],"不能循环");
eq(result.marks.map(x=>x[0]),["x2","x3","x4","x5"],"后波与补位互斥");
console.log("虚构有限补位通过",checks,"项");
