/* node tools/axis398edict.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    globalThis.inspect={byId,marks,actions,doBreak,atkAct,runEdict398,danceTick398,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,wave397,xqAt,enemySlots,pool})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
const init=structuredClone(get());

const dummy="霜晶造物",boss="可可利亚，虚妄之母",add="无尽寒冬之槊";
function test(rows,initCase=null,waveCase=null,end=250,eHit=false){
 const a={id:"a",name:"a",kind:"ally",hp:10000,maxE:200,startE:0,def:0,spd:1,base:100,effects:[]};
 const units=[a,...["b","c","d"].map(id=>({...a,id,name:id})),...rows.map(([name,wave397,opt],i)=>{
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

function play(full,options={},init=null,end=2,eHit=true){
 const suf=full?"（完整）":"";
 const rows=[
  ["昔在、今在、永在的剧目"+suf,1,{phs:"500,60000",figure397:"x1",edict398:true,...options}],
  ["「同音共律的来日」"+suf,1,{seq:[563],eatk:100}],
  ["「醉于盛会的此刻」"+suf,1,{seq:[601],eatk:100}],
  ["「身陷樊笼的往昔」"+suf,1,{seq:[596],eatk:100}]
 ];
 return test(rows,p=>{p.hurtEnemy(p.byId.x1,550,p.byId.a);if(init)init(p)},null,end,eHit);
}
const hp=z=>["a","b","c","d"].map(id=>Math.round(z[id].hc));
const old=play(false);
eq(hp(old),[9800,9800,9800,9800],"关闭不附加效果");
const oldEnergy=old.d.e;
old.p.runEdict398(old.x0);
eq(old.d.e-oldEnergy,15,"宣诫回能一次");
const opts={danceSleep398:"*",danceType398:"风"};
let z=play(false,opts);
eq(hp(z),[9700,9700,9700,9700],"异梦增伤");
eq(z.a.ccLock397??"", "", "同次受击解除");
eq(z.r.marks.filter(x=>x.label==="异梦解除").length,4,"普通无两人限制");
eq(z.a.danceDots398[0].name,"荒宴醉","风状态");
eq(z.a.danceDots398[0].power,90,"风伤害");
const beforeTick=z.a.e;
z.p.danceTick398(z.a);
eq(z.a.hc,9610,"第一回合");
eq(z.a.e,beforeTick,"持续伤害不额外回能");
z.p.danceTick398(z.a);z.p.danceTick398(z.a);
eq(z.a.hc,9520,"只结算两回合");
eq(z.a.danceDots398.length,0,"移除状态");
z=play(true,{danceSleep398:"*",danceType398:"雷",danceAim398:"c"});
eq(hp(z),[9640,9640,9700,9700],"完整异梦上限两人");
eq(z.c.danceDots398[0].name,"欢宴罪","雷状态");
eq(z.a.danceDots398??[],[],"单独指定命中者");
z.p.danceTick398(z.c);
eq(z.c.hc,9550,"完整雷伤害");
z=play(false,{danceSleep398:"pick",dream398_d:true});
eq(hp(z),[9800,9800,9800,9700],"单独指定异梦");
for(const full of [false,true]){
 const z=play(full,{danceType398:"风"});
 for(let i=0;i<4;i++)z.p.runEdict398(z.x0);
 eq(z.a.danceDots398[0].n,full?1:3,"重复施加层数上限");
}
z=play(false,{danceType398:"雷风"});
z.p.runEdict398(z.x0);
eq(z.a.danceDots398.map(x=>x.el),["雷","风"],"风雷分开叠层");
z=play(false,{danceType398:"风"},p=>{p.byId.a.dist=80;},90);
eq(z.r.marks.filter(x=>x.label==="荒宴醉结算").length,1,"行动前自动结算");
eq(z.a.hc,9710,"行动前扣血");
z=play(false,{danceType398:"风"},p=>{p.byId.a.dist=80;p.byId.a.hc=250;},90);
eq(z.a.gone,true,"持续伤害致命");
eq(z.actions.some(x=>x[0]==="a"),false,"倒下不行动");
z=play(false,{danceType398:"风"},null,2,false);
eq(z.r.log.some(x=>x.text.includes("的攻击")),false,"关闭掉血");
console.log({checks});
