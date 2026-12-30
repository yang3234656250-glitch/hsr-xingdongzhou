/* node tools/axis396g1.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    return probe({byId,marks,edbAll,doFua,dotRecs,apply,fx,atkAct,onAction,teamFire,dbSnap,sp:()=>sp});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},dmgCalc,dmgEntry,dmgOf,fixG1,sword396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,dmgCalc,dmgEntry,dmgOf,fixG1,sword396}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}

function team(id,eid=0,lc=0,lcR=1){
 const units=["a","x","y","z","w","v"].map((id,i)=>({
    id,name:id,kind:i===0?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300
 }));
 set({...structuredClone(init),cycles:5,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false}});
 const a=units[0];applyDb(a,id);
 Object.assign(a,{eid,lc,lcR,startE:0,autoUlt:false,act:"skill"});
 applyEquip(a);
 return a;
}
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.x);simulate();}
const rounded=n=>Math.round(n*1e7)/1e7;
const calc=(u,k,r={})=>dmgCalc(u,dmgEntry(u,k),{db:[],edb:[],...r});
for(const le of [false,true]){
 const u=team(1224);
 u.xr={marchPlus:le};u.xrn={marchPlus:9};
 eq(rounded(calc(u,"b2").v/dmgEntry(u,"b2").v),le?2:1,"三月七强化普攻");
 eq(rounded(calc(u,"b2",{sts:["段数+2"]}).v/dmgEntry(u,"b2").v),rounded((le?8:5)/3),"终结技与最多三段额外攻击");
}
for(const [eid,p] of [[0,50],[5,55]]){
 const a=team(1209,eid,23012,1), ice=a.effects.find(e=>e.bk==="yanIce");
 eq([ice.value,ice.off],[p,true],"彦卿冻结默认关闭");
 a.effects=a.effects.filter(e=>e.bk!=="dream"&&e.bk!=="yanIce");
 fixG1(get());fixG1(get());
 eq(a.effects.filter(e=>["yanIce","dream"].includes(e.bk)).map(e=>e.value),[36,p],"迁移只补一次");
 a.effects.find(e=>e.bk==="yanIce").off=false;
 a.effects.find(e=>e.type==="fua" && e.trigger==="atk").off=false;
 probe((t,u,x)=>{
   u.lastAct="basic";t.atkAct(u,false,"basic");eq(!!x.frozen,false,"无智剑不追击");
   u.lastAct="skill";t.atkAct(u,false,"skill");eq(!!x.frozen,true,"追击冻结");
 });
}
for(const r of [1,2,3,4,5]){
 const a=team(1206,0,23012,r);
 const lc=a.effects.find(e=>e.bk==="dream");
 eq([lc.value,lc.off,lc.cdT],[30+r*6,true,3],"如泥酣眠档位和冷却");
 lc.off=false;
 probe((t,u)=>{
   const check=()=>u.buffs.some(b=>b.st==="cr");
   u.turns=1;u.lastAct="ult";t.teamFire("atk",u);eq(check(),false,"终结技不触发");
   u.lastAct="skill";t.teamFire("atk",u);eq(check(),true,"战技触发");
   u.buffs=[];u.turns=3;t.teamFire("atk",u);eq(check(),false,"未过三回合");
   u.turns=4;t.teamFire("atk",u);eq(check(),true,"冷却结束");
 });
}
for(const e of [false,true]){
 const a=team(1312);a.effects.find(x=>x.bk==="mishaMore").off=!e;
 probe((t,u)=>{
  u.cnt=0;for(const x of t.fx(u,"ult"))if(x.frz)t.apply(x,u,u.color);
  eq(["x","y","z"].map(k=>!!t.byId[k].frozen),[true,e,false],"米沙三段仅分至首两名");
 });
 const l=team(1111,6);l.xr={fz:e};
 probe((t,u,x)=>{
  const apply=k=>t.fx(u,k).filter(a=>a.type==="dot"||a.type==="dotx").forEach(a=>t.apply(a,u,u.color));
  apply("skill");apply("ebasic");
  eq(rounded(t.dotRecs.at(-1).mult/t.dotRecs[0].mult),rounded((e?36:24)/88.4),"卢卡六魂按粉碎斗志开关");
 });
}
for(const n of [2,3]){
 const a=team(1305);
 a.effects.find(e=>e.type==="fua"&&e.trigger==="skill"&&e.off).off=false;
 probe((t,u,x)=>{
  x.dots=Array.from({length:n},(_,i)=>({key:String(i),k:"裂伤"}));
  for (const e of t.fx(u,"skill")) if(e.type==="fua") t.apply(e,u,u.color);
  eq(t.marks.filter(m=>m.label==="追击").length,1,"真理医生天赋只追击一次");
 });
}
{
 const a=team(1101,1);a.effects.find(e=>e.eq==="e1"&&e.type==="sp").off=false;
 probe((t,u)=>{
  const e=t.fx(u,"skill").find(e=>e.eq==="e1"&&e.type==="sp");
  const before=t.sp();
  for(let turn=1;turn<=3;turn++){u.turns=turn;t.apply(e,u,u.color);eq(t.sp()-before,turn===3?2:1,"战技点返还冷却一回合");}
 });
}
{
 const a=team(1206), rec={ebk:true,db:[["rx","sush",1]]};
 sword396(a,rec);eq(rounded(rec.sword396.js2),0.0375,"额外判定依次叠层");
 const first=calc(a,"s",rec).xr.parts[0].amt;
 for(let i=0;i<5;i++) sword396(a,{ebk:true,db:rec.db});
 const end={ebk:true};sword396(a,end);
 eq(rounded(calc(a,"s",end).xr.parts[0].amt/first),1.25,"剑势最多十层");
 const b=team(1206);sword396(b,{ebk:false});const r={ebk:false};sword396(b,r);eq(rounded(r.sword396.js),0.00825,"非击破按33%期望");
}
console.log("第1组通过",checks,"项");
