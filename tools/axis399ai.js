/* node tools/axis399ai.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length) {";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    globalThis.inspect={byId,marks,actions,doBreak,atkAct,moonAttack398,startRage398,spendGep399,enTp,eDmgM,cut397,smnIn,bloodStep399,stance399,enemyResources,spear399,field398,attackable,hurtEnemy,killEnemy,smnDo,spdOf,ENo,bearer,spLim,get:()=>({t,wave397,xqAt,enemySlots,rage398,hunger398})};\n    if(globalThis.initCase)globalThis.initCase(globalThis.inspect);\n"+loop+"\n    if(globalThis.atTurn)globalThis.atTurn(globalThis.inspect);").replace('          swqFire("新波次");','          if(globalThis.waveCase)globalThis.waveCase(globalThis.inspect);swqFire("新波次");')+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
const init=structuredClone(get());

const dummy="霜晶造物",boss="可可利亚，虚妄之母",add="无尽寒冬之槊";
function test(rows,initCase=null,waveCase=null,end=250,eHit=false){
 const a={id:"a",name:"a",kind:"ally",hp:10000,def:0,spd:1,base:100,effects:[]};
 const units=[a,...rows.map(([name,wave397,opt],i)=>{
  let z={id:"x"+i,kind:"enemy",effects:[]};
  applyMon(z,MON.m.findIndex(m=>m.n===name));assert(z.mon,name);
  return Object.assign(z,{wave397,spd:100,base:100,opening:0,ehp:1000,atkWho:"rot"},opt);
 })];
 set({...structuredClone(init),cycles:1,c0:end,cn:100,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false,eHp:true,eHit}});
 ctx.initCase=initCase;ctx.waveCase=waveCase;
 const r=simulate(),p=ctx.inspect;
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
let z=test(twins,p2);
eq([z.x0.dormant399,z.x0.ph,z.x1.ph,z.live,z.actions.map(x=>x[0])],[true,0,0,["x1"],["x1","x1"]],"双机首阶段单倒休眠");
for(const i of [0,1]){
 z=test(twins,p=>{hit(p,p.byId["x"+i]);hit(p,p.byId["x"+(1-i)])},null,1);
 eq([z.x0.ph,z.x1.ph,z.live],[1,1,["x0","x1"]],"双倒同步转阶段");
}
z=test(pair,null,null,401);
eq(z.actions.filter(x=>x[2]==="同进同退"),[["x1",214,"同进同退"],["x0",357,"同进同退"]],"同进同退的首次和后续时刻");
eq(z.actions.slice(5,8).map(x=>x[1]),[214,264,264],"换位后按半条双动");
eq([z.p.enTp(z.x0),z.p.enTp(z.x1),z.p.spdOf(z.x1)],[false,true,50],"辅助位韧性保护与降速");
z=test(pair,p=>p.killEnemy(p.byId.x0,p.byId.a),null,300);
eq([z.actions.some(x=>x[2]==="同进同退"),z.p.spdOf(z.x1)],[false,100],"单人存活时停止切换");
z=test([[dummy,1],...pair.map(([n,,o])=>[n,2,o])],kill,null,220);
eq(z.actions.filter(x=>x[2]==="同进同退"),[["x2",214,"同进同退"]],"跨波初始化计时器");
z=test([[ge,1,{gepBlock399:true,seq:[1401]}],[dummy,1]],null,null,101);
eq([z.p.enTp(z.x0),z.p.enTp(z.x1),z.x1.gepShield399],[false,true,"x0"],"屏障跳过施法者");
z.p.spendGep399(z.x1);eq(z.p.enTp(z.x1),false,"屏障消耗");
z=test(field,p2,null,401);
eq(z.actions.filter(x=>x[0]==="x1").map(x=>x[2]),[1521,1523,1521,1522,1521,1523,1521].map(i=>MON.sk[i].n),"常胜军联动天谴之矛");
eq([z.actions.filter(x=>x[1]===300)[0][2],z.actions.filter(x=>x[0]==="x0" && x[1]===400).length,z.live],["天谴蓄力",4,["x0"]],"蓄力回合和恢复四动，矛不可选");
z=test(field,null,null,210);eq(z.actions.filter(x=>x[0]==="x1").map(x=>x[1]),[200],"首阶段隔一回合行动");
z=test([[ya,1,{yanFinal399:true,phs:"1000,1000,1000",waitCharge:true}]],p=>{p2(p);p2(p);hit(p,p.byId.x0,499);eq(!!p.byId.x0.final399,false,"高于半血");hit(p,p.byId.x0,1)},null,210);
eq(z.actions.map(x=>x[2]),[239,242,234,235,243,238].map(i=>MON.sk[i].n),"最终循环");
eq(z.actions.map(x=>x[1]),[0,0,100,100,200,200],"半血立即双动");
for(const [n,cap,loss] of [[lb,8,180],[bf,10,120]]){
 const row=[[n,1,{bloodMoon399:true,moon398:true}]];
 z=test(row,p=>{w(p);const b=p.byId.x0;p.moonAttack398(b);eq(b.blood399,5,"自身攻击加二");for(let i=0;i<cap-5;i++)p.moonAttack398({kind:"enemy"})},null,1,true);
 eq([z.actions,z.x0.blood399,z.x0.dist],[[["x0",0,MON.sk[457].n]],0,10000],"满怒插入不动自然回合");
 z=test(row,p=>{w(p);for(let i=0;i<3;i++)p.bloodStep399(p.byId.a)},null,1);
 eq([z.x0.tcur,z.x0.blood399,z.x0.dist],[720-loss,4,12500],"怒意清零推条削韧");
 z=test(row,p=>{w(p);p.byId.x0.tcur=loss;for(let i=0;i<3;i++)p.bloodStep399(p.byId.a)},null,1);
 eq([z.x0.broken,!!z.x0.moonAuto398],[true,false],"怒意清零可击破并退出月狂");
}
z=test([[cl,1,{bell399:true,seq:[1152]}],[gg,1]],null,null,101);
eq(z.x1.tcur,315,"铃响减韧");
z=test([[cl,1,{bell399:true,clockBreak397:true}],[gg,1]],p=>{p.byId.x1.tcur=45;p.doBreak(p.byId.x0,p.byId.a,"物",60)},null,1);
eq(z.x1.broken,true,"击破触发铃响并击破本体");
z=test([[sh,1,{empty399:true,seq:[871]}]],null,null,101);
eq(z.r.actions[0].recall,0,"无追忆解放失败");
let born=false;
ctx.atTurn=p=>{const b=p.byId.x0,q=p.byId.x1;if(b.defrag399 && !born){p.smnIn(q,1,b,494);eq(q.theoroi398.id,b.id,"新登场继承风行");born=true}};
z=test([[th,1,{theory398:true,seq:[494,497]}],[dummy,1]],null,null,201);
eq([born,!!z.x1.theoroi398],[true,false],"求解解除风行");
delete ctx.atTurn;
console.log("axis399ai",checks,"passed");
