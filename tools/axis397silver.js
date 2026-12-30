/* node tools/axis397silver.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace("      const go = (d, uid, en1) => {","      globalThis.swCut=swCut; const go = (d, uid, en1) => {").replace("    return { actions, marks, END, punch","    globalThis.finalU=U;return { actions, marks, END, punch").replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,apply,fx,cut397,doBreak,teamFire,negOf,hasWk,toughHit,attackable,swRe,swU,settleDmg,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\nif(globalThis.phase2){endBar(byId.x0,byId.a);marks.length=0;}\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,dmgCalc,dmgEntry,dmgOf,STG};})();";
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
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.x0,t.byId.x1,t.byId.x2);try{return simulate()}finally{delete ctx.probe}}

function swTeam(name,hp="1200,1200,5000000"){
 const [a,b,x]=team([name],{noBrk:true},1506);
 get().units.splice(1,1);
 Object.assign(a,{autoUlt:true,elation:true,spd:150,el:80,atk:2500,cr:80,cd:120});
 applyEquip(a); for(const e of a.effects)if(e.sk==="swq")e.off=true;
 Object.assign(get().sw,{uid:a.id,swq:false,start:100,auto:true});
 Object.assign(x,{phs:hp,vor:false,noAct:true});
 return [a,x];
}
const one=MON.m.filter(m=>m.r==="B"||m.r==="L"||m.ph), rows=[],cases=[];
for(const m of one){
 const keys=Object.keys(m.ph||{}),sets=keys.length?keys:["2"];
 for(const k of sets){
  const n=+k, hp=Array(n-1).fill(1200).concat(5e7);
  const [a,x]=swTeam(m.n,hp.join(","));
  get().cycles=1;
  const r=simulate(),changes=r.marks.filter(m=>m.label==="转阶段" && m.uid===x.id);
  const acts=r.actions.filter(z=>z.ult&&z.uid==="a" && z.t===0);
  const seq=acts.map(z=>Math.round((z.re??1)*100));
  const ok=changes.length===n-1 && acts.length===n && seq.every((v,i)=>!i||v<seq[i-1]&&v>0);
  rows.push({name:m.n,rank:m.r,known:!!keys.length,phases:n,changes:changes.length,seq,ok});
 }
}
for(const r of rows)eq(r.ok,true,r.name+" "+r.phases+"管");
function dual(boss,companions,bars=2,opt={}){
 const [a,,x,...zz]=team([boss,...companions],{noBrk:true},1506);
 get().units.splice(1,1);get().cycles=1;
 Object.assign(a,{autoUlt:true,elation:true,spd:150,el:80,atk:2500,cr:80,cd:120});
 applyEquip(a); for(const e of a.effects)if(e.sk==="swq")e.off=true;
 Object.assign(get().sw,{uid:a.id,swq:false,start:100,auto:true});
 for (const z of zz)Object.assign(z,{ehp:opt.other||800,noAct:true});
 Object.assign(x,{phs:Array(bars-1).fill(opt.hp||1200).concat(5e7).join(","),vor:false,noAct:true,...opt.cfg});
 ctx.phase2=!!opt.phase2;
 const r=simulate(),changes=r.marks.filter(m=>m.label==="转阶段"&&m.uid==="x0"&&m.t===0);
 delete ctx.phase2;
 const acts=r.actions.filter(z=>z.uid==="a"&&z.ult&&z.t===0);
 const result={boss,companions,bars,start:opt.phase2?2:1,details:acts.map(z=>z.swPhase397),changes:changes.length,re:acts.filter(a=>a.re!=null).length,seq:acts.map(z=>Math.round((z.re??1)*100)),events:r.marks.filter(m=>m.t===0).map(m=>m.label)};
 cases.push(result);return result;
}
const core="反造物主，流溢之恨",parts=["被囚禁的秘所思","被操弄的逻各斯"],bear="诛尽杀绝的灭星兽",limbs=["反物质引擎","灾虐的右手","黎明的左手"];
for(const suffix of ["","（承露天人）"])dual(core+suffix,parts.map(p=>p+suffix),3);
dual(bear,limbs,2,{hp:6000});dual(bear,limbs,2,{hp:2400});
dual("末日兽",limbs.map(p=>p+"（末日兽）"));
dual("「齐响诗班」神主日",["旧梦的回声"],3);
dual("「哲学的胎儿」星期日",["旧梦的回声"],3);
dual("狮震八方•皎阳似火的飞翼兽",["月夜天马（狮震八方）"]);
dual("「石心十人」诡弈砂金",["「所有或一无所有」"]);
dual("「石心十人」诡弈砂金",["「所有或一无所有」（诡弈砂金·败罚）"]);
dual("孤注一掷的掷骰者",["「所有或一无所有」（孤注一掷的掷骰者）"]);
dual("万色返空主，归寂",["银鬃近卫"],3,{other:50000000});
dual("万色返空主，归寂",["银鬃近卫"],3);
dual("万色返空主，归寂",[],4,{cfg:{vor:true}});
dual("勾魂摄魄的支配者",["外宇宙之冰（勾魂摄魄的支配者）","外宇宙之炎（勾魂摄魄的支配者）"]);
dual("枯茎朽骨的引路人",["哀悯长臂（风虚）","哀悯长臂（冰量）"]);
for (const suffix of ["","（承露天人）"])dual(core+suffix,parts.map(p=>p+suffix),3,{phase2:true});
for (const b of ["「齐响诗班」神主日","「哲学的胎儿」星期日"])dual(b,["旧梦的回声"],3,{phase2:true});
dual("万色返空主，归寂",["银鬃近卫"],3,{phase2:true,other:50000000});
dual("昔在、今在、永在的剧目",["「同音共律的来日」","「身陷樊笼的往昔」"],2,{cfg:{figure397:"hp"}});
dual("火花大会@Official（承露天人）",[],2);
dual("冥魂渡者，死龙残躯，玻吕刻斯",[],2);
for(const phase2 of [false,true])for(const die of ["「所有或一无所有」","「所有或一无所有」（诡弈砂金·败罚）"])dual("「石心十人」诡弈砂金（完整）",[die],3,{phase2});
for(const phase2 of [false,true])dual("昔在、今在、永在的剧目（完整）",["「同音共律的来日」（完整）","「身陷樊笼的往昔」（完整）"],3,{phase2,cfg:{figure397:"hp"}});
const expected="10,10,00,11,00,10,10,10,10,10,11,10,22,23,11,11,10,10,10,10,10,11,11,11,10,10,10,10,22,11".split(",");
eq(cases.length,expected.length,"组合数");
cases.forEach((c,i)=>{
 eq(String(c.changes)+c.re,expected[i],c.boss+" 组合 "+i);
 if(c.start===2)eq(c.details[0].phases[0].endsWith("2→3"),true,"第二次转阶段");
 if(expected[i]==="10")eq(c.details[0].blocks.length>0,true,c.boss+" 具体阻断原因");
});
{
 const [a,b,x,y]=team(["银鬃近卫","「所有或一无所有」"],{noBrk:true},1506);
 get().sw.uid=a.id;
 probe((t,u,v,x,y)=>{
  t.settleDmg();const hp=x.ehc,hp2=y.ehc;
  ctx.swCut({total:100,tw:[[x.id,1,1]],hitIds:[x.id,y.id],hits:[2,2]}, {},x,u);
  eq([hp-x.ehc,hp2-y.ehc],[100,0],"免疫位不能把已剔除的伤害再分一次");
 });
}
{
 const [a,x]=swTeam("万色返空主，归寂","100,500");
 probe((t,u,v,x)=>{
   t.settleDmg();const rec={};
   ctx.swCut({total:100,tw:[[x.id,1,1]],hitIds:[x.id],hits:[1]},rec,x,u);
   eq([x.ph,x.ehc,t.swRe.length],[1,500,0],"最后一击恰好换血时无余段");
 });
}
console.log("银狼跨阶段通过",rows.length,"组单体",cases.length,"组组合，共",checks,"项");
if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify({rows,cases}));
