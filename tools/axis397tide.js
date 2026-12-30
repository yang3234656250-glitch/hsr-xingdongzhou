/* node tools/axis397tide.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,tideStart397,tideSettle397,tideLive397,hpCur,hpNow,setHc,doHeal,takeHit,eDmgM,enTp,lethalCap,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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

const boss="蚀心影魔•浑流奔涌的腐坏者",parts=["黑潮蚀刃","黑潮蚀斧","黑潮参议","黑潮朽弓"].map(s=>s+"（蚀心影魔）");
for(const [i,n] of parts.entries()){
 const m=MON.m.find(x=>x.n===n);
 eq([m.s,m.h,m.tn,m.a,m.tidePart397],[i%2?150:180,0.465,90,66.666664,i+1],"四种专用卡");
}
for(const mode of ["off","two","on"]){
 const [a,b,x]=team([boss,parts[0],parts[2],...(mode==="two"?[boss]:[])],{eHit:true});
 if(mode!=="off")x.tideAV397=100;
 probe((t,a,b,x,y,z)=>{
    t.tideStart397(x,860);
    y.broken=true; y.tcur=0;
    t.hurtEnemy(y,10050,a);
    if(mode!=="on"){eq(y.gone,true,"无唯一匹配首领时不启用");return}
    eq([y.ehc,y.tideDebt397,t.enTp(y),y.broken,y.tcur],[1,51,true,false,300],"锁血并恢复韧性");
    t.hurtEnemy(y,50,a);eq(y.tideDebt397,101,"负载累积");
    t.hurtEnemy(z,10002.5,a);eq([z.hid,z.tideDebt397],[true,3.5],"参议潜伏");
    eq(t.lethalCap(z)===Infinity,true,"弹射不在1血中断");
    t.setHc(a,50); t.takeHit(a,100,x,true);
    eq([a.hc,a.tideDebt397,!!a.gone],[1,51,false],"我方暂缓致命");
    const heal=v=>t.doHeal({id:"test",type:"heal",mode:"flat",value:0,flat:v,target:a.id},b,b.color);
    heal(30);eq([a.hc,a.tideDebt397],[1,21],"治疗先还负载");
    heal(41);eq([a.hc,!!a.tideDebt397],[21,false],"治疗剩余回血");
    t.setHc(b,50);t.takeHit(b,50,x,true);
    eq(Math.round(t.eDmgM(x,a)*100),109,"三个负载目标加9%");
    t.tideSettle397();
    eq([!!y.gone,!!z.gone,!!a.gone,!!b.gone],[true,true,false,true],"清算区分已治愈");
    eq(t.marks.filter(m=>m.label==="负载清算").length,1,"只清算一次");
 });
}
{
    const [a,b,x]=team([boss,parts[1],"黑潮蚀刃"],{eHit:true});x.tideAV397=1;x.tideDR397=true;x.phs="10000,10000";
 probe((t,a,b,x,y,z)=>{
   t.hurtEnemy(y,10002,a);
   eq([y.tideDebt397,y.ehc],[3,1],"专属造物开局已有负载");
   eq(t.edbAll().m[x.id].find(z=>z[0]==="coreDR")?.[2],99,"可选减伤");
   t.tideStart397(x,863);
   eq(t.tideLive397(z),false,"普通造物隔离");
   t.hurtEnemy(x,20000,a);
   eq([x.ehc,x.ph],[1,0],"首领暂不转阶段");
   t.tideSettle397();eq([x.ehc,x.ph],[10000,1],"清算转阶段");
   eq(t.edbAll().m[x.id].some(z=>z[0]==="coreDR"),false,"造物退场清减伤");
 });
}
{
 const [a,b,x]=team([boss,parts[1]],{eHit:true});x.tideAV397=25;x.spd=x.base=100;x.seq=[860];
 const result=simulate(), marks=result.marks.filter(m=>m.label==="负载清算");
 eq(marks[0]?.t,125,"按手选行动值清算");
}
{
 const [a,b,x]=team([boss,parts[3]],{eHit:true});x.tideAV397=1;x.phs="10000,10000";
 probe((t,a,b,x,y)=>{
   t.tideStart397(x,860);
   t.hurtEnemy(x,11000,a);t.tideSettle397();
   eq([x.ph,!!y.gone],[1,true],"转阶段清理存活随从");
 });
}
console.log("axis397tide",checks,"passed");
