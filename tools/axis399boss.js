/* node tools/axis399boss.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,aiPick,tideSpawn398,tideStart397,clock:()=>tideClock397,TEAM0,armLocked398,move,enTp,doBreak,edbSnap,smnIn,rearFill399,rearStart399,joint399,enemyHitRatio,spdOf,bookTarget399,clayLimit399,clayFlush399,clayHits399,pamField397,enemyResources,attackable,fillPF398,beginCoreCharge,coreOwner,rsEnd399,rsHits399,rsFlush399,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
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

const boss="巨剑守护•陷坚挫锐的先锋将",sch="天谴哲人（巨剑守护）",hunter="天谴猎手（巨剑守护）";
for(const [mode,first,next] of [[10,12,24],[12,12,24],[13,14,24],[14,14,28],[15,16,28],[16,20,30],[5,20,40]]){
 const [,,x]=team([boss,sch,hunter],{strict399:true});
 Object.assign(x,{lifeTrial399:String(mode),phs:"500,900"});
 probe((t,a,b,x,y,z)=>{
    eq(t.clayLimit399(x),first,"首管计数 "+mode);
    t.hurtEnemy(x,99999,a);eq(x.ehc,500,"计数优先");
    x.lifeLeft399=1;t.clayHits399.push([x,a,x.ph]);t.clayFlush399();
    eq([x.ph,x.ehc,t.clayLimit399(x),!!x.lifeLeft399],[1,900,next,false],"重置二阶段 "+mode);
    if(mode===5)eq([t.clayLimit399(y),t.clayLimit399(z)],[8,6],"哲人和猎手");
 });
}
for(const strict399 of [false,true]){
 const [a,b,x]=team([boss],{strict399},1002);
 Object.assign(x,{lifeTrial399:"10",noAct:true});a.spd=110;a.act="skill";b.spd=1;get().cycles=1;get().c0=105;
 const r=simulate(true);eq(r.marks.filter(m=>m.label.startsWith("生命计数")).map(m=>m.label),["生命计数 11"],"多段只扣一次");
}
const pam="含辛茹苦的列车长",red="破晓战队•赤焰",blue="破晓战队•苍翼";
{
 const [,,x,y,z]=team([pam,red,blue],{strict399:true});x.phs="200,500";y.pamWave399="1";z.pamWave399="2";
 probe((t,a,b,x,y,z)=>{
   eq([y.spawnedBy,!!z.gone],[x.id,true],"首发增援");
   y.dawnLeft=7;eq(t.pamField397(x),"火","初始力场");
   t.hurtEnemy(x,500,a);eq([x.ph,!!y.gone,!!z.gone,z.spawnedBy],[1,true,false,x.id],"二阶段换班");
   eq(t.pamField397(x),"","旧力场清空");z.dawnLeft=7;eq(t.pamField397(x),"量","新力场");
   t.hurtEnemy(x,600,a);eq(!!z.gone,true,"阵亡退出");
 });
}
{
 const [,,,,z]=team([pam,pam,red]);z.pamWave399="2";
 probe((t,a,b,x,y,z)=>eq(!!z.gone,false,"多首领不强制归属"));
}
console.log("axis399boss",checks,"passed");
