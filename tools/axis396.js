/* node tools/axis396.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,mazePts396};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,migrateTpl,mazePts396}=ctx.axis;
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

for(let mode of [false,true])for(let id of [1202,1211,1205,1307,1104,1006,1412,1408]){
 const [a,b]=team(undefined,{fixedEnergy:mode,bailuEnd:mode,bladeLater:mode,arcDouble:mode,freezeResist:mode,mazeDisplay:mode,oAtk:id===1006},id);
 a.eid=6;applyEquip(a);Object.assign(b,{er:120,startE:0});
 for(const e of a.effects)if(e.frz||e.type==='hitd'&&/^秘技/.test(e.note))e.off=false;
 probe((t,u,v,x)=>{
   if(id===1202 || id===1412 || id===1408){
     const key={1202:'ult',1412:'skill',1408:'start'}[id];
     for(const e of u.effects.filter(e=>e.type==='energy' && e.trigger===key && e.target!=='self')){
       const prev=v.e;
       t.apply({...e,target:'b',off:false},u);
       eq(Math.round((v.e-prev)*1000),e.value*(mode?1000:1200),id+" 回能 "+e.note);
     }
   }
   if(id===1211){
     t.apply(u.effects.find(e=>e.trigger==='ult'&&e.type==='state'),u);
     for(let i=0;i<2;i++)t.fireEv('hit2',v);
     eq(v.st.生息.used,2,'第二次受击');
     t.fireEv('hit2',v);eq([!!v.st.生息,v.e],[!mode,mode?8:0],"生息用尽");
     t.fireEv('hit2',v);eq(v.e,mode?8:0,"生息不可重复结束");
   }
   if(id===1205){t.apply(u.effects.find(e=>e.bk==='dyb'),u);eq(!!u.buffs.find(b=>b.key.includes(':dyb:')).lse,mode,'地狱变');}
   if(id===1307) eq(x.dots[0].n,mode?62:33,"奥迹两笔叠加");
   if(id===1104){t.apply(u.effects.find(e=>e.frz),u);eq(!!x.frozen,!mode,"霜晶造物冻结");}
   if(id===1006)eq(x.oCut,mode?60:30,"银狼秘技");
 });
}
for(const legacyMel of [false,true])for(const reverse of [false,true]){
 const [a,b]=team(undefined,{legacyMel},1506);applyDb(b,1503);
 Object.assign(a,{el:30,spd:130,rP:329});b.eid=1;applyEquip(a);applyEquip(b);
 if(reverse)[get().units[0],get().units[1]]=[b,a];
 probe((t,u)=>eq([u.dist,t.elBattle(u)],[legacyMel&&!reverse?10000:6000,40],"瞬息欢愉进战顺序"));
}
{
 const [,,x,y]=team(["丰饶灵兽•奎木","狈影"]);y.smw=true;
 probe((t,a,b,x,y)=>{x.ehc=999;t.smnDo(x,983,MON.sk[983]);eq([y.gone,y.ehc],[false,999],"啸聚同步当前生命");});
}
{
 const [,,x,y,z]=team(["始作画者，无量塔绘世","吞神子嗣","吞神子嗣"]);y.smw=z.smw=true;
 probe((t,a,b,x,y,z)=>{
   t.smnDo(x,355,MON.sk[355]);eq([y.paintStacks,y.dist,z.gone],[1,10000,true],"人外魔境 1");
   t.smnDo(x,355,MON.sk[355]);eq([y.paintStacks,y.dist,z.paintStacks,z.dist],[2,0,1,10000],"人外魔境 2");
   t.smnDo(x,355,MON.sk[355]);eq([z.paintStacks,z.dist],[2,0],"无新召唤物仍触发");
 });
}
{
 const boss="勾魂摄魄的支配者",ice="外宇宙之冰（"+boss+"）",fire="外宇宙之炎（"+boss+"）";
 const [,,,y,z]=team([boss,ice,fire]);y.monWeak="火风";z.monWeak="冰风";
 probe((t,a,b,x,y,z)=>{
   const hp=x.ehc;t.hurtEnemy(y,50,a);eq(hp-x.ehc,50,"唤声灵形联动");
   t.killEnemy(y,a);eq(t.monOf(z).w,"冰风火","继承弱点去重");
   eq(MON.m.find(m=>m.n===fire).w||"","","未修改原模板");
 });
 team([boss,ice,boss]);
 probe((t,a,b,x,y,z)=>{const hp=x.ehc;t.hurtEnemy(y,50,a);eq([x.ehc,z.ehc],[hp,hp],"同名首领不误联动");});
}
{
 const [,,x,y]=team(["霜晶造物","霜晶造物"]);
 Object.assign(x,{res396:"冰:45 雷 -10 物：150",layers396:2,tough:90});y.tough=90;
 probe((t,a,b,x,y)=>{
   const r=t.monOf(x).rs;
   eq([r.冰,r.雷,r.物],[45,-10,100],"按卡指定抗性");eq(t.monOf(y).rs?.雷??null,null,"抗性不串卡");
   eq([t.toughMax(x),t.toughMax(y)],[180,90],"按卡指定韧性层数");
   eq(t.edbAll().rs[x.id].冰,45,"伤害快照读取手填抗性");
 });
 applyMon(x,0);eq([!!x.layers396,!!x.res396],[false,false],"换模板重置");
 get().tv=395;migrateTpl(get());eq(get().tv>=396,true,"至少完成 TV396 迁移");
 const old=JSON.stringify(get());migrateTpl(get());eq(JSON.stringify(get())===old,true,"迁移幂等");
}
for(const mode of [false,true]){
 const [,,x]=team(["「新人克星」尤尔"],{blastDeath:mode});
 x.seq=[959];x.spd=130;
 const r=simulate();eq(r.marks.some(m=>m.uid==="x0"&&m.label==="被消灭"),mode,"自爆消灭开关");
}
eq(mazePts396[1317],30,"乱破秘技");
for(const freezeRetry of [false,true])for(const thawNoPull of [false,true]){
 const [a,b,x]=team(["「新人克星」尤尔"],{thawNoPull,freezeRetry});
 Object.assign(a.effects.find(e=>e.frz),{off:false,trigger:"start"});x.seq=[957,958];x.spd=100;
 const acts=simulate().actions.filter(m=>m.uid==="x0");
 eq([acts[0].frz,acts[1].t,acts[1].eskill],[true,thawNoPull?200:150,MON.sk[freezeRetry?957:958].n],"冻结跳招与拉条独立");
}
for(const [boss,key] of [["贪欢的神颅",1239],["贪欢的神颅（历战余响）",1249]]){
 const [,,x,y,z]=team([boss,"命运的大手（紧握·火量虚）","命运的大手（紧握·冰量虚）"]);y.smw=z.smw=true;delete y.tough;delete z.tough;
 probe((t,a,b,x,y,z)=>{
   eq([y.gone,z.gone],[true,true],"手等召唤");
   t.smnDo(x,key,MON.sk[key]);eq([y.gone,!!y.noAct,z.gone],[false,true,true],"按勾选顺序登场一只");
   eq([t.toughMax(y),t.monOf(y).w],[180,"火量虚"],"按形态读取手属性");
 });
}
for(const [name,tn,w] of [["杰帕德（幻象·1004024）",450,"物雷虚"],["蕉研组的谐乐蕉师（3003015）",900,"火冰雷虚"]]){
 const [,,u]=team([name]);delete u.tough;
 probe((t,a,b,x)=>eq([t.toughMax(x),t.monOf(x).w],[tn,w],"独立模板"));
}
console.log("综合专项通过",checks,"项");
