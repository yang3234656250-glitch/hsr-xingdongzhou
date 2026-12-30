/* node tools/axis397boss.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,summonPair397,duel397,release397,enemyHitRatio,enTp,edbSnap,ENo,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,dmgCalc,dmgEntry};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,dmgCalc,dmgEntry}=ctx.axis;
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

for (const [boss,key,v] of [["贪欢的神颅",1239,15],["贪欢的神颅（历战余响）",1249,9]]) {
 const ice="命运的大手（紧握·冰量虚）", flame="命运的大手（紧握·火量虚）";
 const [,,x,...hands]=team([boss,ice,flame,ice,flame],{eHit:true});
 x.grab397="火"; hands.forEach(z=>z.smw=true);
 probe((t,a,b,host,y,z)=>{
    const held=()=>Object.values(t.byId).filter(q=>q.mon?.includes("紧握")&&!q.gone).length;
    t.smnDo(host,key,MON.sk[key],b);
    eq([held(),b.domP,b.paused,host.hand397],[2,host.id,true,z.id],"首轮抓人");
    t.killEnemy(y,a);eq(b.paused,true,"选错未释放");
    t.killEnemy(z,a);eq([b.paused,!!b.domP,held()],[false,false,0],"解救");
    t.smnDo(host,key,MON.sk[key],a);
    eq(held(),4,"第二轮四只");
    eq(t.enemyHitRatio(host,key+1),[v,v,1],"引爆倍率");
    eq(t.release397(host,false)?.id,a.id,"引爆只打被抓者");
    eq([held(),a.paused],[0,false],"引爆清场");
 });
}
{
 const [a,b]=team(["戮力双雄•歃血联战的黑斗士","戮力双雄•铸铠御戈的白卫士"]);
 a.duel397="white";b.duel397="black";
 probe((t,a,b,x,y)=>{
  eq([t.duel397(a,x),t.duel397(a,y),t.duel397(b,x),t.duel397(b,y)],[false,true,true,false],"分组");
  t.atkAct(a,false,"basic");eq(t.edbAll().ord,[y.id],"迎战白");
  t.atkAct(b,true,"skill");eq(t.edbAll().ord,[x.id],"迎战黑");
  delete b.duel397;eq(t.edbAll().ord,[x.id,y.id],"未分组");
 });
}
{
 team(["含辛茹苦的列车长","破晓战队•赤焰","破晓战队•苍翼"],{},1009);
 probe((t,a,b,x,y,z)=>{
   const snap=()=>({db:[],edb:t.edbSnap(x),eAll:t.edbAll(),en:x.id,uid:a.id});
   const dmg=(rec,tg=1)=>dmgCalc(a,{v:1,key:"b",adj:0,rnd:0,tg,stat:"atk"},rec);
   const before=snap();y.dawnLeft=7;z.dawnLeft=1;
   eq(t.enTp(x),true,"力场弱点无效");
   const field=snap();
   eq(dmg(before).total>0,true,"火伤基准");
   eq(dmg(field).total,0,"场中免疫火伤");
   eq(dmg(field,3).total>0,true,"群攻中的其他目标有伤害");
   y.gone=true;eq(dmg(snap()).total>0,true,"量子场不免疫火");
   eq(dmg(field).total,0,"旧快照保持");
   z.dawnLeft=0;z.dawnExit=true;eq(t.enTp(x),true,"退场技能前保留");
   z.dawnExit=false;eq(t.enTp(x),false,"解除");
 });
}
{
 team(["「贼灵」巴特鲁斯"]);
 probe((t,a,b,x)=>{
   x.riddle396="普战终";eq(t.edbSnap(x).find(z=>z[0]==="coreDR")?.[2],90,"普通贼灵减伤");
   t.killEnemy(x,a);
   for (const z of [a,b]) eq(t.dbSnap(z).some(x=>x[0]==="dmg"&&x[2]===20),true,"队伍增伤");
 });
}
{
 const boss="勾魂摄魄的支配者";
 const [,,host]=team([boss,...["外宇宙之炎","外宇宙之冰","惊梦剧团的十七分熟","忆域迷因「狂怒褪去之壳」"].map(n=>n+"（"+boss+"）")]);
 host.soulPair397=true;
 probe((t,a,b,x,y,z)=>{
    const {x3:q,x4:r}=t.byId;
    eq([y.dist,z.dist,q.gone,r.gone],[7500,12500,true,true],"IFEX第一阶段");
    eq([t.monOf(y).w,t.monOf(z).w],["物虚","火风"],"第一阶段弱点");
    const hp=x.ehc;y.ehc=50;t.hurtEnemy(y,80,a);
    eq(hp-x.ehc,50,"只传实际损失");
    eq([t.monOf(z).w,z.blood397],["火风物虚",true],"继承与血眼");
    eq(t.edbSnap(z).some(x=>x[0]==="vuln"&&x[2]===50),true,"血眼易伤");
    x.ph=1;t.summonPair397(x);
    eq([q.dist,r.dist,y.gone,z.gone],[0,7500,true,true],"IFEX第二阶段");
    eq([t.monOf(q).w,t.monOf(r).w],["物虚","火风"],"第二阶段弱点");
    t.killEnemy(x,a);eq([q.gone,r.gone],[true,true],"收回精英");
 });
}
for (const enabled of [false,true]) {
 team(["反造物主，流溢之恨","被囚禁的秘所思","被操弄的逻各斯"]);
 probe((t,a,b,x,y,z)=>{
   x.coreExit397=enabled;t.killEnemy(x,a);
   eq([!!y.gone,!!z.gone],[enabled,enabled],"手选部件离场");
 });
}
console.log("axis397boss",checks,"passed");
