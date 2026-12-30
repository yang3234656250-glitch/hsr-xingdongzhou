/* node tools/axis397spawn.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,lampSkill397,lampCount397,aiPick,enTp,enemyHitRatio,spdOf,doBreak,edbSnap,psOn,hpNow,hpCur,setHc,ifSummonHeal,leafOwner,stagReset,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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
 team(["「灯塔」","千星戍卫"],{eHit:true});
 probe((t,a,b,x,y)=>{
   t.lampSkill397(x,579,false);eq(t.lampCount397(),12,"灯塔满层");
   eq([t.enTp(x),t.enTp(y)],[true,true],"全员免削韧");
   eq(t.edbSnap(y).find(b=>b[0]==="coreDR")?.[2],60,"鼓舞");
   t.atkAct(a,false,"basic");eq(t.lampCount397(),11,"攻击减一");
   t.lampSkill397(y,1019,true);eq(t.lampCount397(),12,"敌人出招加一");
   eq(Math.round(t.enemyHitRatio(x,580)[0]*100),1224,"灯塔倍率");
   for(let i=0;i<12;i++) t.atkAct(a,false,"basic");
   eq([t.enTp(x),t.enTp(y),x.lampOff397],[false,false,true],"清空解除");
   eq(t.edbSnap(y).find(b=>b[0]==="vuln")?.[2],100,"全体易伤");
   y.turns+=2;eq(t.edbSnap(y).some(b=>b[0]==="vuln"),false,"易伤到期");
 });
}
{
 const [,,x]=team(["反物质引擎（末日兽）","灾虐的右手（末日兽）","黎明的左手（末日兽）"]);
 x.phs="10000,10000";
 probe((t,a,b,x,y,z)=>{
    const seq=(n)=>Array.from({length:n},()=>t.aiPick(x,x.seq));
    eq(seq(3),[1487,1488,1490],"引擎阶段一");
    y.gone=true;eq(seq(3),[1490,1488,1490],"右手退场替代");
    x.ph=1;eq(seq(3),[1492,1489,1491],"引擎阶段二");
    z.gone=true;eq(seq(2),[1492,1491],"双手退场跳过强化");
    eq(t.spdOf(x),x.spd+x.base*.4,"二阶段加速");
    x.seq=[1487];eq(t.aiPick(x,x.seq),null,"保留手填");
 });
}
{
 team(["乘间抵隙的煽动者","丰饶玄莲（乘间抵隙的煽动者）","破灭玄莲（乘间抵隙的煽动者）"]);
 probe((t,a,b,x,y,z)=>{
   a.e=b.e=0;x.tcur=500;
   const start=y.dist;
   t.doBreak(y,a,"物",300);eq(y.dist-start,7500,"白莲击破额外50%");
   t.killEnemy(y,a);eq([b.e,x.ehc,x.tcur],[10,9600,335],"白莲回能及联动");
   t.setHc(b,100);
   const p=z.dist;eq(t.edbSnap(z).find(b=>b[0]==="coreDR")?.[2],50,"守备减伤");
   t.doBreak(z,a,"物",300);eq(z.dist-p,4500,"黑莲击破额外20%");
   eq(t.edbSnap(z).find(b=>b[0]==="vuln")?.[2],50,"守备易伤");
   t.killEnemy(z,a);eq([x.ehc,x.tcur],[9200,170],"黑莲联动");
   eq(t.hpCur(b),100+t.hpNow(b)*.25,"黑莲回血");
 });
}
{
 team(["丰饶玄鹿","丰饶玄鹿","缃叶之杪"]);
 probe((t,a,b,x,y,z)=>{
   z.spawnedBy=y.id;
   eq(t.leafOwner(z)?.id,y.id,"多首领按召唤归属");
   const p={m:[z.mon],n:1};eq([t.psOn(x,p),t.psOn(y,p)],[false,true],"保护不串");
   t.stagReset(x);eq(!!z.gone,false,"不清除其他人的枝梢");
   t.stagReset(y);eq(!!z.gone,true,"本体清除");
 });
}
{
 const [,,host,...guards]=team(["「灯塔」",...Array(4).fill("千星戍卫")]);
 for(const z of guards)z.smw=true;
 probe((t,a,b,x)=>{
   const next=()=>t.aiPick(x,x.seq);
   eq(next(),582,"先召唤");
   t.smnDo(x,582,MON.sk[582]);
   eq(guards.map(z=>t.byId[z.id].dist),[0,2000,6000,10000],"灯塔四个召唤距离");
   eq([next(),next(),next(),next()],[579,580,578,578],"满员改出扫击");
 });
 guards[1].entry397="now";guards[2].entry397="template";
 probe((t,a,b,x)=>{
   t.smnDo(x,582,MON.sk[582]);
   eq(t.byId[guards[1].id].dist,0,"手选立即");
   eq(t.byId[guards[2].id].dist,(t.monOf(t.byId[guards[2].id]).d??1)*10000,"手选模板");
 });
}
for(const name of ["极乐颠倒•邪愿莲华主","极乐颠倒•邪愿莲华主（完整）"]){
 const [a,b,x]=team([name]); x.seq=[439,440];x.spd=x.base=120;
 const result=simulate();
 eq(result.marks.some(m=>m.uid===x.id&&m.label==="韧性保护"),true,"待放提供保护");
 eq(result.marks.some(m=>m.uid===x.id&&m.label==="韧性保护结束"),true,"下回合恢复");
}
console.log("axis397spawn",checks,"passed");
