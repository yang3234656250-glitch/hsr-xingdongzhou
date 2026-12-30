/* node tools/axis399spawn.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(typeof probe!=='undefined') return probe({byId,marks,edbAll,aiPick,tideSpawn398,tideStart397,clock:()=>tideClock397,TEAM0,armLocked398,move,enTp,doBreak,edbSnap,smnIn,rearFill399,rearStart399,joint399,enemyHitRatio,spdOf,bookTarget399,apply,fx,hurtEnemy,smnDo,monOf,toughMax,elBattle,fireEv,fireAll,killEnemy,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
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

const bird="狮震八方•皎阳似火的飞翼兽",hawk="流星铁鹰（狮震八方）",gift="「贼灵」巴特鲁斯（狮震八方）",horse="月夜天马（狮震八方）";
const setup=()=>{const [,,b]=team([bird,hawk,hawk,hawk,hawk,gift,gift,horse],{eHit:true}); b.rear399=true;b.griffin398="std";b.phs="20000,30000";return b;};
setup();
probe((t,a,b,x,y,z)=>{
 const {x3:h3,x4:h4,x5:g1,x6:g2,x7:p}=t.byId;
 eq([x.dist,y.dist,z.dist,h3.dist,g1.dist],[0,10000,7000,4000,10000],"开场铁鹰三只、贼灵一只");
 eq([h4.gone,g2.gone,p.gone],[true,true,true],"余卡待命");
 const choose=u=>t.aiPick(u,u.seq);
 eq([choose(x),choose(x),choose(x),choose(x),choose(x)],[805,806,807,808,805],"狮震首阶段");
 t.killEnemy(y,a);t.rearFill399(x);
 eq([y.dist,x.rearKills398],[2000,1],"首只补位为20%");
 t.killEnemy(h3,a);t.rearFill399(x);
 eq([!!g2.gone,!!h3.gone],[false,true],"第六个召唤物为第二只贼灵");
 t.killEnemy(g2,a);t.rearFill399(x);eq(x.reward399,1,"击杀奖励计数");
 t.hurtEnemy(x,21000,a);
 eq([x.ph,p.dist,!!g1.gone,!!x.rearKills398],[1,2000,false,false],"切阶段保留贼灵并清零易伤");
 eq([choose(x),choose(x),choose(x),choose(x),choose(x),choose(x),choose(x)],[805,806,807,808,805,806,805],"狮震二阶段");
 eq([choose(p),choose(p),choose(p)],[1514,1515,1512],"天马顺序");
 eq(t.joint399(x,[a,b]).right.map(z=>z.id),["b","a"],"天马从右往左");
 t.doBreak(p,a,"火",600);eq(t.joint399(x,[a,b]),null,"击破取消联合攻击");
 eq(choose(p),1512,"击破后回退普通技能");
 t.killEnemy(x,a);eq([p,g1,y,z,h3,h4,g2].every(q=>q.gone),true,"首领退场统一撤除");
});
const tide="蚀心影魔•浑流奔涌的腐坏者",parts=["蚀刃","蚀斧","参议","朽弓"].map(n=>"黑潮"+n+"（蚀心影魔）");
{
 const [,,boss,sword,axe]=team([tide,...parts]);boss.tideAV397=100;boss.tideAuto398=true;boss.pairTide399=true;
 delete sword.ehp;
 probe((t,a,b,x,y,z)=>{
   eq([y.dist,z.dist,t.byId.x3.gone,t.byId.x4.gone],[2500,5000,true,true],"双仆限定");
   eq([y.ehc,y.ehx,z.ehx],[y.ehx,y.ehx,10000],"自动生命与手填覆盖");
   const hp=y.ehx;t.killEnemy(y,a);eq(t.clock().at,80,"双仆一死加速25%");
   t.tideSpawn398(x);eq(y.ehx,hp,"重召无二次减半");
 });
}
{
 const [,,x]=team(["天谴哲人（巨剑守护）","霜晶造物"]);x.book399="x1";
 probe((t,a,b,x,y)=>{
   const before=t.spdOf(a);t.bookTarget399(x);
   eq(t.spdOf(y),y.spd+1.5*y.base,"战场加速");
   t.killEnemy(x,a);
   eq(t.spdOf(y),y.spd,"哲人阵亡时解除敌方加速");
   eq(t.spdOf(a),before+1.5*a.base,"击杀者加速");
   t.endTurn(a);t.endTurn(a);eq(t.spdOf(a),before,"两回合后结束");
 });
}
{
 const [,,x]=team(["云骑骁卫•彦卿（幻象）","飞剑（幻象）"]);x.sword398=true;
 probe((t,a,b,x,y)=>{
   eq(t.spdOf(x),x.spd+35,"剑阵固定35");
   t.doBreak(y,a,"风",30);eq(t.spdOf(x),x.spd,"最后一剑破除剑阵");
 });
}
{
 team(["反物质引擎（末日兽）","灾虐的右手（末日兽）"]);
 probe((t,a,b,x,y)=>{
   x.spawnedBy=y.spawnedBy="beast";x.engineCharge397=true;
   eq(t.armLocked398(y),true,"同召唤者双手禁动");
 });
}
{
 const boss="勾魂摄魄的支配者";
 const [,,x]=team([boss,"外宇宙之炎（"+boss+"）","外宇宙之冰（"+boss+"）","霜晶造物"]);
 x.soulPair397=true;x.rev=300;
 eq(simulate().marks.filter(z=>z.label==="登场" && !z.t).map(z=>z.uid),["x0","x1","x2"],"首领延后登场也立即召唤");
}
{
 const [,,skull,...hands]=team(["贪欢的神颅","命运的大手（紧握·冰量虚）","命运的大手（紧握·火量虚）"]);
 skull.grab397="冰";skull.phs="100,30000";hands.forEach(z=>z.smw=true);
 probe((t,a,b,x,y,z)=>{
   t.smnDo(x,1239,MON.sk[1239],a);
   t.hurtEnemy(x,200,b);
   eq([!!a.domP,!!a.paused,!!y.gone,!!z.gone],[false,false,true,true],"神颅转阶段解除抓取");
 });
}
setup();
const sim=simulate();
eq(sim.actions.filter(a=>a.uid==="x0")[0]?.t,0,"首领开场行动");
console.log("axis399spawn",checks,"passed");
