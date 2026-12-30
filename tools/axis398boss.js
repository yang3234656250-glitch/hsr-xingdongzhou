/* node tools/axis398boss.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,summonPair397,duel397,release397,enemyHitRatio,enTp,edbSnap,ENo,coreOwner,feastQueue398,feast398,waitPair398,handHit398,riddleTurn398,points:()=>pool,hpCur,hpNow,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},applyMon,MON,dmgCalc,dmgEntry};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,applyMon,MON,dmgCalc,dmgEntry}=ctx.axis;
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

{
 const [,,boss,...hands]=team(["贪欢的神颅","命运的大手（紧握·冰量虚）","命运的大手（紧握·火量虚）"],{eHit:true});
 boss.grab397="火";hands.forEach(z=>z.smw=true);
 probe((t,a,b,x,y,z)=>{
    t.smnDo(x,1239,MON.sk[1239],b);
    const hp=t.hpCur(b);
    t.handHit398([y]);eq(t.hpCur(b),hp,"错误的手受击不扣人质生命");
    t.handHit398([z,z]);eq(Math.round((hp-t.hpCur(b))*100),Math.round(t.hpNow(b)),"命中只扣一次");
    const aHp=t.hpCur(a);t.killEnemy(y,a);eq(t.hpCur(a)<aHp,true,"杀错手反击");
    const pts=t.points();t.killEnemy(z,a);eq(t.points()-pts,20,"解救20笑点");
    eq(t.dbSnap(b).some(q=>q[0]==="resPen"&&q[2]===20),true,"人质解救抗穿");
    t.endTurn(b); t.endTurn(b);eq(t.dbSnap(b).some(q=>q[0]==="resPen"&&q[2]===20),false,"2回合结束");
 });
}
{
 const [,,boss]=team(["贪欢的神颅","霜晶造物"],{eHit:true});boss.feastAV398="20，10,10,无效";
 probe((t,a,b,x,y)=>{
   eq(t.feastQueue398.map(q=>q.at),[10,20],"手填时点");
   y.broken=true;y.frozen=true;y.tcur=0;
   const hp=t.hpCur(a);t.feast398(x);eq([y.broken,y.frozen,y.tcur],[false,false,t.toughMax(y)],"解除冻结击破");
   eq(t.hpCur(a)<hp,true,"神颅伤害");
 });
 const out=simulate();eq(out.marks.filter(m=>m.label==="贪欢时刻").map(m=>m.t),[10,20],"绝对时点");
}
{
 const [a,b,,,z]=team(["戮力双雄•歃血联战的黑斗士","戮力双雄•铸铠御戈的白卫士","霜晶造物"]);
 a.duel397="black";b.duel397="white";z.duelSide398="white";
 probe((t,a,b,x,y,z)=>{
  eq([t.duel397(a,z),t.duel397(b,z)],[false,true],"小怪归属");
  t.atkAct(a,false,"basic");eq(t.edbAll().ord,[x.id],"黑组不可选白组小怪");
 });
}
{
 const [,,u]=team(["「贼灵」巴特鲁斯"]); u.riddle396="普战终";u.turnRiddle398=true;
 probe((t,a,b,x)=>{eq(t.enTp(x),true,"普通谜题保护");t.riddleTurn398(x);eq(x.riddleStep,1,"自身回合换题");});
}
{
 const boss="勾魂摄魄的支配者";
 const [,,host]=team([boss,...["外宇宙之炎","外宇宙之冰"].map(n=>n+"（"+boss+"）")]);host.soulPair397=true;
 probe((t,a,b,x,y,z)=>{
   t.killEnemy(y,a); t.waitPair398(x);eq(x.waitPair398,0,"单只不补位");
   t.killEnemy(z,a);t.waitPair398(x);t.waitPair398(x);eq(y.gone,true,"等待两回合");
   t.waitPair398(x);eq([!!y.gone,!!z.gone,!!z.blood397],[false,false,false],"重新登场重置");
 });
}
{
 const boss="反造物主，流溢之恨";
 team([boss,boss,"被囚禁的秘所思","被操弄的逻各斯"]);
 probe((t,a,b,x,y,z)=>{
    const part=t.byId.x3;z.spawnedBy=x.id;part.spawnedBy=y.id;
    eq(t.coreOwner(z)?.id,x.id,"重名归属");
    t.killEnemy(z,a);
    const dr=u=>t.edbSnap(u).filter(q=>q[0]==="coreDR").map(q=>q[2]);
    eq([dr(x),dr(y)],[[35],[50]],"重创不波及另一首领");
 });
}
console.log("axis398boss",checks,"passed");
