/* node tools/axis398spawn.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,aiPick,tideSpawn398,tideStart397,clock:()=>tideClock397,TEAM0,armLocked398,move,enTp,doBreak,edbSnap,smnIn,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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

const tide="蚀心影魔•浑流奔涌的腐坏者",parts=["蚀刃","蚀刃","蚀斧","朽弓","参议"].map(n=>"黑潮"+n+"（蚀心影魔）");
{
 const [,,boss]=team([tide,...parts]);boss.tideAV397=100;boss.tideAuto398=true;
 probe((t,a,b,x,y,z)=>{
   const {x3:p,x4:q,x5:r}=t.byId;
   eq([y.dist,z.dist,p.dist,q.dist,!!r.gone],[2500,17500,5000,12500,true],"开场四仆");
   eq(t.clock().at,100,"开场自动清算计时");
   const choose=()=>t.aiPick(x,x.seq);
   eq([choose(),choose()],[858,859],"首阶段决策");
   t.tideStart397(x,863); t.killEnemy(y,a);
   eq(t.clock().at,80,"阵亡加速");
   t.killEnemy(q,a); eq(t.clock().at,100/1.5,"二次加速");
   t.tideSpawn398(x); eq([y.dist,z.dist,q.dist],[2500,17500,5000],"首阶段补位");
   for(const u of [y,z,p,q])u.gone=true;
   x.ph=1; eq(choose(),863,'无仆先召唤'); t.tideSpawn398(x); eq([choose(),choose(),choose()],[858,859,861],'二阶段决策');
   eq([y.dist,!!z.gone,p.dist,q.dist,r.dist],[2500,true,12500,2500,5000],"二阶段补位");
 });
}
{
 const [,,boss]=team(["狮震八方•皎阳似火的飞翼兽","流星铁鹰（狮震八方）","月夜天马（狮震八方）"]);boss.griffin398="std";
 probe((t,a,b,x,y,z)=>{
   const v=u=>t.edbSnap(u).filter(b=>b[0]==="vuln").map(b=>b[2]);
   t.killEnemy(y,a);eq(v(x),[31.25],"首阶段易伤");eq(v(z),[],"天马首阶段无加成");
   x.ph=1;x.griffin398="426007";eq(v(z),[2000/16**4],"特殊关卡天马");
   for(let i=0;i<20;i++){t.smnIn(y,1,x,0);t.killEnemy(y,a);}
   eq(v(x),[2000],"上限");
 });
}
for(const white of [true,false]){
 const [,,boss]=team(["乘间抵隙的煽动者",...["丰饶","破灭"].map(n=>n+"玄莲（乘间抵隙的煽动者）")]);boss.lotus398=true;
 probe((t,a,b,x,y,z)=>{
   const first=white?y:z;
   t.killEnemy(first,a);t.killEnemy(white?z:y,a);
   eq(t.TEAM0.buffs.filter(u=>u.key==="flower398:x0").map(u=>[u.st,u.v]),white?[["dmg",20]]:[["be",25]],"玄莲方向");
   for(let i=0;i<9;i++){t.smnIn(first,1,x,0);t.killEnemy(first,a);}
   eq(Math.abs(x.flowerLevel398),8,"增益限八层");
 });
}
{
 const [,,boss]=team(["云骑骁卫•彦卿（幻象）","飞剑（幻象）","飞剑（幻象）"]);boss.sword398=true;
 probe((t,a,b,x,y,z)=>{
   eq(t.enTp(x),true,"剑阵开");t.hurtEnemy(y,20000,a);eq(y.ehc,1,"未破锁血");
   t.doBreak(y,a,"风",30);eq(t.enTp(x),true,"单剑未破");
   t.doBreak(z,a,"雷",30);eq(t.enTp(x),false,"全部击破解除");
   t.hurtEnemy(y,20000,a);eq(!!y.gone,true,"破后可杀");
 });
}
{
 team(["反物质引擎（末日兽）","灾虐的右手（末日兽）","黎明的左手（末日兽）"]);
 probe((t,a,b,x,y,z)=>{
   x.engineCharge397=true; const d=y.dist; t.move(10);
   eq([t.armLocked398(y),t.armLocked398(z),y.dist],[true,true,d],"充能冻结双手");
   x.engineCharge397=false;t.move(10);eq(y.dist<d,true,"解除冻结");
 });
}
console.log("axis398spawn",checks,"passed");
