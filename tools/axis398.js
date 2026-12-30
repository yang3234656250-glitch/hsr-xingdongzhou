/* node tools/axis398.js index.html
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

const all=STG.flatMap(g=>g.f.flatMap(f=>f.h.flat(2)));
eq(all.filter(x=>x.hp397).length,368,"新增虚构及异相");
eq(all.filter(x=>x.hp397 && !x.eg398).length,0,"都有精英组");
const arb=STG[7].f[0].h[0][0][0];
eq([arb.eg398,arb.hl398,arb.hp397],[369,3,16768365],"归寂第一管独立对照");
eq(arb.hp397,Number(arb.phs.split(",")[0]),"未覆盖手工多管数值");
eq(STG.map(g=>g.f.flatMap(f=>f.h.flat(2)).filter(m=>m.mid397).length),[108,108,56,56,8,8,9,1,14],"关卡配置逐组编号");
for (const [name,id,k,dt] of [["自动机兵•齿狼",1013020,575,125],["「石心十人」诡弈砂金",8034010,204,40],["「石心十人」诡弈砂金",8034013,204,110]]){
 for (const timing398 of [false,true]){
  const [a,b,x]=team([name],{noBrk:true,eHp:false});
  Object.assign(x,{spd:100,seq:[k],timing398,pick398:id});get().cycles=5;
  const r=simulate(), times=r.actions.filter(z=>z.uid==="x0").map(z=>Math.round(z.t));
  eq(times.slice(0,2),[100,100+(timing398?dt:100)],name+" 配置 "+id+" 首次不变");
 }
}
for(const [name,id,expected] of [["布洛妮娅",100403007,[366,366,369,366]],["偷窃零件的机器人",101202003,[961,961,961,961]],["浮烟",202402001,[470,469,470,469]]]){
 const [a,b,x]=team([name],{noBrk:true,eHp:false});
 Object.assign(x,{ai397:id,spd:100});get().cycles=6;
 const r=simulate();
 eq(r.actions.filter(z=>z.uid==="x0").slice(0,4).map(z=>z.eskill),expected.map(k=>MON.sk[k].n),name+" 独立序列");
}
{
 const [,,x]=team(["布洛妮娅","银鬃近卫"],{noBrk:true,eHp:false});
 Object.assign(x,{ai397:100403004,spd:100});get().cycles=6;
 eq(simulate().actions.filter(z=>z.uid==="x0").slice(0,4).map(z=>z.eskill),[366,367,369,367].map(k=>MON.sk[k].n),"有队友再部署");
}
for(const [monster,id,roll,dk,expected] of [
 ["霜晶造物",8001020,"100/0/0","冻结",false],
 ["银鬃近卫",1002040,"100/0/79","冻结",true],
 ["银鬃近卫",1002040,"100/0/80","冻结",false],
 ["银鬃近卫",1002040,"100/100/94","触电",true],
 ["银鬃近卫",1002040,"","冻结",true],
 ["「齐响诗班」神主日",3025010,"100/99/0","冻结",false],
 ["「齐响诗班」神主日",3025010,"100/0/59","灼烧",true]
]){
 const [,,x]=team([monster],{fullResist397:false,freezeResist:false});
 Object.assign(x,{lv:95,pick398:id,check398:roll});
 probe((t,u,v,x)=>{
  t.apply({id:"check398",type:"dot",target:x.id,dk,frz:dk==="冻结",value:10,duration:1},u,u.color);
  eq(!!x.dots?.length,expected,monster+" "+dk+" "+roll);
 });
}
{
 const [,,x]=team(["银鬃近卫"]);
 Object.assign(x,{pick398:1002040,check398:"100/0/99,100/0/10",missing398:true,res396:"冰35"});
 probe((t,u,v,x)=>{
  eq([t.monOf(x).rs.冰,t.monOf(x).rs.量,t.monOf(x).rs.火],[35,0,20],"手填优先，缺项可选按零，明示保留");
  for(let i=0;i<2;i++){
   t.apply({id:"t"+i,type:"dot",target:x.id,dk:"灼烧",value:10,duration:1},u,u.color);
   eq((x.dots||[]).length,i,"检定按每次生效推进");
  }
 });
 eq(x.roll398??null,null,"随机序列不写回原配置");
 applyMon(x,0);eq([!!x.pick398,!!x.missing398,!!x.check398],[false,false,false],"换卡清除");
}
{
 const [,,x]=team(["「齐响诗班」神主日"]);Object.assign(x,{tough:100,pick398:3025015,useLayers398:true,layerShield398:250});
 probe((t,a,b,x)=>{
  eq(t.toughMax(x),900,"同名九层");t.cut397(x,205);
  eq([t.shOf(a),t.shOf(b)],[500,500],"连破两层总额");
  eq(t.shAbsorb(a,100),100,"第一人消耗");
  eq(t.shOf(b),400,"后续角色读取同一池");
  eq(t.shAbsorb(b,600),400,"超额受伤");
  eq(t.shOf(a),0,"消耗后全队同步");
 });
 x.pick398=3025010;probe((t,a,b,x)=>eq(t.toughMax(x),300,"同名三层"));
 x.useLayers398=false;x.layers396=5;probe((t,a,b,x)=>eq(t.toughMax(x),500,"切回手填"));
}
for(const bucketWhen of ["now","next"]){
 const [a,b,x]=team(["王下一桶"],{oAtk:true,oCutPts:10},1003);
 x.bucketWhen=bucketWhen;x.tough=300;
 probe((t,a,b,x)=>{eq(x.tcur??300,bucketWhen==="now"?270:300,"开场攻击削韧时点");eq(x.wk.filter(z=>z.bucket).map(z=>z.el),["火"],"开场攻击获取弱点");});
}
{
 const [a,b,x,y]=team(["王下一桶（投影）","末日歧途的盗火者"],{oAtk:true,oCutPts:10},1003);
 Object.assign(x,{tough:30,chain397:"冰"});y.tough=60;
 probe((t,a,b,x,y)=>{eq([y.tcur,!!y.broken,!!y.unbind397],[60,false,true],"投影不能越过盗火者锁层")});
}
for(const [priority,expected] of [[true,[255,270,285]],[false,[240,285,285]]]){
 const [a,b,x,y,z]=team(["银鬃近卫","银鬃射手","银鬃近卫"],{},1405);
 a.bounceCut398=5;a.anaFirst398=priority;a.anaOrder="风火冰雷物量虚";x.monWeak=y.monWeak=z.monWeak="风";
 probe((t,u,v,x,y,z)=>{t.atkAct(u,false,"skill");eq([x.tcur,y.tcur,z.tcur],expected,"那刻夏逐段削韧 "+priority);});
}
{
 const [a,b,x]=team(["银鬃近卫"],{},1405);x.monWeak="冰";a.anaOrder="风火冰雷物量虚";a.bounceCut398=5;
 probe((t,u,v,x)=>{t.atkAct(u,false,"skill");eq(x.tcur,240,"首段种风后其余四段削韧");});
}
get().tv=397;migrateTpl(get());eq(get().tv>=398,true,"迁移到 TV398");
console.log("关卡与基础机制通过",checks,"项");
