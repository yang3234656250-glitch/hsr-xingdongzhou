/* node tools/axis399char.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace("        if (actor.broken && !actor.frozen) { actor.broken = false;", "        if(globalThis.watchAfter399 && actor.id===\"z0\")watchAfter399(actor); if (actor.broken && !actor.frozen) { actor.broken = false;").replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,actE,ecF,shOf,shAbsorb,cut397,hasWk,allyDefM,eDmgM,eAtkOf,hpCur,allyAct,hitEns,ENo,bounceHits,weakSet,ctxAtk:(u,k)=>atkCtx={u,k},castAct,current398:r=>curRec=r,dotRecs,edbAll,ENo,mainEn,doFua,setControl397,seal397,ultLock,coverShot397,doBreak,castOther,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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


{
 team(N.fog,N.gun);applyDb(get().units[0],1405);
 probe((t,a,b,x,y)=>{
  const skill=()=>t.dbSnap(a,x).find(q=>q[0]==="dmg"&&q[1]==="s")[2];
  eq(skill(),40,"两名可攻击敌人");
  y.coreCharging=true;eq(skill(),20,"不可攻击的敌人不计入那刻夏战技增伤");
  y.coreCharging=false;y.hid=true;eq(skill(),40,"可被弹射的潜伏目标仍计入");
  y.hid=false;y.repair398=1;eq(skill(),20,"修复时不可攻击");
 });
}
{
 team(N.fog);let a=get().units[0];applyDb(a,1405);
 Object.assign(a,{autoUlt:false,startE:140,ultAfter:["z0#1#in"],anaOrder:"物火冰雷风量虚"});get().cycles=1;
 const states=[];ctx.watchAfter399=z=>states.push(z.wk.map(w=>[w.el,w.left]));
 const r=simulate();delete ctx.watchAfter399;
 eq(r.ultMarks[0].t,50,"敌人首回合中释放终结技");
 eq(states.slice(0,3),[[["all",1],["物",3]],[["物",2]],[["物",1]]],"插大后升华至下次回合开始，天赋弱点计满3回合");
}
{
 const [x]=team(N.fog);x.hidV=50;
 let a=get().units[0];applyDb(a,1405);Object.assign(a,{autoUlt:false,startE:140,ultAfter:["z0#1#in"]});
 const r=simulate();
 eq(r.ultMarks[0].edb.some(q=>q[0]==="vuln"&&q[2]===50),false,"解除潜伏后破绽持续至回合开始，回合中插大不再享受");
}
for(const [n,v] of [[1,75],[3,100],[4,0]]){
 const [x]=team("「哲学的胎儿」星期日");Object.assign(x,{layers396:n,tough:30,layerShield398:v});
 get().dg.noBrk=false;
 probe((t,a,b,x)=>{
  x.tcur=t.toughMax(x);eq(x.tcur,30*n,"韧性总量");
  t.cut397(x,29);eq(t.shOf(a),0,"未耗尽第一层无盾");
  t.cut397(x,1);eq(t.shOf(a),v,"首层耗尽即给盾");
  t.cut397(x,999);eq(t.shOf(b),n*v,"跨层及末层，每层只给一次");
  t.cut397(x,999);eq(t.shOf(a),n*v,"重复削空不再加盾");
  t.shAbsorb(a,25);eq(t.shOf(b),Math.max(0,n*v-25),"另一名队友继承剩余盾量");
  x.ph=1;eq(t.hasWk(x,"风"),false,"第二阶段未获得全属性弱点");
  x.ph=2;eq(t.weakSet(x).size,7,"第三阶段效果 StackWeakness");
 });
}
for(const mode of ["now","next",""]){
 for(const [noBrk,pts] of [[true,10],[false,0],[false,10]]){
  const [x]=team("王下一桶");Object.assign(x,{bucketWhen:mode,tough:300});applyDb(get().units[0],1405);Object.assign(get().dg,{oAtk:true,noBrk,oCutPts:pts});
  probe((t,a,b,x)=>{
   eq(t.hasWk(x,"风"),!!mode,"进战攻击与是否计算削韧无关 "+mode+" "+noBrk+" "+pts);
   if(mode&&!noBrk)eq(x.oCut||0,mode==="now"?pts*3:0,"首次/下次开关");
  });
 }
}
for(const mode of [false,true]){
 const [x,y]=team(N.gun,N.ice);Object.assign(x,{cover397:y.id,coverRatio399:mode,eatk:100,coverDmg398:33});get().dg.eHit=true;
 eq(enemyOptions396(x,0).includes("coverRatio399"),true,"炮手参数选项");
 probe((t,a,b,gun,ice)=>{
  const c=t.byId.c,d=t.byId.d,pool=[a,b,c,d];
  t.coverShot397(gun,1199,[],pool);t.coverShot397(ice,117,[b],pool);
  eq(pool.map(z=>Math.round(4000-t.hpCur(z))),mode?[105,153,105,0]:[33,33,33,0],"掩护追击分开算主副目标，保留手填");
  eq(pool.map(z=>z.e),[12,12,12,0],"受到掩护追击恢复12能量");
  t.coverShot397(ice,117,[b],pool);
  eq(t.marks.filter(m=>m.label==="掩护支援").length,1,"一次支援只追击一次");
 });
 applyMon(x,MON.m.findIndex(m=>m.n===N.fog));eq(!!x.coverRatio399,false,"切换敌人清除设置");
}
for(const k of [23019,21021,21007,20008])for(const fixed of [false,true]){
 team(N.gun);const [a,b]=get().units;applyDb(a,k===23019?1202:1211);Object.assign(a,{lc:k,lcR:1,["assumeLc"+k]:fixed});b.er=120;applyEquip(a);
 probe((t,u,v)=>{
  const e=u.effects.find(e=>e.eq==="lc"&&e.type==="energy");
  if(e.trigger!=="start")t.apply(e,u,u.color);
  eq(Math.round(v.e*100),e.value*(fixed?100:120),"光锥 "+k+" 实际触发和充能开关");
 });
}
console.log("axis399char",checks,"checks passed");
