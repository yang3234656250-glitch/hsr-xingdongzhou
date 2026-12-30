/* node tools/axis397wave.js index.html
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
const laterRev=[[dummy,1],[dummy,2],[dummy,2,{rev:100,xqS:100}]];
let result=test(laterRev);
eq(result.live,["x0"],"未切波只选中首波");
eq(result.actions.map(x=>x[0]),["x0","x0"],"候场的重生敌人不提前攻击");
eq(result.marks,[],"重生者不提前登场");
eq(result.flags[2].slice(1,3),[true,true],"保留候场标志");
ctx.atTurn=p=>{if(p.get().t>=100 && !p.byId.x0.gone)kill(p);};
result=test(laterRev,null,null,355);
eq(result.actions.filter(x=>x[0]==="x2").map(x=>x[1]),[200,300],"重生者从本波起点计时");
eq(result.marks.filter(x=>x[0]==="x2"),[["x2",100,"登场"]],"仅登场一次");
result=test([[dummy,1],[dummy,2],[dummy,2,{xq:true,xqS:200}]],null,null,260);
eq(result.actions.filter(x=>x[0]==="x2").map(x=>x[1]),[150,200,250],"第二波谐星荟萃计时");
ctx.atTurn=null;
result=test([[boss,1,{seq:[108]}],[add,1,{smw:true}],[boss,2,{seq:[108]}],[add,2,{smw:true}]],kill);
eq(result.actions.map(x=>x[0]),["x2","x2","x3"],"同名候场卡不跨波召唤");
eq(result.live,["x2","x3"],"召唤物可选");
eq(result.flags[1][1],true,"首波候场卡保持离场");
eq(result.flags[3][6],"x2","使用本波召唤者");
result=test([[dummy,1],["昔在、今在、永在的剧目",2,{figure397:"x2",phs:"500,600"}],["「同音共律的来日」",2]],kill,p=>p.hurtEnemy(p.byId.x2,225,p.byId.a));
eq(result.live,["x2"],"第二波剧目只选傀儡");
eq(result.flags.slice(1).map(z=>z[4]),[275,275],"第二波剧目共享血");
eq(result.actions.map(x=>x[1]),[91,91,182,182],"第二波司律双动");
result=test([[dummy,1],["兵戈扰攘的常胜军",2,{phs:"500,600"}]],kill,p=>p.hurtEnemy(p.byId.x1,510,p.byId.a));
eq(result.flags[1].slice(4,6),[600,1],"第二波转阶段不连穿");
eq(result.actions.map(x=>x[1]),[100,100,100,100,200,200,200,200],"二阶段四动");
const soul="勾魂摄魄的支配者",soulAdd="外宇宙之炎（勾魂摄魄的支配者）";
result=test([[soul,1,{soulPair397:true}],[soulAdd,1],[soul,2,{soulPair397:true}],[soulAdd,2]],kill,null,90);
eq(result.live,["x2","x3"],"支配者按本波重建同伴");
eq(result.flags[3][6],"x2","第二波配对归属");
eq(result.actions.map(x=>x[0]),["x3"],"旧波同伴不得被召回");
result=test([[dummy,1],[dummy,2],[dummy,3]],kill,p=>{if(p.get().wave397===2)p.killEnemy(p.byId.x1,p.byId.a);});
eq(result.live,["x2"],"波次即时连杀");
eq(result.actions.map(x=>x[0]),["x2","x2"],"第三波出招");
console.log(JSON.stringify({checks,failures:[]}));
