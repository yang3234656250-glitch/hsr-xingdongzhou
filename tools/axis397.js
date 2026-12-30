/* node tools/axis397.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace("      const go = (d, uid, en1) => {","      globalThis.swCut=swCut; const go = (d, uid, en1) => {").replace("    return { actions, marks, END, punch","    globalThis.finalU=U;return { actions, marks, END, punch").replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,apply,fx,cut397,doBreak,teamFire,negOf,hasWk,toughHit,attackable,swRe,swU,settleDmg,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\nif(globalThis.phase2){endBar(byId.x0,byId.a);marks.length=0;}\n"+loop)+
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

{
 const [a,b,x,y]=team(["银鬃近卫","银鬃射手"],{noBrk:true},1003);
 Object.assign(a,{atk:5000,spd:200,act:"basic"}); Object.assign(x,{ehp:1,wave397:1});Object.assign(y,{ehp:50000000,wave397:2,spd:100});
 get().units.splice(1,1);
 probe(t=>{eq(t.attackable().map(u=>u.id),["x0"],"未登场不能被选中");eq(t.edbAll().ord,["x0"],"伤害只打当前波");});
 const r=simulate(), waves=r.marks.filter(m=>m.label==="波次登场");
 eq(waves.map(m=>[m.t,m.uid]),[[50,"x1"]],"波次只登场一次");
 eq(r.actions.slice(0,4).map(u=>[u.uid,u.t]),[['a',50],['a',100],['a',150],['x1',150]],"保留我方行动条，新波次独立起跑");
 const cards=STG.flatMap(g=>g.f.flatMap(f=>f.h.flat(2))).filter(x=>x.hp397);
 eq(cards.length,368,"已匹配关卡的生命估算");eq(cards.every(z=>z.mid397&&z.hp397>0),true,"逐个关卡怪物编号");
 get().tv=396;migrateTpl(get());eq(get().tv>=397,true,"旧卡迁移");const snapshot=JSON.stringify(get());migrateTpl(get());eq(JSON.stringify(get()),snapshot,"幂等");
}
{
 const [a,b,x]=team(["末日歧途的盗火者"],{oAtk:true,oCutPts:100},1104); x.tough=60;
 eq(x.layers396,2,"盗火者默认两层");
 const r=simulate();eq(r.actions.filter(m=>m.uid==="x0").slice(0,1).map(m=>[m.t,m.eskill]),[[0,'镣铐崩解']],"首层耗尽立即插入");
 eq(r.marks[0].label,'剩余韧性 1 层',"不贯穿末层");
 eq(MON.m.filter(m=>m.layer397>1).length,8,"仅自动匹配一致层数");
}
for(const [arm,w] of [["风虚","风虚"],["冰量","冰量"]]){
 let [a,b,x,y,z]=team(["枯茎朽骨的引路人","哀悯长臂（"+arm+"）","银鬃射手"],{},1003);
 probe((t,u,v,e,f,g)=>{
  eq(t.edbAll().w.x0,"","引路人空弱点");const old=t.edbAll().w.x2;
  e.tcur=300;t.atkAct(u,false,"basic");eq(e.tcur,300,"空弱点不可普通削韧");
  t.doBreak(f,u,w[0],t.toughMax(f));eq(t.edbAll().w.x0,w,"手臂联动");eq(t.edbAll().w.x2,old,"无关单位不联动");
 });
 x.monWeak="物";probe((t,u,v,e)=>eq(t.monOf(e).w,"物","指定弱点优先"));
}
{
 let [a,b,x,y]=team(["王下一桶（投影）","银鬃近卫"],{oAtk:true,oCutPts:100},1003);Object.assign(x,{chain397:"same",tough:30});
 const r=simulate();eq(r.marks.slice(0,3).map(m=>[m.label,m.t,m.uid]),[["击破",0,"x0"],["击破",0,"x1"],["离开战斗",0,"x0"]],"开场连锁与离场");
}
{
 const [,,x]=team(["王下一桶"],{},1003);
 eq(x.bucketWhen,"now","普通桶新卡首击削韧");
 probe((t,u,b,x)=>{u.effects=[];x.tcur=300; t.atkAct(u,false,"basic");eq(x.tcur,270,"首击即扣韧性");eq(x.wk.filter(z=>z.bucket).length,1,"只添加一次");eq(t.negOf(x),t.negOf({...x,wk:x.wk.filter(z=>!z.bucket)}),"增弱点不当成负面");});
}
for(const fullResist397 of [false,true])for(const [name,dk] of [["万色返空主，归寂","冻结"],["鸣雷造物","触电"],["炎华造物","灼烧"],["巽风造物","风化"]]){
 team([name],{fullResist397,freezeResist:false});
 probe((t,u,v,x)=>{t.apply({id:"check397",type:"dot",target:x.id,dk,frz:dk==="冻结",value:10,duration:1},u,u.color);
 eq((x.dots||[]).length,fullResist397?0:1,"完全抵抗 "+name+" "+fullResist397);});
}
{
 const [a]=team(["王下一桶"],{weak:false},1003);
 const damage=res=>dmgCalc(a,dmgEntry(a,"b"),{db:[],edb:[],eAll:{ord:["x0"],w:{x0:null},w0:{x0:null},rs:{x0:{火:res}}}}).total;
 eq(Math.round(damage(50)/damage(0)*100),50,"无弱点表仍读取指定抗性");
}
for(const [name,w,speed,tn] of [
 ["哀悯长臂（雷量虚）","雷量虚",144,90],["哀悯长臂（雷风量）","雷风量",144,90],
 ["哀悯长臂（风虚）","风虚",120,180],["哀悯长臂（冰量）","冰量",120,180],
 ["冰锋（可可利亚·火量）","火量",100,60],["冰锋（可可利亚·火雷）","火雷",100,60]
]){
 const m=MON.m.find(z=>z.n===name);
 eq([m.w,m.s,m.tn],[w,speed,tn],name+" 独立模板");
}
{
 const [,,x]=team(["银鬃近卫"]);
 Object.assign(x,{ehp:123,estimate397:123});applyMon(x,0);
 eq([x.ehp??null,x.estimate397??null],[null,null],"更换模板移除自动生命估算");
 Object.assign(x,{ehp:456,estimate397:123});applyMon(x,1);
 eq(x.ehp,456,"更换模板保留手改生命");
}
console.log("关卡、抗性、削韧与弱点通过",checks,"项");
