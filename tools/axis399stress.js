/* node tools/axis399stress.js index.html
 * 仅在独立 VM 中插入观测点，不写页面、用户队伍或浏览器存储。 */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const file=process.argv[2]||"index.html";
let source=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const bootstrap="  syncInfoRows(S);   // 说明行";
assert.equal(source.split(bootstrap).length,2);source=source.slice(0,source.indexOf(bootstrap));
function insert(pattern,code,after=false){
 assert.equal(source.split(pattern).length,2,pattern);
 source=source.replace(pattern,()=>after?pattern+code:code+pattern);
}
insert("              run[index](rec);","              watch.stream(rec,index);\n");
insert("      const go = (d, uid, en1) => {","\n        if(d)watch.calc(d.total);",true);
insert("const rawHit399 = (en, a, killer, linkedLoss=false, pending=null, viaPlay397=false) => {"," watch.damage(a);",true);
insert("    if (guard > 3000) {",`    {
  const snapshot=()=>JSON.stringify([U.map(u=>[u.id,u.ehc,u.ph,u.e,u.gone,u.tcur]),sp,actions.length,marks.length,dotRecs.length,ultMarks.length]);
  const prev=snapshot();
  const prior=watch.count;
  settleDmg();settleDmg();
  watch.final(U,prev===snapshot() && prior===watch.count);
    }
`);
source+="  globalThis.axis={simulate,applyDb,applyEquip,applyMon,MON,DB,teamDmg,syncInfoRows,syncSw,get:()=>S,set:s=>{S=s}};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx=vm.createContext({console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}});
vm.runInContext(source,ctx,{filename:file,timeout:15000});
const {get,set,DB,MON,applyDb,applyEquip,applyMon,syncInfoRows,syncSw}=ctx.axis;
const base=structuredClone(get());
const step=new vm.Script("globalThis.result=axis.simulate(true);globalThis.d1=axis.teamDmg(result);globalThis.d2=axis.teamDmg(result);");
const report={templates:DB.chars.length,cases:0,passes:0,streams:[0,0,0,0],rawHits:0,phaseChanges:0,phaseCases:0,heroActions:0,heroUlts:0,heroFollowups:0,failures:[]};
assert.ok(report.templates>=99);
function valid(x,key,nonnegative=false){
 if(!Number.isFinite(x)||nonnegative&&x<-1e-8) throw Error(key+"="+String(x));
}
function setup(c,eid,mode){
 const n=mode===0?3:5;
 const [a,b,...rest]=["hero","mate",...Array.from({length:n},(_,i)=>"x"+i)].map((id,i)=>({
  id,name:id,kind:i<2?"ally":"enemy",base:100,spd:110,effects:[],hp:6400,atk:3150,def:1450,cr:72,cd:112,be:80,er:118
 }));
 const s={...structuredClone(base),units:[a,b,...rest],cycles:3,spStart:5,events:[],ultSeq:{},dg:{...base.dg,eHp:true,strict399:true,eHit:false,noBrk:mode===2,mt:mode===0?2:1,seed399:7331}};
 set(s);
 applyDb(a,c.id);applyDb(b,c.id===1009?1106:1009);
 Object.assign(a,{eid,act:mode===0?"skill":"basic",actOv:mode===2?{1:"skill",2:"basic",3:"skill"}:{},spd:157,autoUlt:true,skTargets:["mate"],ultTargets:["mate"]});
 if(c.id===1209||c.id===1305)Object.assign(a,{fuaPlan397:"1*01",fuaRate399:60,yanCrit397:"*101",critRate399:72});
 if(c.id===1405)Object.assign(a,{anaFirst398:true,anaOrder:"风冰虚量物雷火"});
 if([1004,1009,1108,1405,8005,8006,1312].includes(c.id))a.bounceCut398=5;
 if(c.id===1506){
  // 银狼 LV.999 在旧模板中还单独保留 E1 和 E2 开关。
  for(const z of a.effects.filter(z=>z.type==="swr" && (z.sk==="e1" || z.sk==="e2")))z.off=eid===0;
  s.sw.start=180;
 }
 if(a.maxE>0)a.startE=a.maxE;
 Object.assign(b,{act:"basic",autoUlt:false,spd:119});
 applyEquip(a);
 for(const [i,z] of rest.entries()){
  const name=mode===2&&i===4?"「所有或一无所有」":"银鬃近卫";
  applyMon(z,MON.m.findIndex(m=>m.n===name));assert.equal(z.mon,name);
  Object.assign(z,{phs:mode===1?"80,400,32000":mode===2?"1,2000,88000":"150,1200,120000",ehp:150,tough:mode===0?60:120,monWeak:"物火冰雷风量虚",spd:102+i*8,atkWho:i%2?"mate":"hero",dice:false});
 }
 syncInfoRows(s);syncSw();
 if(c.id===1506){assert.equal(s.sw.e1,eid===6);assert.equal(s.sw.e2,eid===6);} assert.equal(a.eid,eid);
 return s;
}
function test(c,eid,mode){
 setup(c,eid,mode);const seen=new WeakSet();let phases=0;
 ctx.watch={
  count:0,
  stream(rec,i){assert.ok(!seen.has(rec),"重复结算同一记录 "+rec.uid+" / "+rec.seq);seen.add(rec);report.streams[i]++;},
  calc(x){valid(x,"伤害总值",true)},
  damage(x){valid(x,"实际伤害",true);this.count++;report.rawHits++},
  final(units,idempotent){
   assert.ok(idempotent,"重复结算改变最终血量、状态或事件");
   for(const z of units){
    for(const k of ["e","ehc","hc","tcur","ph","turns"])if(z[k]!=null)valid(z[k],z.id+"."+k);
    if(z.kind==="enemy")phases+=z.ph||0;
   }
  }
 };
 step.runInContext(ctx,{timeout:5000});
 const r=ctx.result;
 const scanned=new WeakSet();
 function scan(data,key){
   if(typeof data==="number"){if(Number.isNaN(data))throw Error(key+"=NaN");return;}
   if(!data||typeof data!=="object"||scanned.has(data))return;
   scanned.add(data);
   for(const k of Object.keys(data))scan(data[k],key+"."+k);
 }
 scan(r,"result");
 assert.ok(!r.stats.loop&&!r.stats.cap,"触发死循环或动作数上限");
 valid(ctx.d1,"全队伤害",true);assert.equal(ctx.d1,ctx.d2,"重复求和不一致");
 let last=-1;
 for(const z of r.actions){
  valid(z.t,"行动值",true);assert.ok(z.t+1e-6>=last,"行动值倒退 "+last+"→"+z.t);last=z.t;
  if(z.uid==="hero")report.heroActions++;
 }
 for(const z of [...r.actions,...r.ultMarks,...r.marks,...r.dots]){
  valid(z.t,"事件时点",true);
  if(z.paid399){valid(z.paid399.total,"已付伤害",true);for(const row of z.paid399.tw||[])valid(row[1],"伤害权重",true);}
 }
 for(const e of Object.values(r.eH).flat())for(const k of ["d","v","w"])if(e[k]!=null)valid(e[k],"能量."+k);
 for(const z of r.trace399)if(/NaN|Infinity/.test(z.msg))throw Error(z.msg);
 report.phaseChanges+=phases;if(phases)report.phaseCases++;
 report.heroUlts+=r.ultMarks.filter(z=>z.uid==="hero").length;
 report.heroFollowups+=r.marks.filter(z=>z.uid==="hero"&&z.key&&z.label==="追击").length;
}
for(const c of DB.chars)for(const eid of [0,6])for(const mode of [0,1,2]){
 report.cases++;
 try{test(c,eid,mode);report.passes++}
 catch(e){report.failures.push({id:c.id,name:c.name,eid,mode,error:e.message,stack:e.stack?.split("\n").slice(1,4).join(" ")})}
}
console.log(JSON.stringify(report,null,2));
if(report.failures.length||report.phaseCases===0||report.rawHits===0)process.exitCode=1;
