/* node tools/axis399ctrl.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof setup!=='undefined')setup({byId,hurtEnemy,setHc}); if(typeof probe!=='undefined') return probe({byId,marks,hpCur,shOf,enemyHitRatio,edbAll,edbSnap,points:()=>sp,onAction,blissBasic398,blissApply398,spiral397,utgOn,attackable,setHc,ENo,mainEn,doFua,setControl397,seal397,ultLock,coverShot397,doBreak,castOther,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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

for(const on of [false,true]){
 const [x,y]=team("杰帕德（幻象）（与布洛妮娅）","银鬃炮手（幻象）");
 Object.assign(x,{seq:[1403,1399],focus398:on?"once":"",atkWho:"d"});
 Object.assign(y,{seq:[1198],atkWho:"a",smw:true,entry397:"now"});
 const r=simulate();eq(first(r,70),on?[0,0,10,10]:[10,10,0,0],"同招召唤出的炮手继承集火");
 eq(r.actions.find(z=>z.uid===y.id).t,50,"立即出场");
}
for(const on of [false,true]){
 const [x,y,z]=team(flower,flower,flower);
 Object.assign(x,{seq:[617],blissJoin399:on});
 Object.assign(y,{seq:[618],blissJoin399:on,bliss398_b:"1"});
 Object.assign(z,{seq:[618],frozen:true});
 const r=simulate();
 eq(first(r,55),on?[10,10,0,0]:[5,5,0,0],"冻结者不参与协同，其余各一次");
 eq(r.marks.filter(m=>m.label==="欢乐笑语协同"&&m.t<55).map(m=>m.uid),on?[y.id]:[],"协同不递归");
 eq(r.marks.filter(m=>m.label==="极乐"&&m.t<55).map(m=>m.uid),on?["b"]:[],"协同使用各自施加顺序");
 eq(enemyOptions396(x,0).includes("blissJoin399"),true,"协同选项");
}
for(const id of [5023012,502301201,5022020,undefined]){
 const [x]=team(flower+"•终");Object.assign(x,{pick398:id,elationDelay397:true,elation397_a:true});get().dg.eHit=true;get().spStart=5;
 const newer=[5023012,502301201].includes(id);
 probe((t,a,b,z)=>{
  const d=a.dist;t.spiral397(z,[a],{},0);eq(a.dist-d,newer?2000:3000,"按具体技能编号推条 "+id);
  eq(t.points(),4,"扣一点战技点");
  eq([616,617,619].map(key=>t.enemyHitRatio(z,key)[0]),newer?[2.5,1.3,2.5]:[3,1,3],"具体编号倍率 "+id);
 });
}
for(const [name,firstKey,secondKey] of [["外宇宙之冰（错误）",680,682],["外宇宙之冰（勾魂摄魄的支配者）",1447,1449]]){
 const [x]=team(name);Object.assign(x,{seq:[secondKey,firstKey,secondKey,secondKey],iceStroke399:"a",ccSeq399_冻结:"01",spd:410,base:410});
 const r=simulate();eq(Math.round(r.marks.find(m=>m.label==="冻结").t),98,"冰点前不判，冰点后先未命中再命中 "+name);
 eq(!!r.actions.find(z=>z.uid==="a").allyIce397,true,"命中者跳过行动");
 eq(enemyOptions396(x,0).includes("ccSeq399_冻结"),true,"冻结序列选项");
 applyMon(x,MON.m.findIndex(m=>m.n===N.ice));eq(x.ccSeq399_冻结,null,"换敌人清空序列");
}
{
 const [x]=team("外宇宙之冰（错误）");Object.assign(x,{seq:[683,680],iceChance398:"*",ccSeq399_冻结:"0",iceDelay398:20,base:135,spd:135});
 get().units[0].ccLock397="冻结";
 const r=simulate();eq(Math.round(r.actions.find(z=>z.uid==="a").t),100,"旧冻结不导致未命中的永冬之雨延后");
}
{
 const [x]=team(N.ice);Object.assign(x,{cc397禁锢:"*",ccSeq399_禁锢:"01",delay397禁锢:20});
 probe((t,a,b,z)=>{
  const start=a.dist;
  t.setControl397(z,117,[a,a]);eq(a.dist,start,"同一次施放只判一次");
  t.setControl397(z,117,[a,b]);eq([a.ccLock397,b.ccLock397],["禁锢",null],"各自独立耗位");
  eq(a.dist-start,2000,"命中推条");
  t.setControl397(z,109,[a]);eq(a.dist-start,2000,"另一技能单独耗位");
  t.setControl397(z,117,[a]);eq(a.dist-start,4000,"用完后沿用手选");
 });
}
for(const aim of ["","b","*"]){
 const [x]=team(boss);Object.assign(x,{seq:[293,294,292,292,292],sleep398:"90",sleepChance398:aim,sleepDelay398:50,base:275,spd:275});
 const r=sim(t=>t.setHc(t.byId.a,3000));
 eq(["a","b"].map(id=>Math.round(r.actions.find(z=>z.uid===id).t)),[150,100],"长眠推条独立于纠缠 "+aim);
 eq(r.marks.some(m=>m.uid==="a" && m.label==="纠缠" && m.t<100),aim==="*","纠缠手选独立生效");
}
for(const on of [false,true]){
 const [x]=team(N.engine);get().dg.eHit=on;
 Object.assign(x,{enchant397_a:"量量虚量虚",sealCC398:"a",ccSeq399_缠禁:"01",sealQ399:40,sealI399:60});
 probe((t,a,b,z)=>{
  a.shd={test:{v:50,left:2}};
  const step=()=>t.seal397(z,652,[a,b]);step();step();
  eq(t.shOf(a),50,"同种附魔不碰撞");step();
  eq(t.hpCur(a),on?3950:4000,"异种附魔两次扣血，先扣盾");
  eq(t.hpCur(b),4000,"未附魔者不受伤");
  eq(a.ccLock397,null,"首次手选不缠禁");
  step();step();eq(a.ccLock397,"缠禁","第二次碰撞命中");
  eq(t.hpCur(a),on?3850:4000,"第二次碰撞");
  eq(a.e,0,"不触发额外受击回能");
 });
 eq(enemyOptions396(x,0).includes("sealI399"),true,"碰撞选项");
}
console.log("axis399ctrl",checks,"checks passed");
