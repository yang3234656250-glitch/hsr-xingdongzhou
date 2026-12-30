/* node tools/axis398ai.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    globalThis.inspect={byId,marks,actions,doBreak,atkAct,moonAttack398,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,wave397,xqAt,enemySlots,rage398,hunger398})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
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
const theatre=(suffix="",on=true)=>[
  ["昔在、今在、永在的剧目"+suffix,1,{phs:suffix?"500,60000,70000":"500,60000",figure397:"x1",edict398:on}],
  ["「同音共律的来日」"+suffix,1,{eatk:100}],
  ["「醉于盛会的此刻」"+suffix,1,{eatk:100}],
  ["「身陷樊笼的往昔」"+suffix,1,{eatk:100}]
];
const advance=p=>p.hurtEnemy(p.byId.x1,550,p.byId.a);
const time=r=>r.r.actions.filter(x=>x.event398).map(x=>Math.round(x.t*100)/100);
for(const suffix of ["","（完整）"]){
 const seq=theatre(suffix),s=suffix?80:70;
 const z=test(seq,advance,null,5,true);
 eq(time(z),[0],"宣诫立即行动");
 eq(z.r.log.some(x=>x.t===0 && x.text.includes("往昔") && x.text.includes(suffix?"−300":"−200")),true,"往昔群攻倍率");
 eq(z.x0.turns,0,"事件不占首领回合");
 eq(z.x1.turns,2,"来日最先双动");
 eq(z.x2.turns,0,"此刻等待");
 eq(z.x3.turns,0,"往昔等待");
 eq(time(test(theatre(suffix,false),advance,null,150)),[],"旧方案不变");
 eq(time(test(seq,null,null,150)),[],"一阶段未创建");
 const later=test(seq,p=>{advance(p);p.doBreak(p.byId.x3,p.byId.a,"物",60);p.byId.x3.frozen=true;},null,50);
 eq(time(later),[Math.round(2500/s*100)/100],"击破延后计时");
 eq(!!later.x3.broken||!!later.x3.frozen,false,"宣诫解除控制及击破");
 eq(time(test(seq,advance,null,165)),[0,Math.round(10000/s*100)/100],"宣诫周期");
}
eq(time(test(theatre("（完整）"),p=>{advance(p);p.hurtEnemy(p.byId.x1,62000,p.byId.a)},null,195)),[0,125,187.5],"三阶段两条宣诫");
const normal="黑潮斗将",elite=normal+"（错误）";
for(const [m,q] of [[normal,[569,570,571,571,571,572]],[elite,[569,933,571,571,572]]]){
 const z=test([[m,1,{duel398:true,waitCharge:true}]],null,null,100*q.length+5);
 eq(z.actions.map(x=>x[2]),q.map(k=>MON.sk[k].n),"决斗轮转 "+m);
 eq(test([[m,1,{duel398:true,seq:[571]}]]).actions.map(x=>x[2]),["力拔云石","力拔云石"],"自编优先");
}
const w="玄爪狼卒",wolf="蚀月狼卒",king="步离战首•呼雷", clock="蕉研组的筑梦蕉师（完整）";
let z=test([[w,1,{moon398:true}]],null,null,601);
eq(z.p.spdOf(z.x0),130,"普通月狂速度");
eq(z.p.get().hunger398,0,"嗜血达上限归零");
z=test([[w,1,{moon398:true}]],null,null,701);
eq(time(z),[695.24],"倒计时基础速度105");
eq(z.p.spdOf(z.x0),100,"倒计时到期清除");
const six=p=>{for(let i=0;i<6;i++)p.moonAttack398(p.byId.x0)};
z=test([[wolf,1,{moon398:true,moonSpd398:50}],[king,1,{spd:1,base:1}]],p=>{six(p);p.hurtEnemy(p.byId.x0,900,p.byId.a)},null,125);
eq(z.actions.map(x=>x[1]),[100,100],"呼雷强化双动");
eq(z.x0.ehc,900,"蚀月狼卒攻击后治疗");
z=test([[wolf,1,{moon398:true}],[king,1,{spd:1,base:1}]],p=>{six(p);p.doBreak(p.byId.x0,p.byId.a,"物",60)},null,2);
eq(!!z.x0.doubleNow396,false,"击破移除月狂");
eq(test([[wolf,1]],six,null,2).p.get().rage398,null,"不开关不模拟");
const strikes=n=>p=>{for(let i=0;i<n;i++)p.atkAct(p.byId.a,false,"basic")};
eq(test([[clock,1,{clockHits398:"2"}]],strikes(1),null,105).actions[0][2],MON.sk[1151].n,"少一次不切换");
eq(test([[clock,1,{clockHits398:"2"}]],strikes(2),null,212).actions.map(x=>x[2]),[MON.sk[1152].n,MON.sk[1147].n],"受击换频道");
eq(test([["蚕食者之影",1,{shadow398:true}]],null,null,510).actions.map(x=>x[2]),[865,866,867,868,866].map(k=>MON.sk[k].n),"普通影循环");
const ge="杰帕德（幻象）（与布洛妮娅）";
for(const enhanced of [false,true]){
 const z=test([[ge,1,{seq:[1402],ice1402398:"a",gepUp397:enhanced}]],null,null,110);
 eq(z.a.ccLock397??"",enhanced?"冻结":"","极寒瀑流仅强化冻结");
}
console.log(JSON.stringify({checks,failures:[]}));
