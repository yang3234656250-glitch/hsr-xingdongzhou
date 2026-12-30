/* node tools/axis399params.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace('const cur = hpCur(tg); if (cur == null) { fireEv("hpLoss", tg);','globalThis.samples.push([tg.id,d,dotLabel398]); const cur = hpCur(tg); if (cur == null) { fireEv("hpLoss", tg);').replace(loop,
  "    globalThis.inspect={byId,marks,actions,doBreak,atkAct,moonAttack398,startRage398,spendGep399,enTp,eDmgM,cut397,smnIn,bloodStep399,stance399,enemyResources,spear399,field398,day399,dbSnap,delta399,enemyHitRatio,cool399,heat399,sunnyTurn399,hpCur,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,wave397,xqAt,enemySlots,rage398,hunger398})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
const init=structuredClone(get());

const dummy="霜晶造物",boss="可可利亚，虚妄之母",add="无尽寒冬之槊";
function test(rows,initCase=null,waveCase=null,end=250,eHit=false){
 const a={id:"a",name:"a",kind:"ally",hp:10000,def:0,spd:1,base:100,effects:[]};
 const units=[a,...Array.from({length:ctx.others||0},(_,i)=>({...a,id:"ally_"+i,name:"ally_"+i})),...rows.map(([name,wave397,opt],i)=>{
  let z={id:"x"+i,kind:"enemy",effects:[]};
  applyMon(z,MON.m.findIndex(m=>m.n===name));assert(z.mon,name);
  return Object.assign(z,{wave397,spd:100,base:100,opening:0,ehp:1000,atkWho:"rot"},opt);
 })];
 set({...structuredClone(init),cycles:1,c0:end,cn:100,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false,eHp:true,eHit}});
 ctx.initCase=initCase;ctx.waveCase=waveCase;
 ctx.samples=[];const r=simulate(),p=ctx.inspect;
 return {p,...p.byId,r,current:p.get().wave397,at:p.get().t,actions:r.actions.map(x=>[x.uid,Math.round(x.t),x.eskill]),live:p.attackable().map(x=>x.id),flags:Object.values(p.byId).filter(x=>x.kind==="enemy").map(z=>[z.id,z.gone,z.waitWave397,z.smwW,z.ehc,z.ph,z.spawnedBy,z.isPlay397,z.dollBoss397]),marks:r.marks.filter(x=>["登场","波次登场","召唤"].includes(x.label)).map(x=>[x.uid,x.t,x.label])}
}
const kill=({killEnemy,byId:z})=>killEnemy(z.x0,z.a);
let checks=0;
function eq(actual,expected,label) {
 assert.deepEqual(JSON.parse(JSON.stringify(actual)),expected,label);
 checks++;
}
const gr="自动机兵•灰熊（完整）（模拟宇宙）",wo="自动机兵•齿狼（完整）（模拟宇宙）",ge="杰帕德（幻象）（与布洛妮娅）",br="布洛妮娅（幻象）",lb="步离战首•呼雷",bf=lb+"（完整）",fi="兵戈扰攘的常胜军",sp="颁赐者，千军首，天谴之矛（兵戈扰攘的常胜军）",ya="云骑骁卫•彦卿（完整）",th="第一位天才，隐德来希，赞达尔",sh="蚕食者之影（错误）",cl="蕉研组的筑梦蕉师（完整）",gg="奇想林中的蕉研组（完整）";
const pair=[[ge,1,{gePair399:true}],[br,1]],twins=[[gr,1,{rebuild398:true,phs:"1000,1000,1000"}],[wo,1,{phs:"1000,1000,1000"}]],field=[[fi,1,{armor398:true,pairStrike399:true,phs:"1000,1000"}],[sp,1]];
const hit=(p,z,hp=z.ehc)=>p.hurtEnemy(z,hp,p.byId.a);
const p2=p=>hit(p,p.byId.x0);
const w=(p)=>{let z=p.byId.x0;p.startRage398(z,z)};
const sun="至高，至阳，天空的化身",weekly=sun+"（历战余响）";
const row=(seq,opt={},n=sun)=>[[n,1,{seq,sky399:true,eatk:100,...opt}]];
const run=(seq,opt={},n=sun,end=101,fn=null)=>test(row(seq,opt,n),fn,null,end,true);
const normal=()=>ctx.samples.filter(q=>!q[2]);
const sums=()=>normal().reduce((s,q)=>s+q[1],0);
let z;
for(const [n,b] of [[sun,[81,135,136,84,85,86,87,88]],[weekly,[1269,1270,1271,1272,1273,1274,1275,1276]]]){
 for(const i of [0,1,2,5,6,7]){
  z=run([b[i]],{},n);
  eq([normal().length,Math.round(sums())],[[6,1434],[4,239],[5,239],null,null,[6,1200],[4,250],[5,250]][i],"晴雨攻击总倍率与分段 "+b[i]);
 }
 z=run([b[2]],{},n);
 eq([z.x0.heatNow398,z.a.dist,z.p.dbSnap(z.a)],[43,9900.65,[["dmg","",13]]],"回合升温、止长昼月和晴天增伤");
 z=run([b[2]],{heatUnit398:0},n);eq(z.a.dist,9900,"明确不换算");
 z=run([b[2]],{heatUnit398:2},n);eq(z.a.dist,9901.3,"换算覆盖");
 z=run([b[2]],{sky399:false,sun398:true},n);
 eq([z.x0.heatNow398,z.a.dist,z.p.dbSnap(z.a)],[42,9900,[]],"原晴天方案不变");
 z=run([b[3],b[4]],{},n,201);
 eq([z.x0.heatNow398,normal().map(x=>x[1])],[82,[400,400,400,400,400,400,1600]],"蓄力七段和升温");
 let cooled=false;
 ctx.atTurn=p=>{const b=p.byId.x0;if(b.flash399 && !cooled){
  const q=p.byId.a;p.cool399(q,[b,b]);eq(b.flash399,39,"同目标多段不重复降温");
  for(let i=0;i<30;i++)p.cool399(q,[b]);
  eq(b.flash399,12,"氦闪下限");cooled=true;
 }};
 z=run([b[3],b[4]],{},n,201);delete ctx.atTurn;
 eq([z.x0.heatNow398,z.a.hc],[54,8800],"减温影响大招伤害与天气");
 z=run([b[2]],{},n,1,p=>{p.byId.a.hc=4;p.sunnyTurn399(p.byId.a)});
 eq([z.a.hc,ctx.samples],[1,[["a",50,"晴天灼烧"]]],"非致命灼烧按回合升温前温度");
 ctx.others=3;z=run([b[0]],{},n);ctx.others=0;
 eq(normal().map(x=>x[0]),["a","a","ally_0","ally_0","ally_1","ally_2"],"四人六发逐人分配");
}
for(const [n,id,segments] of [[lb,456,5],[bf,461,5],[lb,457,4],[sp,1522,4]]){
 z=test([[n,1,{slices399:true,seq:[id],eatk:100}]],null,null,101,true);
 eq(normal().length,segments,"敌方攻击实际分段 "+id);
}
z=test([[bf,1,{slices399:true,moon398:true,bloodMoon399:true,eatk:100}]],p=>{
 w(p);for(let i=0;i<4;i++)p.moonAttack398(p.byId.x0);
},null,1,true);
eq(normal().map(x=>Math.round(x[1])),[90,90,135,135],"满怒插入同样分段");
console.log("axis399params",checks,"passed");
