/* node tools/axis397target.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,ENo,mainEn,doFua,setControl397,seal397,ultLock,coverShot397,doBreak,castOther,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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
for(const [n,k] of [[N.ice,114],[N.ice,117],[N.sky,1515],[N.moon,764]]){
 const [x]=team(n),type=k===114?"冻结":k===117?"禁锢":"纠缠";
 eq(enemyOptions396(x,0).includes("cc397"+type),k!==764,n+" 敌人卡控制");
 x["cc397"+type]="*";
 probe((t,a,b,z)=>{
   t.setControl397(z,k,[a]);eq(t.ultLock(a),k===764?"":type,"受击控制 "+k);eq(t.ultLock(b),"","未命中不控制");
   t.doFua(a,a.color,"测试",false);eq(t.marks.filter(m=>m.label==="追击").length,k===764?1:0,"控制期间不能追击");
 });
}
for(const on of [false,true]){
 const [x]=team(N.ice);Object.assign(x,{seq:[114,105],cc397冻结:on?"a":"",spd:130,base:130});
 const r=simulate(),a=r.actions.filter(z=>z.uid==="a");
 eq(!!a[0].allyIce397,on,"冻结跳过");
 eq(!!a[0].act,!on,"跳过实际施放");
 eq(Math.round(a[1].t),on?150:200,"解冻提前");
}
for(const n of ["禁锢","纠缠"]){
 const [x]=team(N.ice);x["cc397"+n]="b";x["delay397"+n]=17;
 probe((t,a,b,z)=>{
   const initial=b.dist;t.setControl397(z,n==="禁锢"?109:1515,[a,b]);
   eq([t.ultLock(a),t.ultLock(b),b.dist-initial],["",n,1700],"手填控制推条 "+n);
 });
}
for(const key of [490,495]){
 const [x,y]=team(N.ice,N.z);Object.assign(x,{seq:[114],cc397冻结:"a"});Object.assign(y,{seq:[key],targetCount396:true});
 get().units[1].beastParalyzed=true;
 const r=simulate(),a=r.actions.find(z=>z.uid==="a"),b=r.actions.find(z=>z.uid==="b");
 eq(!!a.act,true,"赞达尔解除冻结");
 eq(Math.round(a.t),Math.round(10000/170),"拉条到零");
 eq(!!b.act,key===495,"仅命中者解除麻痹");
 eq(r.marks.filter(m=>m.label==="解除控制" && m.t<80).map(m=>m.uid),key===495?["a","b"]:["a"],"清除两种控制");
}
for(const [name,k] of [["业火焚心的影将军",63],["哀歌塞壬•无情无餍的深海妖",671]]){
 const [x]=team(name);Object.assign(x,{seq:[k],choice397:"c",atkWho:"all"});
 const r=simulate();eq(first(r),[0,0,MON.sk[k].sp,0],"手选目标 "+name);
 eq(enemyOptions396(x,0).includes("choice397"),true,"卡片手选");
}
for(const [who,expected] of [["a",[22,12,0,0]],["b",[12,22,12,0]],["d",[0,0,12,22]],["all",[22,22,22,22]]]){
 const [x,y]=team(N.gun,N.ice);Object.assign(x,{seq:[1199,1198],cover397:y.id});Object.assign(y,{seq:[117],atkWho:who});
 const r=simulate();eq(first(r),expected,"掩护支援目标 "+who);
 eq(r.marks.filter(z=>z.label==="掩护支援" && z.t<140).length,1,"一次掩护只支援一次");
}
{
 const [x,y]=team(N.gun,N.ice);Object.assign(x,{seq:[1199],cover397:y.id});Object.assign(y,{seq:[117]});
 probe((t,a,b,gun,ice)=>{
  t.coverShot397(gun,1199,[],[a,b]);t.coverShot397(ice,117,[],[a,b]);eq(gun.help397,ice.id,"无命中不消耗支援");
  gun.frozen=true;t.coverShot397(ice,117,[a],[a,b]);eq(t.marks.some(z=>z.label==="掩护支援"),false,"冻结不支援");
 });
}
for(const [n,k,u] of [[N.moon,763,764],["自动机兵•齿狼（完整）",837,836],[N.sky,1514,1515]]){
 const [x]=team(n);Object.assign(x,{seq:[k,u],second397:"c",spd:240,base:240});
 eq(first(simulate(),89),[MON.sk[u].sp,0,MON.sk[u].sp,0],"指定第二位 "+n);
 x.second397="a";eq(first(simulate(),89),[MON.sk[u].sp,MON.sk[u].sp,0,0],"重合回退 "+n);
}
for(const tgt of ["","z1"]){
 const [x,y]=team(N.boss,N.flower);Object.assign(x,{seq:[59,53],flower397:tgt,atkWho:"d"});Object.assign(y,{seq:[1133,1134],atkWho:"a"});
 const r=simulate(),q=r.actions.filter(z=>z.uid==="z1");
 eq(q[0].eskill,tgt?"破灭":"玄气噬身","跨卡转交");
 eq(first(r,70),tgt?[0,0,0,20]:[10,0,0,0],"破灭锁定");
 eq(q[1].eskill,tgt?"玄气噬身":"破灭","转交不吞原队列");
}
{
 const [x]=team(N.engine);Object.assign(x,{seq:[652,652,651],enchant397_a:"量虚虚",enchant397_b:"虚虚量"});
 const r=simulate();
 eq(first(r),[0,0,0,0],"状态不产生虚假受击");
 eq(r.marks.filter(z=>["量子附魔","虚数附魔","湮灭碰撞"].includes(z.label)).map(z=>[z.uid,z.label]),[["a","量子附魔"],["b","虚数附魔"],["a","湮灭碰撞"],["b","虚数附魔"],["a","虚数附魔"],["b","湮灭碰撞"]],"同类刷新异类碰撞");
}
for(const on of [true,false]){
 const [x,y]=team(N.fog,N.moon);x.latent397=on;applyDb(get().units[0],1305);
 probe((t,a,b,z,q)=>{
  z.hid={};eq(t.mainEn().id,q.id,"主动改选");
  t.doFua(a,a.color,"测试",false);eq(t.marks.find(m=>m.label==="追击").eAll.ord[0],on?z.id:q.id,"追击单独开关");
  eq(t.mainEn().id,q.id,"恢复主动改选");
 });
}
{
 const [x]=team(N.ice);Object.assign(x,{cc397冻结:"*",delay397禁锢:20,second397:"a",enchant397_a:"量",latent397:true});applyMon(x,0);
 eq([x.cc397冻结,x.delay397禁锢,x.second397,x.enchant397_a,x.latent397],[null,null,null,null,null],"切换模板清设置");
}
console.log("TV397 目标与控制通过",checks,"项");
