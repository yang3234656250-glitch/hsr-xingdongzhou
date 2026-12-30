/* node tools/axis398cutReview.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace("      const go = (d, uid, en1) => {","      globalThis.swCut=swCut; const go = (d, uid, en1) => {").replace("    return { actions, marks, END, punch","    globalThis.finalU=U;return { actions, marks, END, punch").replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,castOther,ultMarks,bounceHits,onAction,hitEns,dotRecs,weakSet,getCut:()=>lastCut,apply,fx,cut397,doBreak,teamFire,negOf,hasWk,toughHit,attackable,swRe,swU,settleDmg,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,dbSnap,shAmt,healAmt,endTurn,stNow,statVal,shOf,shAbsorb});\nif(globalThis.phase2){endBar(byId.x0,byId.a);marks.length=0;}\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,dmgCalc,dmgEntry,dmgOf,STG};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,dmgCalc,dmgEntry,dmgOf,STG}=ctx.axis;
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


const failures=[];
for(const [id,key,n,el,eid,cnt,cut,weak] of [
 [8005,"s",5,"虚",6,0,[90,15,15,15,15]],
 [8006,"s",1,"虚",0,0,[120]],
 [1004,"s",1,"虚",6,0,[90]],
 [1009,"s",5,"火",1,0,[45,15,15,15,15]],
 [1108,"s",5,"风",1,0,[45,15,15,15,15]],
 [1405,"s",1,"冰",0,0,[60],[5]],
 [1405,"s",3,"冰",0,0,[30,0,0],[3,1,1]],
 [1312,"u",1,"冰",0,0,[60]],
 [1312,"u",3,"冰",1,7,[90,60,60]],
 [1312,"u",5,"冰",0,0,[45,15,0,0,0]]
]){
 const [a,b,...rest]=team(Array(n).fill("银鬃近卫"),{eHp:false},id);a.bounceCut398=5;a.eid=eid;a.anaOrder="风量虚冰雷物火";applyEquip(a);
 for(const z of rest)Object.assign(z,{monWeak:el,tough:500,pick398:1002040,check398:"0/0/1,0/0/1,100/0/0,100/0/0,100/0/0,100/0/0,100/0/0,100/0/0"});
 if(id===1312)for(const e of a.effects)if(e.bk==="mishaMore")e.off=false;
 probe((t,u)=>{
  const ens=t.attackable();for(const x of ens)x.tcur=500;
  if(key==="u"){u.cnt=cnt;u.e=120;t.castOther(u,"test");}else t.atkAct(u,false,"skill");
  eq(ens.map(z=>500-z.tcur),cut,id+"逐段削韧 / 敌人数"+n);
  if(weak)eq(ens.map(z=>z.wk?.length||0),weak,"那刻夏先削韧再种弱点");
  if(id===1312){
   const expected=n===1?[3]:n===3?[5,4,4]:[2,1,0,0,0];
   try{eq(ens.map(z=>z.roll398||0),expected,"米沙每段冻结检定 / 敌人数"+n)}catch(e){failures.push([e.message,e.actual,e.expected])}
   try{eq(ens.map(z=>!!z.frozen),expected.map(k=>k>=3),"米沙第三段起冻结成功 / 敌人数"+n)}catch(e){failures.push([e.message,e.actual,e.expected])}
  }
 });
}
for(const id of [8005,1009,1405]){
 const [a,b,x,y]=team(["王下一桶","银鬃近卫"],{eHp:true},id);a.bounceCut398=5;a.anaOrder="风量虚冰雷物火";
 Object.assign(x,{bucketWhen:"now",tough:30});Object.assign(y,{monWeak:id===1405?"风":"虚火",tough:500});
 probe((t,u,v,x,y)=>{
  x.tcur=30;y.tcur=500;
  t.atkAct(u,false,"skill");
  eq(!!x.gone,true,"桶击破退场");
  try{eq(500-y.tcur,60,id+"桶退场后剩余四段转移到唯一目标")}catch(e){failures.push([e.message,e.actual,e.expected])}
  if(id===1405)try{eq(y.wk?.length,4,"那刻夏转移后植入弱点次数")}catch(e){failures.push([e.message,e.actual,e.expected])}
 });
}
assert.deepEqual(failures,[],"回归失败：[用例,实际,预期] "+JSON.stringify(failures));
console.log("axis398cutReview "+checks+" checks passed");
