/* node tools/axis398field.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    globalThis.inspect={byId,marks,actions,doBreak,atkAct,glory398,spSpent,armorHit398,dbSnap,edbSnap,enemyHitRatio,enTp,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,wave397,xqAt,enemySlots,sp})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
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

const b="兵戈扰攘的常胜军",part="被征服者",spear="颁赐者，千军首，天谴之矛（兵戈扰攘的常胜军）";
const team=(n=1,on=true)=>[[b,1,{armor398:on,phs:"100000,100000",eatk:1}],...Array.from({length:n},()=>[part,1,{ehp:10000,eatk:1}])];
const next=p=>p.hurtEnemy(p.byId.x0,100001,p.byId.a);
let z=test(team(),p=>p.spSpent(2,p.byId.a),null,1);
eq(z.p.glory398(z.a),3,"本人荣耀");
eq(z.p.dbSnap(z.a).some(r=>r[0]==="cd"&&r[2]===6),true,"荣耀增暴伤");
eq([z.x0.plate398,z.x1.plate398],[12,9],"战甲初始层数");
eq(z.p.edbSnap(z.x0).some(r=>r[0]==="coreDR"&&r[2]===25),true,"本体减伤");
z=test(team(),p=>{p.spSpent(11,p.byId.a);p.armorHit398(p.byId.x0,p.byId.a)},null,1);
eq([z.x0.plate398,z.x0.ehc,z.x0.tcur,z.x0.dist,z.p.get().sp],[0,97000,1200,11000,2],"本体破甲");
z=test(team(),p=>{p.spSpent(11,p.byId.a);next(p)},null,1);
eq([z.x0.plate398,z.x1.plate398,z.p.glory398(z.a)],[49,15,1],"转阶段重置");
eq(z.p.enTp(z.x0),true,"本体百炼韧性保护");
z=test(team(),p=>{next(p);p.spSpent(48,p.byId.a);p.armorHit398(p.byId.x0,p.byId.a)},null,1);
eq([z.x0.plate398,z.x0.ehc,z.x0.tcur,z.x0.dist,z.p.get().sp,z.p.glory398(z.a)],[0,97000,480,15000,2,50],"本体百炼破甲");
eq(!!z.p.enTp(z.x0),false,"解除保护");
z=test(team(),p=>{next(p);p.killEnemy(p.byId.x1,p.byId.a)},null,1);
eq([z.x0.ehc,z.x0.tcur,z.p.get().sp,z.p.glory398(z.a)],[98000,1320,2,2],"致命攻击联动");
for(const n of [0,1,2,3,4]){
 z=test(team(n),next,null,110);
 eq(z.actions.filter(r=>r[0]==="x0").map(x=>x[2]),[273,275,277,279].map((k,i)=>MON.sk[k+(i>=4-n?1:0)].n),"四动百炼 "+n);
}
z=test([...team(3),[spear,1,{spd:1}]],next,null,1,true);
eq(z.p.enemyHitRatio(z.x4,1522),[9,9,1],"天谴随百炼数提高");
eq(test(team(1,false),next,null,1).x0.plate398??null,null,"默认旧队关闭");
console.log({checks});
