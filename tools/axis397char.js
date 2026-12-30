/* node tools/axis397char.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(probe)return probe({byId,marks,edbAll,apply,fx,atkAct,onAction,teamFire,dbSnap,onAha,fireAll,castOther,useSP,sp:()=>sp,pool:()=>pool,weakSet,ctrHit,endTurn,tickSt,negOf,allyAct,stats,fireEv});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},dmgCalc,dmgEntry,dmgOf,fixChar397,bounceHits};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,dmgCalc,dmgEntry,dmgOf}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}

function team(id,eid=0){
 const units=["a","b","x","y","z","w","v"].map((id,i)=>({
    id,name:id,kind:i<2?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300,wks:"冰火雷"
 }));
 set({...structuredClone(init),cycles:5,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false}});
 const a=units[0];applyDb(a,id);
 Object.assign(a,{eid,startE:0,autoUlt:false,act:"skill"});
 applyEquip(a);
 applyDb(units[1],1312);
 return a;
}
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.x);simulate();}

const {fixChar397,bounceHits}=ctx.axis;
const round=n=>Math.round(n*1e7)/1e7;
const calc=(u,k,r={})=>dmgCalc(u,dmgEntry(u,k),{db:[],edb:[],...r});
for(const [gifts,sp,stock,pool,left,burn] of [["红恍恍",0,0,4,1,2],["恍红",0,0,1,1,0],["恍红恍",0,1,4,2,2],["红红",5,0,4,5,1],["红".repeat(21),1,0,0,2,0],["",1,0,0,2,0]]){
 const a=team(1501,2);a.sparkPay=true;a.sparkGifts=gifts;get().spStart=sp;
 probe((t,u,b)=>{
  u.sparkStock=stock;const p=t.pool(),c=b.cnt||0;
  t.onAction(u,"ebasic");
  eq([t.pool()-p,t.sp(),(b.cnt||0)-c],[pool,left,burn],"强普前礼物 "+gifts);
  eq(u.sparkStock,0,"先扣爆点");
 });
}
for(const sp of [0,5]){
 const a=team(1501);a.sparkPay=true;get().spStart=sp;
 a.effects.find(e=>e.type==="sp"&&e.trigger==="skill").off=false;
 probe((t,u,b)=>{
  const p=t.pool(),c=b.cnt||0;
  const short=t.onAction(u,"skill");
  eq([short,t.pool()-p,t.sp(),(b.cnt||0)-c],[!sp,sp?2:0,sp,sp?1:0],"满点先付费；空点不发礼");
 });
}
for(const rank of [0,3]){
 const a=team(1501,rank);
 const diff=calc(a,"b2",{sparkTraps:2}).mult-calc(a,"b2",{sparkTraps:1}).mult;
 eq(round(diff),rank?0.44:0.4,"三魂互动陷阱倍率");
}
for(const [plan,n,want] of [["101",0,[1,1,2,2]],["",0,[0,0,0,0]],["101",3,[1,2,3,4]],["01",2,[0,1,1,1]]]){
 const a=team(1305);a.fuaPlan397=plan;
 probe((t,u,b,x)=>{
  for(let i=0;i<n;i++)x.st["负面"+i]={left:4};
  for(let i=0;i<want.length;i++){
    t.onAction(u,"skill");
    eq(t.marks.filter(m=>m.label==="追击").length,want[i],"真理医生逐次结果与保底");
  }
 });
}
{
 const a=team(1305);a.ratioTrace=true;
 probe((t,u,b,x)=>{
  x.st.a={left:4};x.st.b={left:4};t.onAction(u,"skill");
  eq(t.marks.filter(m=>m.label==="追击").length,0,"演绎不提前增加负面");
  t.atkAct(u,false,"skill");eq(t.negOf(x),3,"演绎计入负面");
  t.onAction(u,"skill");eq(t.marks.filter(m=>m.label==="追击").length,1,"下次战技保底");
  t.atkAct(u,false,"skill");eq(t.negOf(x),3,"演绎刷新不叠加");
  eq(x.st["演绎"].left,2,"演绎两回合");
 });
}
for (const [dmg,shield,active] of [[5,10,true],[10,10,true],[11,10,false],[0,50,false],[10,0,false]]) {
 team(1209);probe((t,u,b,x)=>{
  t.apply({type:"state",target:u.id,stKey:"智剑连心",value:1,duration:1},u,u.color);
  u.shd={test:{v:shield}};t.apply({id:"hit",type:"hit",target:u.id,dmg},x,x.color);
  eq(!!u.st["智剑连心"],active,"智剑连心受击 "+dmg+" / "+shield);
 });
}
{
 const a=team(1209);a.fuaPlan397="01";a.yanCrit397="0100";
 probe((t,u,b,x)=>{
  for(const [act,n,boost] of [["basic",0,false],["skill",0,true],["skill",1,false],["skill",1,false]]){
    u.buffs=[];u.lastAct=act;t.atkAct(u,false,act);
    eq(t.marks.filter(m=>m.label==="追击").length,n,"彦卿逐次追击");
    eq(u.buffs.some(z=>z.v===10),boost,"轻吕逐次暴击");
  }
 });
}
for(const order of ["","火物冰风雷量虚"]){
 const a=team(1405);a.anaOrder=order;
 probe((t,u,b,x)=>{
  const tick=()=>t.fx(u,"turn").forEach(e=>t.apply(e,u,u.color));
  u.e=0;tick();eq(u.e,order?30:0,"无揭露时行迹回能");
  t.atkAct(u,false,"skill");u.e=0;tick();eq(u.e,0,"有揭露时不回能");
  x.gone=true;tick();eq(u.e,order?30:0,"已退场不阻碍回能");
 });
}
for(const active of [false,true])for(const lc of [23019,21021,21007,20008]){
 const a=team(1209);a.lc=lc;a.lcR=1;a["assumeLc"+lc]=active;applyEquip(a);get().units[1].er=120;
 probe((t,u,b)=>{
  b.e=0;
  const e=u.effects.find(z=>z.eq==="lc"&&z.type==="energy");t.apply(e,u,u.color);
  eq(round(b.e),round(e.value*(active?1:1.2)),"光锥固定回能手选 "+lc);
 });
}
for(const active of [false,true]){
 const a=team(1415);a.assumePoems=active;get().units[1].er=120;
 const buff=a.effects.filter(e=>["p_all","p_lx"].includes(e.bk));eq(buff.length,2,"两条诗歌标记");
 for(const e of buff) delete e.count;
 fixChar397(get());fixChar397(get());eq(buff.map(e=>e.count),["own","own"],"迁移不重复");
 probe((t,u,b)=>{
  for(const e of u.effects.filter(e=>e.type==="energy" && /献予「(天空|浪漫|海洋)」之诗/.test(e.note))){
   b.e=0;t.apply({...e,target:b.id,tgTpl:null,ptp:null},u,u.color);
   eq(round(b.e),round(e.value*(active?1:1.2)),"诗歌手选"+e.value);
  }
  for(const e of u.effects.filter(e=>["p_all","p_lx"].includes(e.bk)))t.apply({...e,target:b.id,pTpl:null,pGt:null},u,u.color);
  const target=()=>b.buffs.filter(z=>/p_(all|lx):/.test(z.key)).map(z=>z.left);
  eq(target(),[2,1],"诗歌持续");
  u.turns++;t.endTurn(u);eq(target(),[2,1],"昔涟回合不扣");
  b.turns++;t.endTurn(b);eq(target(),[1],"目标回合才扣");
 });
}
{
 const a=team(1405);a.anaOrder="火物冰风雷量虚";
 const db=[["rx","rsn",1]];
 eq(round(calc(a,"s",{db}).v/calc(a,"s").v),1.6,"额外三段倍率");
 eq(bounceHits(a,"s",5,{db}).counts,[3,2,1,1,1],"八段分配");
 probe((t,u,b,x)=>{
  t.apply({type:"dbuf",mode:"rx",dsc:"rsn",value:1,bk:"p_lx",count:"own",duration:1,target:"a"},b,b.color);
  t.atkAct(u,false,"skill");
  eq(["x","y","z","w","v"].map(id=>t.weakSet(t.byId[id]).size),[6,5,4,4,4],"八段逐次植入");
 });
}
{
 const a=team(1501);a.sparkGifts="红恍恍";a.act="ebasic";ctx.probe=null;
 const r=simulate(),record=r.actions.find(q=>q.uid==="a");
 eq(record.sparkTraps,3,"完整行动轴记录实际次数");
}



{
 const a=team(1415);applyDb(get().units[1],1405);a.ultTargets=["b"];
 probe((t,u,b,x)=>{
  u.ultN=1;const e=u.effects.find(e=>e.bk==="p_lx");
  t.apply(e,u,u.color);
  const db=t.dbSnap(b,x);
  eq(db.some(e=>e[0]==="rx" && e[1]==="rsn"),true,"理性之诗目标快照");
  eq(bounceHits(b,"s",5,{db}).counts,[3,2,1,1,1],"真实标记额外三段");
  t.endTurn(b);eq(bounceHits(b,"s",5,{db:t.dbSnap(b,x)}).counts,[2,1,1,1,0],"持有者结束后恢复五段");
 });
}
{
 const a=team(1405);a.anaOrder="物火冰雷风量虚";a.act="basic";ctx.probe=null;
 const r=simulate();
 eq(r.eH.a.some(q=>q.d===30),true,"完整行动轴首回合能指恢复 30");
}

for(const on of [false,true]){
 team(1405);get().units[2].anaNoRes397=on;
 probe((t,u,b,x)=>{
  const e=t.fx(u,"ult").find(e=>e.bk==="sh");
  t.apply(e,u,u.color);eq(t.weakSet(x).size,7,"升华七种弱点");
  x.ctr={k:706,n:2};
  t.ctrHit(u,[x]);eq(x.ctr.n,on?2:1,"无控制抵抗时跳过反击且保留次数");
  x.wk=[];t.ctrHit(u,[x]);eq(x.ctr?.n??0,on?1:0,"解除后可以正常反击");
 });
}
console.log("TV397 角色专项通过",checks,"项");
