/* node tools/axis399audit.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,doFua,beastStatus,actions,edbAll,castOther,ultMarks,bounceHits,onAction,hitEns,dotRecs,weakSet,getCut:()=>lastCut,apply,fx,cut397,doBreak,teamFire,negOf,hasWk,toughHit,attackable,swRe,swU,settleDmg,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,dbSnap,shAmt,healAmt,endTurn,stNow,statVal,shOf,shAbsorb});\nif(globalThis.phase2){endBar(byId.x0,byId.a);marks.length=0;}\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,dmgCalc,dmgEntry,dmgOf,fuaDmgOf,ultDmgOf,STG};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,dmgCalc,dmgEntry,dmgOf,fuaDmgOf,ultDmgOf,STG}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}

function team(names=["霜晶造物"],dg={},id=1104) {
 const units=["a","b",...names.map((_,i)=>"x"+i)].map((id,i)=>({
    id,name:id,kind:i<2?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300,ehp:10000
 }));
 set({...structuredClone(init),cycles:3,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false,eHp:true,...dg}});
 const [a,b]=units;applyDb(a,id);applyDb(b,1009);
 names.forEach((n,i)=>{const u=units[i+2]; if(n) {applyMon(u,MON.m.findIndex(m=>m.n===n));assert.equal(u.mon,n);}u.ehp=10000});
 return units;
}
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.x0,t.byId.x1,t.byId.x2);try{return simulate()}finally{delete ctx.probe}}



function exact(x){return Math.round(x*1e6)}
const run=(pos,id=1004)=>{
 const [a,b,...rest]=team(Array.from({length:5},(_,i)=>i===pos?"「所有或一无所有」":"银鬃近卫"),{strict399:true,noBrk:true},id);
 Object.assign(a,{atk:3000,spd:110,act:"skill",autoUlt:false});b.spd=10;for(let e of rest){e.ehp=1e8;e.spd=1;e.dice=false;}rest[0].ehp=1;get().cycles=1;
 const r=simulate(true);
 const paid=r.actions[0].paid399;
 eq(exact(dmgOf(r.actions[0],a).total),exact(paid.total),"展示值与逐段实付一致");
 return paid;
};
for(const id of [1004,1009,8005]){
 const clean=run(-1,id),unit=clean.total/5;
 eq(clean.hits,[1,1,1,1,1],"首击击杀后余段重选");
 for(const pos of [1,2,3,4]){
   const paid=run(pos,id);
   eq(paid.hits,[0,1,2,3,4].map(i=>i===pos?0:1),"免伤目标不计入实付段数 "+id+"/"+pos);
   eq(exact(paid.total),exact(4*unit),"其他四段金额不因免伤而降低 "+id+"/"+pos);
   eq(paid.tw.map(x=>[x[0],exact(x[1]*paid.total)]),[0,1,2,3,4].filter(i=>i!==pos).map(i=>["x"+i,exact(unit)]),"新目标沿用自己应得的单段伤害");
 }
}
for(const strict399 of [false,true])for(const plan of ["10","*0"]){
 const [u,b,x]=team(["渊兽原体"],{strict399,seed399:42},1305);
 x.beastHit=true;u.fuaPlan397=plan;u.fuaRate399=100;
 probe((t,a,b,x)=>{
  a.beastSource=x.id;t.beastStatus(x,1235,[a]);eq(a.beastParalyzed,true,"圣餐转为麻痹");
  const trigger=()=>{a.lastAct="skill";for(let e of t.fx(a,"skill").filter(e=>e.type==="fua"))t.apply(e,a,a.color);t.settleDmg();};
  const count=()=>t.marks.filter(m=>m.label==="追击").length;
  trigger();t.doFua(a,a.color,"直接触发");t.settleDmg();
  eq(count(),0,"麻痹期间普通和直接追击均不触发");eq(x.ehc,10000,"未产生追击扣血");
  delete a.beastParalyzed;trigger();eq(count(),1,"解除麻痹才读取第一个手选或种子判定");
  const hp=x.ehc;eq(hp<10000,true,"正常追击有扣血");t.settleDmg();t.settleDmg();trigger();
  eq(count(),1,"第二位为0，禁止再次追击");eq(x.ehc,hp,"重复结算无额外扣血");
 });
}
for(const name of ["「哲学的胎儿」星期日","「齐响诗班」神主日"])for(const manual of ["","火"]){
 const [u,b,x]=team([name],{strict399:true},1405);x.monWeak=manual;
 probe((t,a,b,x)=>{
  x.ph=1;eq(t.edbAll().w[x.id],manual||"火雷虚","前两阶段沿用初始值");
  x.ph=2;const snap=t.edbAll();
  eq([...t.weakSet(x)].sort(),[...snap.w[x.id]].sort(),"第三阶段弱点与伤害快照一致");
  eq(snap.w0[x.id],manual||"火雷虚","初始弱点不受第三阶段状态影响");
 });
}
console.log("axis399audit",checks,"checks passed");
