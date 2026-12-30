/* node tools/axis398ctrl.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof setup!=='undefined')setup({byId,hurtEnemy,setHc}); if(typeof probe!=='undefined') return probe({byId,marks,edbAll,edbSnap,points:()=>sp,onAction,blissBasic398,blissApply398,spiral397,utgOn,attackable,setHc,ENo,mainEn,doFua,setControl397,seal397,ultLock,coverShot397,doBreak,castOther,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,enemyOptions396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,enemyOptions396}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}


const N={ice:"可可利亚，虚妄之母（幻象）",z:"第一位天才，隐德来希，赞达尔",gun:"银鬃炮手",moon:"月夜天马",sky:"月夜天马（狮震八方）",boss:"不死神实•幻胧",flower:"破灭玄莲",fog:"黑潮参议",engine:"反物质引擎"};
function team(...names){
 const a=["a","b","c","d"].map(id=>({id,name:id,kind:"ally",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,maxE:300,startE:0,turnE:20,er:100,autoUlt:false,act:"basic"}));
 const e=names.map((n,i)=>{
  const z={id:"z"+i,kind:"enemy",spd:100,base:100,effects:[]};
  applyMon(z,MON.m.findIndex(m=>m.n===n));assert.equal(z.mon,n);
  return Object.assign(z,{atkWho:"a",spd:200-i*30,base:200-i*30,phs:null,dblN:1,noAct:false});
 });
 set({...structuredClone(init),cycles:3,dg:{...init.dg,eHit:false,eHp:false,mt:1,noBrk:true},units:[...a,...e],events:[]});
 return e;
}
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.z0,t.byId.z1);try{return simulate()}finally{delete ctx.probe}}
const delta=(r,id,t=85)=>r.eH[id].filter(m=>m.t>0&&m.t<t).reduce((s,m)=>s+m.d,0);
const first=(r,t=85)=>["a","b","c","d"].map(id=>delta(r,id,t));

const flower="乐变化天人",wolf="自动机兵•齿狼（完整）（模拟宇宙）",bear="自动机兵•灰熊（完整）（模拟宇宙）",boss="冥魂渡者，死龙残躯，玻吕刻斯",king="步离战首•呼雷";
function sim(setup){ctx.setup=setup;try{return simulate()}finally{delete ctx.setup}}
for(const [name,n] of [[flower,1],[flower+"（错误）",2]]){
 const [x,y]=team(name,flower);get().spStart=5;
 Object.assign(x,{bliss398_a:"1101",elationDelay397:true,blissPoints398:1});
 probe((t,a,b,z,q)=>{
  t.blissApply398(z,[a,b]);eq([a.blissOwner398,b.blissOwner398],[z.id,null],"手填实际命中");
  t.spiral397(z,[a,b],{},0);eq(t.points(),5-n,"极乐螺旋");
  t.blissApply398(z,[a,b]);t.blissBasic398(a);eq(t.points(),6-n,"普攻解除");
  t.spiral397(z,[a,b],{},0);eq(t.points(),6-n,"不重复扣");
  t.blissApply398(z,[a]);eq(a.blissOwner398,null,"未命中不施加");
  t.blissApply398(z,[b]);eq(a.blissOwner398,null,"没受击不施加");
 });
}
{
 const [x]=team(flower);x.seq=[617,619];x.bliss398_a="11";get().units[0].act="skill";get().spStart=5;
 const r=simulate();eq(r.marks.filter(m=>m.label==="极乐").length>=2,true,"再次附加");
}
for(const [name,key] of [["无望冽风的幻灭者",412],["芒寒色正的银骑士",522],["无望冽风的幻灭者•虚妄之母",122]]){
 const [x]=team(name);x.breakGuard398=true;x.breakAuto397=true;
 probe((t,a,b,z)=>{
   eq(t.edbSnap(z).find(e=>e[0]==="coreDR")?.[2],50,"破竹未击破减伤 "+key);
   t.doBreak(z,a,"物",60);
   eq(t.edbSnap(z).find(e=>e[0]==="coreDR"),null,"击破移除 "+key);
   eq(t.edbSnap(z).find(e=>e[0]==="vuln")?.[2],100,"原易伤 "+key);
 });
}
for(const cfg of ["20,30","30,30","50,50"]){
 const [x,y]=team(king,N.ice);Object.assign(x,{seq:[455,453,453,453],rip398:cfg});Object.assign(y,{seq:[117],spd:100,base:100});
 get().units.slice(0,4).forEach(z=>z.spd=120);
 const r=simulate(),first=id=>Math.round(r.actions.find(m=>m.uid===id).t);
 const [a,b]=cfg.split(",").map(Number);
 eq(first("b"),Math.round((10000+a*100)/120),"裂地非主目标受影响");
 eq(first(y.id),100+b,"裂地其余敌人");
}
{
 const [x]=team("外宇宙之冰（错误）");Object.assign(x,{seq:[683,680],iceChance398:"a",iceDelay398:20,base:135,spd:135});
 const r=simulate();eq(["a","b"].map(id=>Math.round(r.actions.find(z=>z.uid===id).t)),[120,100],"永冬冻结命中后延迟");
}
{
 const [x]=team(boss);Object.assign(x,{seq:[293,294,292,292,292],sleep398:"90",sleepChance398:"*",sleepDelay398:50,base:275,spd:275});
 const r=sim(t=>t.setHc(t.byId.a,3000));eq(["a","b"].map(id=>Math.round(r.actions.find(z=>z.uid===id).t)),[150,100],"长眠纠缠");
}
function setupPair(){
 const [x,y]=team(wolf,bear);
 for(const z of [x,y])Object.assign(z,{phs:"1000,1000,1000",seq:[575],spd:100,base:100});
 x.rebuild398=true;get().dg.eHp=true;get().units.slice(0,4).forEach(z=>z.spd=5);
}
for(const phase of [1,2])for(const unit of ["z0","z1"]){
 setupPair();const r=sim(({byId,hurtEnemy})=>{byId.z0.ph=phase;byId.z1.ph=phase;hurtEnemy(byId[unit],2000,byId.a)});
 eq(r.actions.filter(z=>z.uid===unit).slice(0,2).map(z=>!!z.repair398),[true,true],"修复两回合");
 eq(r.marks.find(z=>z.label.endsWith("重构"))?.from,"恢复 "+((unit==="z0"?250:150)*(phase===2?2:1))+" 生命","重构比例");
}
for(const phase of [1,2]){
 setupPair();probe((t,a,b,x,y)=>{
   x.ph=y.ph=phase;t.hurtEnemy(x,2000,a);eq(t.attackable().map(z=>z.id),[y.id],"重构中不可选");
   t.hurtEnemy(y,2000,a);
   eq(phase===1?[x.ph,y.ph]:[x.gone,y.gone],phase===1?[2,2]:[true,true],"双倒");
 });
}
console.log("TV398 极乐、长眠、重构和破竹通过",checks,"项");
