/* node tools/axis396weak.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    return probe({byId,marks,edbAll,apply,fx,atkAct,onAction,teamFire,dbSnap,onAha,fireAll,castOther,useSP,sp:()=>sp,pool:()=>pool,weakSet});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},dmgCalc,dmgEntry,dmgOf};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,dmgCalc,dmgEntry,dmgOf}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}

function team(id,eid=0){
 const units=["a","b","x","y","z","w","v"].map((id,i)=>({
    id,name:id,kind:i<2?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300,wks:"冰火雷"
 }));
 set({...structuredClone(init),cycles:5,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false}});
 const a=units[0];applyDb(a,id);
 Object.assign(a,{eid,startE:0,autoUlt:false,act:"skill"});
 applyEquip(a);
 applyDb(units[1],1312);
 return a;
}
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.x);simulate();}
for (const order of ["","火火","火物冰风雷量虚"]){
 const a=team(1405);a.anaOrder=order;
 probe((t,u,b,x)=>{
   const val=k=>t.dbSnap(u,x).filter(e=>e[0]===k).reduce((s,e)=>s+e[2],0);
   eq(Math.round(val("defIg")),order.length===7?12:28,"未填全保留旧假设");
   const before=val("dmg");t.atkAct(u,false,"skill");
   eq(["x","y","z","w","v"].map(id=>t.weakSet(t.byId[id]).size),order.length===7?[5,4,4,4,3]:[3,3,3,3,3],"那刻夏按弹射实际命中次数植入");
   if(order.length===7){
     eq(x.wk.map(w=>[w.el,w.left]),[["物",3],["风",3]],"跳过已有弱点");
     eq(Math.round(val("defIg")),20,"五个弱点无视20%防御");
     eq(Math.round(val("dmg")-before),30,"五个弱点达到揭露");
   }
 });
}
for(const mode of ["","now","next"]){
 team(1003);
 Object.assign(get().units[2],{mon:"王下一桶",bucketWhen:mode,wks:""});
 probe((t,u,b,x)=>{
  x.tcur=300;const hp=x.tcur;
  t.atkAct(u,false,"basic");
  eq(hp-x.tcur,mode==="next"?0:30,"首次削韧时点 "+mode);
  t.atkAct(u,false,"basic");
  eq(hp-x.tcur,mode==="next"?30:60,"第二次削韧 "+mode);
  t.atkAct(b,false,"basic");
  eq((x.wk||[]).length,mode?2:0,"同属性不重复 "+mode);
 });
}
for(const enable of [false,true]){
 const a=team(1501,2);a.sparkPay=enable;
 probe((t,u,b)=>{
  const sp=t.sp();
  t.onAha();eq(u.sparkStock||0,enable?2:0,"欢愉技获得爆点");
  t.fireAll("ahaEnd");eq(u.sparkStock||0,enable?4:0,"二魂额外爆点");
  const count=b.cnt||0;
  t.onAction(u,"skill");
  eq(t.sp(),sp-(enable?0:1),"付费互动陷阱消耗");
  eq(u.sparkStock||0,enable?3:0,"消耗一个爆点");
  eq(b.cnt-count,1,"抵扣仍触发米沙");
  if(enable){
    t.castOther(u,"测试");eq(u.sparkStock,4,"终结技行迹获得爆点");
    t.apply({type:"elskill",id:"e",target:"self",value:20},u,u.color);
    eq(u.sparkStock,6,"回合外欢愉技");
  }
 });
}
console.log("弱点与爆点通过",checks,"项");
