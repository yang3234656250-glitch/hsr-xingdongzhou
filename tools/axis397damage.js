/* node tools/axis397damage.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const impactHook=src.includes("swHit(z,d.total*share);")?"swHit(z,d.total*share);":"hurtEnemy(z,d.total*share,killer,false,pend);";
assert.equal(src.split(impactHook).length,2,"银狼逐段入口必须唯一");
const program=src.slice(0,src.indexOf(hook)).replace(impactHook,"globalThis.impact.push([rec.t,z.id,z.ph,d.total*share,z.ehc]);"+impactHook)+  "  globalThis.axis={setRef:r=>R_REF=r,simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,migrateTpl,dmgCalc,dmgEntry,dmgOf,STG};})();";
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
function swTeam(name,hp="1200,1200,5000000"){
 const [a,b,x]=team([name],{noBrk:true},1506);
 get().units.splice(1,1);
 Object.assign(a,{autoUlt:true,elation:true,spd:150,el:80,atk:2500,cr:80,cd:120});
 applyEquip(a); for(const e of a.effects)if(e.sk==="swq")e.off=true;
 Object.assign(get().sw,{uid:a.id,swq:false,start:100,auto:true});
 Object.assign(x,{phs:hp,vor:false,noAct:true});
 return [a,x];
}

function run(name,hp="1200",extras=[]){
 const [a,x]=swTeam(name,hp);
 const seeds=structuredClone(get());const all=team(extras.map(z=>z[0]),{noBrk:true},1506);
 set(seeds);get().cycles=1;
 for(const [i,z] of extras.entries()){const u=all[i+2];u.id="xx"+i;u.noAct=true;u.ehp=z[1];delete u.phs;get().units.push(u);}
 ctx.impact=[];
 let r=simulate();ctx.axis.setRef(r);
 const acts=r.actions.filter(u=>u.t===0&&u.uid==="a"&&u.ult);

 const actual=ctx.impact.filter(m=>m[0]===0), dm=acts.map(z=>dmgOf(z,a));
 eq(Math.round(dm.reduce((s,d)=>s+d.total,0)),Math.round(actual.reduce((s,m)=>s+m[3],0)),name+" 显示与逐段实伤一致（含致命段溢出）");
 eq(dm.reduce((s,d)=>s+d.hits.reduce((a,b)=>a+b,0),0),actual.length,name+" 命中总段数");
 for(const id of new Set(actual.map(m=>m[1]))){
   const sum=dm.reduce((s,d)=>s+d.total*(d.tw ? d.tw.find(row=>row[0]===id)?.[1]||0 : +(d.hitIds[0]===id)),0);
   eq(Math.round(sum),Math.round(actual.filter(m=>m[1]===id).reduce((s,m)=>s+m[3],0)),name+" 各目标实伤 "+id);
 }
 return dm.map(d=>d.hits);
}
eq(run("霜晶造物","1"),[[1]],"首段清场");
eq(run("霜晶造物","1,1"),[[1],[1]],"二次施放清场");
eq(run("霜晶造物","1,5000000"),[[1],[99]],"跨阶段保留余段");
eq(run("「石心十人」诡弈砂金","1,5000000",[["「所有或一无所有」",1]]),[[1,0]],"骰子免伤阻止续放");
eq(run("「石心十人」诡弈砂金","1,5000000",[["「所有或一无所有」",1],["霜晶造物",5e7]]),[[1,0,66]],"免伤与重分配");
eq(run("「齐响诗班」神主日","1,5000000",[["旧梦的回声",2]]),[[1,0]],"承伤本体待换血");
eq(run("诛尽杀绝的灭星兽","6000,5000000",[["反物质引擎",800],["灾虐的右手",800],["黎明的左手",800]]),[[2,2,1]],"部件退场");
eq(run("霜晶造物","1",[["旧梦的回声",5e7]]),[[1,99]],"异抗性目标重分配");
eq(run("「所有或一无所有」","55",[["旧梦的回声",5e7]]),[[0,50]],"首选免伤");
console.log("银狼实伤和退场重分配通过",checks,"项");
