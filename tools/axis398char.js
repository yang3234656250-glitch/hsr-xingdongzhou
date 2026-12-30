/* node tools/axis398char.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,actE,allyAct,hitEns,ENo,bounceHits,weakSet,ctxAtk:(u,k)=>atkCtx={u,k},castAct,current398:r=>curRec=r,dotRecs,edbAll,ENo,mainEn,doFua,setControl397,seal397,ultLock,coverShot397,doBreak,castOther,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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

for(const on of [false,true]){
 team("霜晶造物",N.fog,N.gun,N.ice,N.moon);
 const u=get().units[0];applyDb(u,1405);Object.assign(u,{anaFirst398:on,anaOrder:"物火冰雷风量虚",anaPoemE398:on?18:""});
 probe((t,a,b,x,y)=>{
  eq(t.bounceHits(a,"s",5).counts,on?[1,1,1,1,1]:[2,1,1,1,0],"普通战技分段");
  t.apply({type:"dbuf",mode:"rx",dsc:"rsn",value:1,bk:"p_lx",count:"own",duration:1,target:"a"},b,b.color);
  eq(t.bounceHits(a,"s",5).counts,on?[2,2,2,1,1]:[3,2,1,1,1],"理性之诗分段");
  eq(t.actE(a,"skill"),on?48:30,"理性之诗回能手填");eq(t.actE(a,"basic"),20,"普攻不吃额外回能");
  t.endTurn(a);eq(t.actE(a,"skill"),30,"回合结束");
  t.ctxAtk(a,"s");eq(t.hitEns().length,on?5:4,"分段与实际受击一致");
  y.wk=[{el:"all",left:1}];a.lastAct="skill";
  t.allyAct(a,false);
  eq(t.dotRecs.filter(d=>d.sup==="s").map(d=>d.en),[y.id],"优先揭露目标");
  eq(t.mainEn().id,x.id,"额外战技不改主目标");
 });
}
for(const opt of ["Sky","Love","Sea","All","None"]){
 team(N.ice);const [a,b]=get().units;applyDb(a,1415);a["poem"+opt+"398"]=true;a.assumePoems=opt==="All";b.er=120;
 probe((t,u,y)=>{
  for(const [k,n] of [["Sky","天空"],["Love","浪漫"],["Sea","海洋"]]){
   const e=u.effects.find(e=>e.type==="energy" && e.note.includes("献予「"+n+"」之诗"));
   y.e=0;t.apply({...e,target:y.id,tgTpl:null,ptp:null},u,u.color);
   eq(Math.round(y.e*100),Math.round(e.value*(opt==="All"||opt===k?100:120)),"独立诗歌回能 "+opt+n);
  }
 });
}
for(const frozen of [false,true]){
 const [x]=team("可可利亚（完整）");x.seq=[316];get().units[1].ccLock397="冻结";
 if(frozen)get().units[2].ccLock397="冻结";
 const r=simulate();eq(first(r),frozen?[20,20,20,0]:[10,10,10,0],"碎冰锁定和追加");
 eq(r.marks.filter(m=>m.label==="碎冰震荡追击" && m.t<80).length,frozen?1:0,"追加一次");
}
for(const k of [1163,1474]){
 const [x]=team(k===1163?"蚀蛰虫":"蚀蛰虫（遮天蔽日的噬星蠹）");x.seq=[k];get().units[3].ccLock397="纠缠";
 eq(first(simulate()),[0,0,0,10],"角击优先纠缠 "+k);
}
for(const key of [true,false]){
 const [x]=team("惊梦剧团的甜猿泰山（错误）");Object.assign(x,{seq:[737,731],ice737398:key?"a":"",targetCount396:true,spd:130,base:130});
 eq(enemyOptions396(x,0).includes("ice737398"),true,"疯狂畅饮开关");
 const r=simulate();eq(!!r.actions.find(z=>z.uid==="a").allyIce397,key,"无盾时手选冻结");
}
for(const k of ["a","b","*",""]){
 const [x]=team(N.engine);Object.assign(x,{seq:[652,652],enchant397_a:"量虚",enchant397_b:"虚虚",sealCC398:k,sealDelay398:10,spd:275,base:275});
 const r=simulate(),match=k==="a"||k==="*";
 eq(r.marks.filter(z=>z.label==="缠禁").map(z=>z.uid),match?["a"]:[],"仅异种碰撞 "+k);
 eq(Math.round(r.actions.find(z=>z.uid==="a").t),match?110:100,"缠禁延后");
}
for(const on of [false,true]){
 const [x,y]=team("杰帕德（完整）",N.ice);Object.assign(x,{seq:[430,423],atkWho:"d",focus398:on?"once":""});Object.assign(y,{seq:[117],atkWho:"a"});
 const r=simulate();eq(first(r),on?[0,0,0,10]:[10,0,0,0],"集火转交");
 eq(enemyOptions396(x,0).includes("focus398"),true,"集火选项");
}
for(const on of [false,true]){
 const [x,y]=team(N.gun,N.ice);Object.assign(x,{cover397:y.id,anaNoRes397:on,coverDmg398:50});applyDb(get().units[0],1405);
 probe((t,a,b,gun,ice)=>{
  const e=t.fx(a,"ult").find(z=>z.bk==="sh");t.apply(e,a,a.color);t.coverShot397(gun,1199,[],[a,b]);t.coverShot397(ice,117,[b],[a,b]);
  eq(t.marks.filter(z=>z.label==="掩护支援").length,on?0:1,"升华阻止追击");
  gun.wk=[];t.coverShot397(ice,117,[a],[a,b]);eq(t.marks.filter(z=>z.label==="掩护支援").length,1,"未消耗支援");
 });
}


for(const on of [false,true]){
 const [x,y]=team(N.fog,N.moon);x.latentBounce398=on;applyDb(get().units[0],1214);
 eq(enemyOptions396(x,0).includes("latentBounce398"),true,"纯弹射选项");
 probe((t,a,b,z,q)=>{
  z.hid=true;
  t.ctxAtk(a,"f");eq(t.mainEn().id,on?z.id:q.id,"无指定首段弹射");
  t.ctxAtk(a,"s");eq(t.mainEn().id,q.id,"主动战技避开潜伏");
  a.tplId=1405;t.ctxAtk(a,"s");eq(t.mainEn().id,q.id,"有指定首段的战技仍避开潜伏");
 });
}
{
 team("霜晶造物",N.fog,N.gun,N.ice,N.moon);
 const u=get().units[0];applyDb(u,1405);Object.assign(u,{anaOrder:"物火冰雷风量虚"});
 probe((t,a,b,x,y)=>{
  t.current398({uid:a.id,act:"skill",db:[["rx","rsn",1]]});
  t.ctxAtk(a,"s");eq(t.hitEns().length,5,"原战技仍用诗歌快照");
  const count=()=>Object.values(t.byId).flatMap(z=>z.wk||[]).filter(w=>w.key.includes(":ana")).length;
  t.castAct(a,"skill",a);
  eq(count(),5,"不占回合的新战技不得沿用已到期理性之诗");
  eq(t.dotRecs.find(z=>z.sup==="s").db.some(b=>b[0]==="rx" && b[1]==="rsn"),false,"额外战技伤害不含已过期诗歌");
 });
}
console.log("TV398 角色、回能与选敌通过",checks,"项");
