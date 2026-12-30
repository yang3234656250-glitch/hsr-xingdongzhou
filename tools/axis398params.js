/* node tools/axis398params.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    globalThis.inspect={byId,marks,actions,doBreak,atkAct,addPunch,madSkill398,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,wave397,xqAt,enemySlots,pool})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
const init=structuredClone(get());

const dummy="霜晶造物",boss="可可利亚，虚妄之母",add="无尽寒冬之槊";
function test(rows,initCase=null,waveCase=null,end=250,eHit=true,startPunch=0){
 const a={id:"a",name:"a",kind:"ally",hp:10000,def:0,spd:1,base:100,effects:[]};
 const units=[a,...rows.map(([name,wave397,opt],i)=>{
  let z={id:"x"+i,kind:"enemy",effects:[]};
  applyMon(z,MON.m.findIndex(m=>m.n===name));assert(z.mon,name);
  return Object.assign(z,{wave397,spd:100,base:100,opening:0,ehp:1000,atkWho:"rot"},opt);
 })];
 set({...structuredClone(init),aha:{...init.aha,startPunch},cycles:1,c0:end,cn:100,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false,eHp:true,eHit}});
 ctx.initCase=initCase;ctx.waveCase=waveCase;
 const r=simulate(),p=ctx.inspect;
 return {p,...p.byId,r,current:p.get().wave397,at:p.get().t,actions:r.actions.map(x=>[x.uid,Math.round(x.t),x.eskill]),live:p.attackable().map(x=>x.id),flags:Object.values(p.byId).filter(x=>x.kind==="enemy").map(z=>[z.id,z.gone,z.waitWave397,z.smwW,z.ehc,z.ph,z.spawnedBy,z.isPlay397,z.dollBoss397]),marks:r.marks.filter(x=>["登场","波次登场","召唤"].includes(x.label)).map(x=>[x.uid,x.t,x.label])}
}
const kill=({killEnemy,byId:z})=>killEnemy(z.x0,z.a);
let checks=0;
function eq(actual,expected,label) {
 assert.deepEqual(JSON.parse(JSON.stringify(actual)),expected,label);
 checks++;
}

function fight(k,extra={},end=110,initCase=null,n=0){
 const m=MON.m.find(x=>x.k?.includes(k));
 return test([[m.n,1,{seq:[k],eatk:100,...extra}]],initCase,null,end,true,n);
}
for(const [k,hits,total] of [[344,4,4000],[558,4,9000],[574,10,400],[836,10,600],[842,10,600],[1340,10,400],[730,4,1440],[734,4,800],[737,4,1200]]) {
 const r=fight(k,{segments398:true});
 eq(Math.round(r.a.hc),10000-total,"分段合计 "+k);
 eq(r.r.log.filter(x=>x.uid==="a" && x.text.includes("受到")).length,hits,"实际段数 "+k);
}
for(const k of [136,1271]) {
 const z=fight(k,{sun398:true,heatUnit398:10});
 eq(z.x0.heatNow398,42,"首次升温");
 eq(Math.round(z.a.hc),9764,"温度影响伤害");
 eq(Math.round(z.a.dist),9906,"按填写的换算值推条");
 eq(Math.round(fight(k,{sun398:true}).a.dist),9900,"留空不推条");
}
const mad="「哲学的胎儿」疯狂";
function simulateMad(end,n,initCase=null){
 return test([[mad,1,{mad398:true,eatk:100}]],initCase,null,end,true,n);
}
let z=simulateMad(510,0);
eq(z.actions.map(x=>x[2]),[1262,1263,1262,1263,1264].map(k=>MON.sk[k].n),"疯狂 AI");
eq(z.x0.madPoints398,210,"疯狂点成长");
eq(Math.round(z.a.hc),7840,"领先方增伤及强化普攻");
z=simulateMad(151,50);
eq(z.actions.map(x=>x[1]),[100,150],"超过笑点在自身回合提前");
eq(z.x0.madPoints398,140,"落后时获得量翻倍");
z=simulateMad(1,0,p=>{p.addPunch(50,"平局");p.addPunch(1,"反超");p.addPunch(2,"保持领先")});
eq(Math.round(z.a.dist),5000,"我方反超只拉一次");
eq(simulateMad(1,0,p=>p.addPunch(50,"相等")).a.dist,10000,"同分不触发");
z=simulateMad(205,0,p=>p.hurtEnemy(p.byId.x0,350,p.byId.a));
eq(z.actions.map(x=>[x[1],x[2]]),[[0,1263],[100,1262],[200,1263]].map(([t,k])=>[t,MON.sk[k].n]),"失血插入并进入强化");
eq(z.x0.turns,2,"插入不占自然回合");
z=simulateMad(1,0,p=>{p.byId.x0.secondCry398=true;p.hurtEnemy(p.byId.x0,350,p.byId.a)});
eq(z.actions.map(x=>x[2]),[MON.sk[1264].n],"混沌狂乱时插入大招");
eq(Math.round(z.a.hc),9040,"插入大招群攻");
eq(simulateMad(1,0,p=>p.hurtEnemy(p.byId.x0,349,p.byId.a)).actions.length,0,"阈值前不施放");
const partner=(k,initCase=null,end=110)=>test([[MON.m.find(x=>x.k?.includes(k)).n,1,{seq:[k],clean398:true,theory398:true,assist396:"x1",eatk:1}],[dummy,1,{spd:80,eatk:1}]],initCase,null,end,true);
for(const k of [367,370]) {
 const z=partner(k,p=>{p.byId.x1.frozen=true;});
 eq(z.x1.frozen,false,"作战再部署解冻");
 eq(z.actions[1][1],100,"立即行动");
 eq(z.r.marks.some(x=>x.label==="作战再部署净化"),true,"净化已记录");
}
eq(partner(489,p=>p.hurtEnemy(p.byId.x1,800,p.byId.a)).x1.ehc,700,"潜能实现恢复一半上限");
z=partner(494,null,129);
eq(z.x1.turns,2,"永久风行不递归触发");
eq(z.x1.ehc,600,"两次施放各失去 20%");
console.log({checks});
