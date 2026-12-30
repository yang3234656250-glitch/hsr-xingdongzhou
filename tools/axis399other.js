/* node tools/axis399other.js index.html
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

const guard="千星戍卫", regular="蚕食者之影", error=regular+"（错误）";
function run(name,opt,at=0,event=null,end=510) {
 let done=false;
 ctx.atTurn=p=>{if(!done && event && p.byId.x0.turns===at){done=true;event(p,p.byId.x0,p.byId.a)}};
 const z=test([[name,1,{eatk:100,...opt}]],null,null,end,true);
 delete ctx.atTurn;
 z.n=z.r.actions.filter(r=>r.uid==="x0").map(r=>r.eNat);
 z.recall=z.r.actions.filter(r=>r.uid==="x0").map(r=>r.recall??null);
 z.hp=z.a.hc;
 return z;
}
const brk=(p,x,a)=>p.doBreak(x,x,"无",60);
const consume=(p,x,a)=>{for(let i=0;i<9;i++)p.atkAct(a,false,"normal")};
for(const [n,opt,row] of [[regular,{shadow398:true},[865,866,867,868,866]],[error,{shadow397:true},[865,867,873,866]]]) {
 const charge=row.indexOf(867)+1,end=100*(charge+1)+1;
 let z=run(n,opt,0,null,row.length*100+1);
 eq(z.n,row,n+" 出招循环");
 eq(z.recall[charge],9,n+" 未受击解放九层");
 const charged=run(n,opt,0,null,charge*100+1);
 z=run(n,opt,charge,consume,end);
 eq([z.recall[charge],z.hp],[0,charged.hp],n+" 九次盟方攻击后自动走失败动作，无伤害");
 z=run(n,opt,charge,brk,610);
 eq([z.n[charge],z.n[charge+1],z.recall[charge+1]],[867,row[charge],9],n+" 蓄力中被击破先重新绸缪");
 z=run(n,opt,charge+1,brk,610);
 eq(z.n[charge+1],865,n+" 解放后被击破回到金刺");
 z=run(n,{...opt,seq:[867,row[charge],865]},1,brk,240);
 eq(z.n,[867,row[charge]],n+" 自编顺序不重排");
 z=run(n,{...opt,skOv:{[charge+1]:865}},charge,brk,end+30);
 eq(z.actions[charge][2],MON.sk[865].n,n+" 击破后手选优先");
 z=run(n,{seq:[870]},0,null,101);
 eq([z.n,z.hp],[[870],10000],n+" 手选失败动作仍耗回合，无伤害");
}
ctx.others=1;
let z=run(guard,{},0,null,310);
eq(z.n,[1019,1016,1017,1016,1017],"首次 Skill11，后续 Skill01+02");
eq(ctx.samples.map(r=>r.slice(0,2)),[["a",150],["ally_0",150],["ally_0",200],["a",150],["a",200]],"Skill11 读取 Skill01 的 150%，连击只选同一人");
ctx.others=0;
z=run(guard,{},1,brk,240);
eq(z.n,[1019,1019],"击破后重新进入正义执行");
console.log("axis399other",checks,"passed");
