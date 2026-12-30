/* node tools/axis399stage.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,aiPick,tideSpawn398,tideStart397,clock:()=>tideClock397,TEAM0,armLocked398,move,enTp,doBreak,edbSnap,smnIn,rearFill399,rearStart399,joint399,enemyHitRatio,spdOf,bookTarget399,enemyResources,attackable,fillPF398,beginCoreCharge,coreOwner,rsEnd399,rsHits399,rsFlush399,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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

{
 const [,,x,y,z]=team(["霜晶造物","霜晶造物","霜晶造物"]);
 Object.assign(x,{pfWave398:1,pfReserve398:1});Object.assign(y,{pfWave398:1,pfReserve398:2});Object.assign(z,{wave397:2});
 probe((t,a,b,x,y,z)=>{
    eq(t.attackable().map(e=>e.id),[x.id],"删空首发后保留首名候补");
    t.killEnemy(x,a);t.fillPF398();
    eq(t.attackable().map(e=>e.id),[y.id],"继续按顺序补入");
    eq([z.gone,z.waitWave397],[true,true],"不跳波");
 });
 eq(x.pfReserve398,1,"只改战斗副本");
}
for(const name of ["无望冽风的幻灭者","无望冽风的幻灭者•虚妄之母","芒寒色正的银骑士"]) {
 const [,,x]=team([name]);Object.assign(x,{breakAuto397:true,breakGuard398:true});
 probe((t,a,b,x)=>{
   b.e=0;b.domP="x";a.e=0;t.doBreak(x,a,"物",60);
   eq(b.e,0,"离场角色不回能 "+name);eq(a.e>0,true,"在场角色回能 "+name);
 });
}
for(const missing398 of [true,false]){
 const [,,x]=team(["丰饶玄鹿"]);Object.assign(x,{pick398:202401007,missing398,res396:"冰35"});
 probe((t,a,b,x)=>{
   const m=MON.m.find(z=>z.n===x.mon);
   eq(t.monOf(x).rs.雷,missing398?0:m.rs.雷,"配置未列时保留原始值或归零");
   eq(t.monOf(x).rs.冰,35,"手填优先");
 });
}
const boss="反造物主，流溢之恨",part="被操弄的逻各斯",suffix="（承露天人）";
for(const s of ["",suffix]){
 team([boss+s,boss+s,part+s]);
 probe((t,a,b,x,y,z)=>{
    a.e=100;const k=s?1376:101;
    t.enemyResources(x,MON.sk[k],k,[a],a);
    eq(a.e,100,"双首领歧义不扣能");z.spawnedBy=x.id;
    t.enemyResources(x,MON.sk[k],k,[a],a);
    eq(a.e<100,true,"明确归属后扣能");
 });
}
for(const enabled of [true,false]){
 const [,,x]=team([boss+suffix,part+suffix,"被囚禁的秘所思"+suffix]);x.rsShield399=enabled;
 probe((t,a,b,x,y,z)=>{
   t.beginCoreCharge(x);
   eq([!!y.rsArmor399,!!t.enTp(y)],[enabled,enabled],"手选护盾及韧性保护");
   t.hurtEnemy(y,1200,a);eq(x.ehc,enabled?10000:8800,"护盾时暂存");
   if(!enabled)return;
   t.hurtEnemy(y,10000,a);eq(y.ehc,100,"保留百分之一");
   t.rsHits399.push([y,a],[z,{sm:{mem:true}}]);t.rsFlush399();
   eq([y.rsArmor399,z.rsArmor399],[15,12],"普通与忆灵扣层");
   for(const p of [y,z]){p.rsArmor399=1;t.rsHits399.push([p,a])}t.rsFlush399();
   eq([!!x.coreCharging,!!y.zcS,!!z.zcS,x.ehc],[false,true,true,7995],"双重创解除蓄力并按配置结算");
   t.killEnemy(x,a);eq([y.gone,z.gone],[true,true],"首领死亡带走部件");
 });
}
console.log("axis399stage",checks,"passed");
