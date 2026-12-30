/* node tools/axis398clock.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    globalThis.inspect={byId,marks,actions,doBreak,atkAct,moonAttack398,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,tideClock397,wave397,xqAt,enemySlots,rage398,hunger398})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
const init=structuredClone(get());

const dummy="霜晶造物",boss="可可利亚，虚妄之母",add="无尽寒冬之槊";
function test(rows,initCase=null,waveCase=null,end=250,eHit=false){
 const a={id:"a",name:"a",kind:"ally",hp:10000,def:0,spd:1,base:100,effects:[]};
 const units=[a,...rows.map(([name,wave397,opt],i)=>{
  let z={id:"x"+i,kind:"enemy",effects:[]};
  applyMon(z,MON.m.findIndex(m=>m.n===name));assert(z.mon,name);
  return Object.assign(z,{wave397,spd:100,base:100,opening:0,ehp:1000,atkWho:"rot"},opt);
 })];
 set({...structuredClone(init),cycles:1,c0:end,cn:100,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false,eHp:true,eHit}});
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

const tide="蚀心影魔•浑流奔涌的腐坏者", sword="黑潮蚀刃（蚀心影魔）";
const options={tideAV397:50,tideAuto398:true,spd:1};
let snapshots=[],z=test([[dummy,1],[tide,1,{...options,rev:100,rv0:false}],[sword,1],[tide,2,{...options,tideAV397:120}],[sword,2]],
 p=>{p.byId.a.tideDebt397=80;kill(p)},p=>snapshots.push([p.get().tideClock397?.boss.id,p.get().tideClock397?.at,p.byId.a.tideDebt397??0]),145);

eq(snapshots,[["x3",120,0]],"强制切波时清空旧负载，新波拥有独立计时");
eq(z.r.marks.filter(x=>x.label==="负载清算").map(x=>[x.uid,x.t]),[["x3",120]],"上一波首领不能继续清算");

const t2=test([[tide,1,{...options,rev:100}],[sword,1],[dummy,1]],null,null,60);
eq(t2.marks,[["x0",0,"登场"],["x1",0,"登场"]],"秘技后登场先本体后随从");
eq(t2.r.marks.filter(x=>x.label==="负载清算").map(x=>x.t),[50],"秘技后清算");
const drama=[["昔在、今在、永在的剧目",1,{phs:"500,60000",figure397:"x1",edict398:true}],["「同音共律的来日」",1],["「醉于盛会的此刻」",1],["「身陷樊笼的往昔」",1],[dummy,2]];
const out=test(drama,p=>{p.hurtEnemy(p.byId.x1,550,p.byId.a);p.hurtEnemy(p.byId.x2,61000,p.byId.a)},null,180);

eq(out.current,2,"共享血转阶段后击倒");
eq(out.x0.edictTimes398??null,null,"终结宣诫队列");
eq(out.actions.map(a=>a.slice(0,2)),[["x4",100]],"下一波无提前行动或残留宣诫");
const six=p=>{for(let i=0;i<6;i++)p.moonAttack398(p.byId.x1);kill(p)};
const wolf="蚀月狼卒";
const out2=test([[dummy,1],[wolf,1,{moon398:true,rev:200,rv0:false}],[wolf,2]],six,null,120);
eq(out2.current,2,"月狂阶段强制切波");
eq([!!out2.x1.moonAuto398,!!out2.x1.moonPct398],[false,false],"旧波月狂属性清理");
eq(out2.actions.map(a=>a.slice(0,2)),[["x2",100]],"新波狼卒不继承月狂");
const skull="贪欢的神颅";
const multi=test([[skull,1,{feastAV398:"50"}],[wolf,1,{moon398:true}]],p=>{for(let i=0;i<5;i++)p.moonAttack398(p.byId.x1)},null,99);
eq(multi.r.marks.filter(x=>x.label==="月狂").map(x=>[x.uid,x.t]),[["x1",50]],"贪欢时刻的群攻算一次主动攻击");
const quiet=test([[skull,1,{feastAV398:"50"}],[wolf,1,{moon398:true}]],p=>{p.byId.a.domP="x0"},null,99);
eq(quiet.p.get().hunger398,0,"无命中不累计嗜血");
console.log("axis398clock",checks,"passed");
