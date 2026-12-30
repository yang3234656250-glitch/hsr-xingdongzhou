/* node tools/axis399coverage.js index.html [result.json]
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop,"    return { actions, marks, END, punch"]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(globalThis.setup)globalThis.setup({byId,smnDo,attackable});\n"+loop).replace("    return { actions, marks, END, punch","    globalThis.last={U,guard,t};return { actions, marks, END, punch")+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON}=ctx.axis;
const init=structuredClone(get());

// 在各自独立的 S 中实跑整场，不调用内部伤害函数，也不写 localStorage。
assert.equal(MON.m.length,562);
const index=new Map(MON.m.map((m,i)=>[m.n,i]));
function card(i,j,active=false) {
 const z={id:"x"+j,kind:"enemy",effects:[]};
 applyMon(z,i);assert.equal(z.mon,MON.m[i].n);
 Object.assign(z,{ehp:50,vor:false,noAct:active?(!MON.m[i].s || !!z.noAct):true,opening:0,smw:j>0,tough:300});
 delete z.phs;
 return z;
}
function run(i,sw,n,skill,bearer,active=false){
 const m=MON.m[i], hero=sw?"银狼":"丹恒", r={i,enemy:m.n,hero,n,skill,bearer,active}, issues=[];
 try{
 const a={id:"a",kind:"ally",hp:5000,def:500,effects:[]},z=card(i,0,active),units=[a,z];
 set({...structuredClone(init),cycles:active?2:1,c0:active?150:105,cn:100,spStart:5,units,events:[],dg:{...init.dg,mt:5,noBrk:false,eHp:true,eHit:active,strict399:true,seed399:12345}});
 applyDb(a,sw?1506:1002);
 Object.assign(a,{atk:3000,spd:110,act:"skill",autoUlt:sw,cr:80,cd:120});
 if(sw){a.elation=true;a.el=80;applyEquip(a);for(const e of a.effects)if(e.sk==="swq")e.off=true;
   Object.assign(get().sw,{uid:a.id,swq:false,start:100,auto:true});
 }
 if(active){
    Object.assign(z,{ehp:1e7,atkWho:"rot",spd:180,base:180});
    r.idle=!!z.noAct;
 }
 if(n>1)z.phs=Array(n-1).fill(50).concat(5e7).join(",");
 if(bearer)units.push(Object.assign(card(index.get(bearer),1),{smw:false,ehp:5e7}));
 if(skill!=null) {
   for(const [nm,count,alt] of m.smn[skill]){
      const name=m.smP&&alt?.[0]?alt[0]:nm,slot=index.get(name);
      if(slot==null){issues.push("召唤模板缺失 "+name);continue;}
      for(let j=0;j<(count||1);j++)units.push(card(slot,units.length-1));
   }
 }
 ctx.last=null;
 ctx.setup=({byId,smnDo,attackable})=>{
   if(skill!=null) {
      r.smP=!!m.smP;
      r.pending=units.slice(2).filter(z=>byId[z.id].smwW).length;
      smnDo(byId.x0,skill,MON.sk[skill],byId.a);
      r.joined=units.slice(2).filter(z=>!byId[z.id].gone && byId[z.id].spawnedBy==="x0").length;
   }
   r.initial=attackable().length;
 };
 const res=simulate(true);
 const {U,guard,t}=ctx.last, e=U.find(k=>k.id==="x0");
 const acts=res.actions.filter(q=>q.uid==="a" && (sw?q.ult:q.act==="skill"));
 const changes=res.marks.filter(x=>x.uid==="x0" && x.label==="转阶段");
 const hps=U.filter(u=>u.kind==="enemy");
 Object.assign(r,{attacks:acts.length,guard,phase:Number(e.ph||0)+1,changes:changes.length,hp:Math.round(e.ehc*100)/100,
    lock:e.zcS?"重创":m.hpFloor?"锁血":m.immuneDmg?"免伤":bearer?"分摊":e.gone?"退场":e.ehc>0?"在场":"未归类",
    hits:res.trace399.filter(x=>x.k==="伤害").length,trace:res.trace399.length,
    re:acts.filter(q=>q.re!=null).map(q=>Math.round(q.re*1e6)/1e6)});
 if(!Number.isFinite(t)||guard>=3000)issues.push("卡轴");
 if(sw && r.re.length!==r.changes)issues.push("银狼续放数与阶段数不同");
 if(!active&&!acts.length)issues.push("无目标攻击");
 if(!active && !sw && !m.immuneDmg && !acts.some(x=>x.paid399))issues.push("未记录逐段");
 if(hps.some(x=>!Number.isFinite(x.ehc)||!Number.isFinite(x.ehx)))issues.push("非数值生命");
 if(res.actions.some((q,i,l)=>!Number.isFinite(q.t)||i>0&&q.t<l[i-1].t-1e-6))issues.push("行动时间异常");
 if(res.actions.some(q=>q.paid399 && !(Number.isFinite(q.paid399.total)&&q.paid399.total>=0)))issues.push("伤害异常");
 if(r.re.some((v,i)=>!(v>0&&v<(i?r.re[i-1]:1))))issues.push("续放比率异常");
 if(active){r.enemyTurns=res.actions.filter(q=>q.uid==="x0").length;if(!r.idle && !r.enemyTurns)issues.push("无行动");}
 else if(bearer){r.ownerHp=U.find(k=>k.id==="x1").ehc;if(r.hp!==50||r.ownerHp>=5e7)issues.push("共享生命异常");}
 else if(skill==null){
   if(m.hpFloor && (e.gone || e.ehc<m.hpFloor))issues.push("低于锁血");
   if(m.immuneDmg && (e.gone || e.ehc!==50))issues.push("免伤异常");
   if(n===1 && m.p?.some(k=>MON.sk[k]?.zc) && (!e.zcS||e.gone))issues.push("重创异常");
   if(n===1 && !m.hpFloor && !m.immuneDmg && !e.zcS && !e.gone)issues.push("存活未退场");
   if(n>1 && r.changes!==(sw?n-1:1))issues.push("阶段次数");
   if(n>1 && !sw && e.ehc!==(n>2?50:5e7))issues.push("余段穿透");
 }
 else {
   if(!m.smP && (!r.joined||r.pending!==r.joined))issues.push("召入数量");
   if(m.smP && (r.pending||r.joined||r.initial<2))issues.push("被动召唤开场人数");
   if(sw && r.changes!==n-1)issues.push("银狼跨阶段召唤数");
   if(!sw && r.changes>1)issues.push("单次战技越过阶段");
 }
 }catch(err){issues.push("异常 "+String(err.stack).split("\n").slice(0,4).join(" "));}
 finally{delete ctx.setup}
 if(issues.length)r.issues=issues;
 return r;
}

const rows=[];
for(let i=0;i<MON.m.length;i++){
 const m=MON.m[i],ns=Object.keys(m.ph||{}).map(Number);
 rows.push(run(i,false,1,null,null,true));
 for(const sw of [false,true]) {
   for(const n of [1,...ns])rows.push(run(i,sw,n));
   for(const owner of m.shareTo||[])rows.push(run(i,sw,1,null,owner));
   for(const k of Object.keys(m.smn||{}))rows.push(run(i,sw,ns[0]||1,+k));
 }
}
const count=(arr,key)=>Object.fromEntries([...new Set(arr.map(key))].map(k=>[k,arr.filter(x=>key(x)===k).length]));
const live=rows.filter(z=>z.active);
const counts={active:{runs:live.length,acted:live.filter(x=>x.enemyTurns>0).length,idle:live.filter(x=>x.idle).length,turns:live.reduce((s,x)=>s+(x.enemyTurns||0),0),maxGuard:Math.max(...live.map(x=>x.guard||0)),issues:live.filter(x=>x.issues).length}};
for(const hero of ["丹恒","银狼"]){
 const a=rows.filter(x=>!x.active&&x.hero===hero),solo=a.filter(x=>x.skill==null&&!x.bearer),sm=a.filter(x=>x.skill!=null);
 counts[hero]={templates:new Set(a.map(x=>x.i)).size,runs:a.length,multi:solo.filter(x=>x.n>1).length,
  phases:solo.reduce((s,x)=>s+(x.changes||0),0),extra:solo.reduce((s,x)=>s+(x.re?.length||0),0),maxGuard:Math.max(...a.map(x=>x.guard||0)),
  shared:a.filter(x=>x.bearer).length,summons:sm.length,smP:sm.filter(x=>x.smP).length,joined:sm.filter(x=>x.joined>0).length,summonPhases:sm.reduce((s,x)=>s+(x.changes||0),0),summonExtra:sm.reduce((s,x)=>s+(x.re?.length||0),0),units:sm.reduce((s,x)=>s+(x.joined||0),0),
  end:count(solo,x=>x.lock),issues:count(a.flatMap(x=>x.issues||[]),z=>z.slice(0,40))};
}
if(process.argv[3])assert(/\.json$/i.test(process.argv[3]),"只允许输出 .json 文件");
if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify({counts,rows},null,2));
console.log(JSON.stringify(counts));
if(rows.some(r=>r.issues)){console.error(rows.filter(x=>x.issues).slice(0,5));process.exitCode=1;}
