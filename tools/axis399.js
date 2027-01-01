/* node tools/axis399.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace("      const go = (d, uid, en1) => {","      globalThis.swCut=swCut; const go = (d, uid, en1) => {").replace("    return { actions, marks, END, punch","    globalThis.finalU=U;return { actions, marks, END, punch").replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,apply,fx,cut397,doBreak,teamFire,negOf,hasWk,toughHit,attackable,swRe,swU,settleDmg,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,dbSnap,shAmt,healAmt,endTurn,stNow,statVal,shOf,shAbsorb,actions,ultMarks,dotRecs,trace399,rawHit399,source399,cut397});\nif(globalThis.phase2){endBar(byId.x0,byId.a);marks.length=0;}\n"+loop)+
  "  globalThis.axis={rows399,sample399,first399,compare399,HITS,due399,stream399,simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,dmgCalc,dmgEntry,dmgOf,STG};})();";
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
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.x0,t.byId.x1,t.byId.x2);try{return simulate(true)}finally{delete ctx.probe}}

const {due399,stream399,rows399,sample399,first399,compare399,HITS}=ctx.axis;
const base="银鬃近卫";
eq(due399([["重生",100+1e-10],["手选",100],["分身",100.01]]),{at:100,kind:"重生",ties:["重生","手选"]},"容差内稳定优先");
eq(due399([["重生",undefined],["通常",0]]).kind,"通常","空计时跳过");
eq(stream399([[{t:0,seq:4}],[{t:0,seq:3}],[{t:0,seq:2}],[{t:0,seq:1}]],[0,0,0,0]),3,"先产生的持续伤害");
eq(stream399([[{t:10,seq:1}],[{t:9,seq:3}]],[0,0]),1,"行动值优先");
eq(stream399([[],[]],[0,0]),-1,"空队列");
const rows=Object.values(HITS).flatMap(x=>Object.values(x));eq(rows.length,56,"分段表");
for(const r of rows)eq(r.every(v=>Number.isFinite(v)&&v>0) && Math.abs(r.reduce((a,b)=>a+b,0)-1)<0.02,true,"权重范围 "+JSON.stringify(r));
function basic(id=1002,strict399=true,params={},n=2){
 const us=team(Array(n).fill(base),{strict399},id),[a,b,x,y]=us;
 Object.assign(a,{atk:3000,spd:110,act:"skill",autoUlt:false,anaFirst398:true,bounceCut398:5});
 b.spd=10; get().cycles=1;
 for(const z of us.slice(2))Object.assign(z,{monWeak:"风冰虚",spd:1,tough:300,ehp:1000000});
 Object.assign(x,params);return us;
}
for(const [id,n] of [[1002,4],[1004,5],[1405,5]]){
 const [a]=basic(id);const r=simulate(true);
 const groups=r.trace399.filter(x=>x.k==="伤害"||x.k==="削韧").slice(0,n*2);
 eq(groups.map(x=>x.k),Array(n).fill(["削韧","伤害"]).flat(),"逐段同步 "+id);
 eq(groups.filter(x=>x.k==="伤害").map(x=>x.uid),id===1002?Array(4).fill("x0"):id===1004?["x0","x0","x1","x0","x1"]:["x0","x1","x0","x1","x0"],"命中顺序 "+id);
 eq(Math.abs(r.actions[0].paid399.total-dmgOf(r.actions[0],a).total)<1e-7,true,"回显 "+id);
}
{
 basic();const ref=simulate(true).actions[0].paid399.total;
 basic(1002,true,{phs:"5,1000000"});const r=simulate(true),x=ctx.finalU.find(z=>z.id==="x0");
 eq(Math.abs(r.actions[0].paid399.total/ref-0.3)<1e-7,true,"首段换血截断");
 eq([x.ph,x.ehc],[1,1000000],"旧条余段不穿透");
 eq(r.trace399.filter(z=>z.k==="阶段").some(z=>z.msg.includes("换血")),true,"阶段原因");
 basic(1002,true,{phs:"5,1000000",tough:10});const r2=simulate(true);
 eq(ctx.finalU.find(z=>z.id==="x0").ehc,1000000,"本次击破不再打新血条");
 eq(r2.dots.some(z=>z.stale399),true,"旧管标记");
 basic(1002,false,{phs:"5,1000000"});eq(!!simulate(true).actions[0].paid399,false,"不开试算沿用旧规则");
 basic(1004,true,{phs:"5,1000000"});eq(simulate(true).actions[0].paid399.hits,[1,4],"换血后弹射转移");
 basic(1004,true,{phs:"5,1000000"},1);eq(simulate(true).actions[0].paid399.hits,[1],"单目标弹射截断");
 basic(1004,true,{gepShield399:"x1"});const g=simulate(true);
 eq(ctx.finalU.find(z=>z.id==="x0").ehc,1000000,"整击免伤");
 eq(g.marks.filter(z=>z.label==="屏障解除").length,1,"只消耗一次屏障");
 eq(g.actions[0].paid399.hits,[0,2],"他人正常承伤");
}
{
 const [a,b,x]=basic(1305,true,{pick398:1002040,lv:95,check398:"100/0/85,100/0/85,50/0/*"});
 a.ratioTrace=true;
 probe((t,u,v,x)=>{
  const test=i=>t.apply({id:"check"+i,type:"dot",target:x.id,dk:"灼烧",value:10,duration:1},u,u.color);
  test(0);eq(x.dots?.length||0,0,"基础抵抗");
  t.apply({id:"rr",type:"state",target:x.id,stKey:"演绎",value:1,duration:2},u,u.color);
  test(1);eq(x.dots?.length,1,"演绎实际降低效果抵抗");test(2);
  eq(t.trace399.filter(x=>x.k==="检定").length,3,"星号判定有记录");
 });
 eq(x.roll398??null,null,"不写入原卡");
}
{
 const f=(seed)=>Array.from({length:10},(_,i)=>sample399(seed,"角色",i));
 eq(f(111),f(111),"同种子复现");eq(f(111).some((v,i)=>v!==f(112)[i]),true,"不同种子");
 eq(f(111).every(v=>v>=0&&v<100),true,"判定范围");
}
for(const p of [0,100]){
 const [a]=basic(1305);a.fuaPlan397="*";a.fuaRate399=p;
 const r=simulate(true);eq(r.marks.filter(x=>x.label==="追击" && x.uid==="a").length,p===0?0:1,"追击概率边界 "+p);
}
for (const inverse399 of [false,true]){
 const [a,b,x]=team(["自动机兵•齿狼"],{eHp:false});
 Object.assign(x,{spd:100,seq:[575],timing398:true,pick398:1013020,inverse399});get().cycles=5;
 const r=simulate(true);eq(r.actions.filter(x=>x.uid==="x0").slice(0,2).map(x=>Math.round(x.t)),[100,inverse399?180:225],"间隔对照");
 eq(r.trace399.some(x=>x.msg.includes("DelayRatio")),true,"记录间隔");
}
{
 basic();const r=simulate(true);const a=compare399(r);
 eq(first399(a,a),null,"相同轴");eq(first399(a,[{...a[0],t:a[0].t+.01}]).cause,"行动值","第一处时间变化");
 eq(first399(a,[{...a[0],energy:12345}]).cause,"能量","能量差异");
 eq(first399(a,[]).cause,"事件数量","无另一侧");
 for(const k of ["行动值","回能","伤害","增益覆盖","优先级","削韧"])eq(rows399(r,k).length>0,true,k);
}
get().tv=398;migrateTpl(get());eq(get().tv>=399,true,"迁移");   // tv 400 起只要求迁移到不低于 399
console.log("TV399 引擎通过",checks,"项");
