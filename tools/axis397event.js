/* node tools/axis397event.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,castAct,onAction,allyAct,apply,teamCnt,drainExtras,sw,actions,turn:()=>turnSeq,turnN:()=>turnId397,punch,pendingX,pendingAha,context:()=>atkCtx,healer:u=>{healBy=u},healFor,sp:()=>sp,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396,fixEvent397};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396,fixEvent397}=ctx.axis;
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


const evt=(id,rank=0,lc=0)=>{
 const [a,b,x]=team([null],{},id);
 Object.assign(a,{eid:rank,lc,lcR:1,startE:0,er:100,autoUlt:false});applyEquip(a);
 Object.assign(x,{wks:"物",ehp:10000});
 return [a,b,x];
};
{
 evt(1310,2);
 probe((t,u,b,x)=>{
  u.st["完全燃烧"]={left:2};
  t.fireEv("break",x);t.fireEv("kill",u);
  eq(t.pendingX.filter(q=>q.uid===u.id).length,1,"流萤 E2 击破和击杀共用次数");
 });
}
{
 evt(1513);probe((t,u,b,x)=>{
  const c=u.cnt||0;b.lastAct="basic";
  for(let i=0;i<4;i++){t.allyAct(b,false);t.teamFire("aFua",b);}
  eq(u.cnt-c,12,"砂金戏浪 普通行动与追击合计六次");
  t.onAction(u,"skill");const after=u.cnt||0;t.teamFire("aFua",b);
  eq(u.cnt-after,2,"施放战技重置");
 });
}
{
 evt(1101,4);probe((t,u,b,x)=>{
  b.lastAct="basic";t.atkAct(b,false,"basic");
  eq(t.marks.filter(m=>m.label==="追击").length,0,"没有风弱点");
  t.apply({type:"weak",target:x.id,wel:"风",duration:2,id:"w"},u);
  t.atkAct(b,false,"basic");t.atkAct(b,false,"basic");
  eq(t.marks.filter(m=>m.label==="追击").length,1,"风弱点后来出现也能追击");
 });
}
{
 evt(1102);probe((t,u,b,x)=>{
  b.lastAct="basic";x.ehc=x.ehx;t.atkAct(b,false,"basic");
  eq(t.marks.some(m=>m.label==="施放战技"),false,"首次不满足希儿条件");
  x.ehc=x.ehx*0.49;t.atkAct(b,false,"basic");t.atkAct(b,false,"basic");
  eq(t.marks.filter(m=>m.label==="施放战技").length,1,"希儿低血条件不空耗");
  eq(t.context()?.u.id,b.id,"希儿自动战技后还原外层攻击者");
 });
}
{
 evt(1104,0,21048);probe((t,u,b,x)=>{
  t.atkAct(u,false,"basic");t.atkAct(u,false,"basic");
  x.broken=true;u.e=0;
  for(let j=0;j<3;j++)t.atkAct(u,false,"basic");
  eq(u.e,6,"梦的蒙太奇只算已破韧的攻击");
 });
}
{
 evt(1202,2);
 probe((t,u,b)=>{
  b.e=0;t.fireEv("kill",b);
  b.st["赐福"]={left:2};t.fireEv("kill",b);t.fireEv("kill",b);
  eq(b.e,35,"停云二魂只计赐福击杀");
 });
}
for(const id of [1408,1321]){
 evt(id);
 probe((t,u,b)=>{
  const k=id===1408?"yj":"zl",who=id===1408?u:b;
  const buff=()=>who.buffs.find(z=>z.key.startsWith(u.id+":"+k+":"));
  who.buffs=who.buffs.filter(z=>!z.key.startsWith(u.id+":"+k+":"));
  t.healer(u);t.healFor(u,"heal");eq(!!buff(),false,"自身治疗不满足 "+id);
  t.healer(b);t.healFor(u,"shield");eq(!!buff(),true,"队友护盾同回合仍触发 "+id);
  const old=buff();t.healFor(u,"heal");eq(old===buff(),true,"有效触发后同回合不重复 "+id);
 });
}
{
 const [a]=evt(1405);
 a.effects.push({id:"check-act",trigger:"atk",allyWho:"self",aAct:["skill"],type:"energy",mode:"fixed",value:7,target:"self"});
 probe((t,u,b)=>{
   u.lastAct="basic";u.e=0;t.castAct(u,"skill",u,true);
   eq(u.e,7,"额外战技按战技识别");
   eq(u.lastAct,"basic","额外战技后恢复行动类型");
   eq(t.context(),null,"额外战技还原攻击上下文");
 });
}
{
 const [a]=evt(1501);a.effects.push({id:"p",type:"energy",value:5,target:"self",mode:"fixed",trigger:"aha",perTn:true});
 get().aha.skillEnergy=0;
 probe((t,u)=>{
  u.e=0;t.pendingAha.push({n:4,from:"测试"},{n:4,from:"测试"});t.drainExtras();t.drainExtras();
  eq(t.turn(),2,"额外阿哈时刻独立回合");eq(u.e,10,"额外阿哈两次均可触发");
 });
}
{
 const [a]=evt(1506);get().sw.uid=a.id;
 a.effects.push({id:"testP",type:"punch",trigger:"xturn",value:1,target:"self",perTn:true});
 probe((t,u,b)=>{
   t.sw.pending=2;t.sw.inUlt=true;t.sw.left=5;
   t.drainExtras();t.drainExtras();
   eq(t.turnN(),2,"银狼额外回合独立编号");
   eq(t.turn(),1,'插入回合后恢复外层编号');eq(t.punch.filter(p=>p.d===1).length,2,'额外回合两次激活');eq(t.actions.filter(a=>a.extra).length,2,"银狼两个额外回合执行");
 });
}
{
 const [a,b]=evt(1405);
 a.beastParalyzed=true;a.lastAct="skill";a.spd=a.base=150;a.act="basic";
 b.spd=b.base=100;b.effects=[];
 const r=simulate(),first=r.actions.find(q=>q.uid===a.id);
 eq(first.paralyzed,true,"麻痹发生");
 eq(r.marks.filter(m=>m.uid===a.id&&m.label==="施放战技"&&m.t===first.t).length,0,"跳过不会再次使用上一招");
}


{
 const [a]=evt(1405);a.tplNotes=["天赋每次击中添加 1 个随机属性弱点、【升华】下无法行动没做","保留"];
 fixEvent397(get());fixEvent397(get());
 eq([a.tplNotes[0].startsWith("填完整七属性顺序"),a.tplNotes[1]],[true,"保留"],"迁移只改原注释");
}
{
 evt(1104,0,23002);
 probe((t,u)=>{
  u.hc=500;
  t.fireEv("hit2",u);const healed=u.hc;
  eq(healed>500,true,"无可取代的东西可治疗");
  t.fireEv("kill",u);eq(u.hc,healed,"无可取代的东西受击和消灭共享次数");
 });
}
{
 const [a,b]=evt(1207);
 a.cnt=2;a.spd=a.base=90;b.spd=b.base=140;b.beastParalyzed=true;
 probe((t,u,v)=>{
   u.cnt=2;const effect=t.fx(u,"ally").find(e=>e.type==="count");
   t.teamFire("ally",v,e=>!e.aAct&&e.note?.includes("回合结束"));
   eq(!!effect && u.cnt===1,true,"驭空回合结束时仍失去一层");
 });
}


for(const id of [1002,1408]){
 const [a,b]=evt(1412);applyDb(b,id);a.skTargets=[b.id];
 probe((t,u,v)=>{
   eq(!!v.st["军功"],true,"秘技施放战技");
   eq(v.buffs.some(q=>q.key.startsWith(v.id+(id===1002?":cc:":":hz:"))),true,"秘技选中队友也触发其天赋 "+id);
 });
}
{
 const [a,b]=evt(1412,1);a.skTargets=[b.id,a.id];applyDb(b,1202);
 probe((t,u,v)=>{
  v.ccLock397="冻结";v.beastParalyzed=true;
  u.cnt=5;t.apply({type:"count",value:1,id:"add",target:"self"},u);
  const title=()=>v.buffs.filter(z=>/:(jw|jwp|e1j):/.test(z.key));
  eq([!!v.st["爵位"],title().length],[true,3],"6点充能授爵");
  eq([!!v.ccLock397,!!v.beastParalyzed],[false,false],"授爵解除控制");
  t.onAction(v,"skill");
  eq([u.cnt,!!v.st["爵位"],title().length],[6,true,3],"辅助战技不触发奇袭");
  t.onAction(u,"skill");
  eq([!!v.st["军功"],!!v.st["爵位"],title().length],[false,false,0],"转移军功清理旧爵位及三项增益");
 });
}



{
 const [a,b]=evt(1412,1);a.skTargets=[b.id];applyDb(b,1002);
 probe((t,u,v)=>{
   u.cnt=5;t.apply({type:"count",value:1,id:"add2",target:"self"},u);
   t.onAction(v,"skill");
   eq(t.marks.filter(m=>m.uid===v.id && m.label==="施放战技").length,1,"对敌战技追加一次奇袭");
   eq([u.cnt,!!v.st["爵位"],!!v.st["军功"]],[0,false,true],"奇袭后归还军功");
 });
}
console.log("TV397 底层事件通过",checks,"项");
