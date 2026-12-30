/* node tools/axis398audit.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace("      const go = (d, uid, en1) => {","      globalThis.swCut=swCut; const go = (d, uid, en1) => {").replace("    return { actions, marks, END, punch","    globalThis.finalU=U;return { actions, marks, END, punch").replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,apply,fx,cut397,doBreak,teamFire,negOf,hasWk,toughHit,attackable,swRe,swU,settleDmg,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,dbSnap,shAmt,healAmt,endTurn,stNow,statVal,shOf,shAbsorb});\nif(globalThis.phase2){endBar(byId.x0,byId.a);marks.length=0;}\n"+loop)+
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


for(const [id,n] of [[1003,3],[1005,1],[1220,0]])for(const lock of ["冻结","禁锢","纠缠","缠禁"]){
 team(["银鬃近卫"],{eHp:false},id);
 probe((t,a,b,x)=>{
   a.cnt=n; a.ccLock397=lock;
   const hit=()=>t.teamFire("atk",b);
   const count=()=>t.marks.filter(m=>m.uid==="a" && m.label==="追击").length;
   hit();eq(count(),0,lock+" 中不追击 "+id);
   if(n)eq(a.cnt,n,"未发动不能扣充能 "+id);
   delete a.ccLock397;hit();eq(count(),1,"解除后保留追击次数 "+id);
   if(n)eq(a.cnt,0,"实际发动才扣充能 "+id);
 });
}
for(const exists of [false,true]){
 const [a,b,x]=team(["银鬃近卫"],{eHp:false},1103);
 a.eid=4;applyEquip(a);Object.assign(x,{pick398:1002040,check398:"0/0/10,100/0/10"});
 probe((t,u,v,z)=>{
  const skill=t.fx(u,"skill").find(e=>e.type==="dot");
  if(exists){z.check398="";t.apply({...skill,target:z.id},u,u.color);z.check398=x.check398;}
  const ult=t.fx(u,"ult").filter(e=>e.type==="dot");
  eq(ult.map(e=>e.mode),["ext","new"],"希露瓦大招两条效果");
  for(const e of ult)t.apply({...e,target:z.id},u,u.color);
  eq(z.roll398||0,exists?0:1,"仅新施加判定一次");
  eq((z.dots||[]).length,exists?1:0,"延长和新增互斥");
  if(exists)eq(z.dots[0].left,+skill.duration+2,"延长不消耗判定");
 });
}
{
 const [a,b,x]=team(["银鬃近卫"],{eHp:false},1210);
 a.eid=2;applyEquip(a);Object.assign(x,{pick398:1002040,check398:"0/0/10,100/0/10"});
 probe((t,u,v,z)=>{
  const fx=t.fx(u,"skill").filter(e=>e.type==="dot"&&e.target==="efirst"&&e.mode!=="pct");
  eq(fx.map(e=>e.mode),["has","hasn"],"桂乃芬 E2 两个互斥分支");
  for(let turn=0;turn<2;turn++){
   for(const e of fx)t.apply({...e,target:z.id},u,u.color);
   eq(z.roll398,turn+1,"桂乃芬每次战技主目标只判定一次");
   eq((z.dots||[]).length,turn,"桂乃芬按实际判定结果施加灼烧");
  }
 });
}
{
 const [a,b,x]=team(["银鬃近卫"],{eHp:false},1103);
 Object.assign(x,{pick398:1002040,check398:"0/0/10,坏,0/0/0"});
 probe((t,u,v,z)=>{
   const e=t.fx(u,"skill").find(e=>e.type==="dot");
   for(const id of ["one","two","three"])t.apply({...e,target:z.id,bk:id},u,u.color);
   eq(z.roll398,3,"无效输入只影响当前位");
   eq(z.dots.map(d=>d.key),["a:two"],"恢复原命中且不吞后续有效判定");
 });
}
console.log("TV398 检定及受控追击通过",checks,"项");
