/* node tools/axis396titan.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    if(probe)return probe({byId,marks,edbAll,smnDo,enemyResources,hurtEnemy});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},MON,applyMon};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,MON,applyMon}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}

const boss="巨剑守护•陷坚挫锐的先锋将", flowers="丰饶玄莲（乘间抵隙的煽动者）";
const names=["斗士","哲人","猎手","歌队"].map(k=>"天谴"+k+"（巨剑守护）");
function initCase(monsters,wait){
 const units=["a","b",...monsters.map((_,i)=>"m"+i)].map((id,i)=>({
    id,name:id,kind:i<2?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300
 }));
 set({...structuredClone(init),cycles:6,spStart:1,units,events:[],dg:{...init.dg,mt:1,eHp:true,noBrk:false}});
 applyDb(units[0],1009);applyDb(units[1],1308);
 monsters.forEach((name,i)=>{
   const u=units[i+2];applyMon(u,MON.m.findIndex(m=>m.n===name));u.smw=wait.includes(i);
 });
}
function probe(fn){ctx.probe=t=>fn(t,t.byId);simulate();}
const spawn=(t,b,k=706)=>t.smnDo(b,k,MON.sk[k]);
const ids=t=>t.marks.filter(m=>m.label==="登场"&&m.from==="召唤").map(m=>m.uid);
initCase([boss,...names],[1,2,3,4]);
probe((t,u)=>{
 eq(t.edbAll().ord,["m0"],"勾选的四种眷属开局不在场");
 spawn(t,u.m0,707);eq(ids(t),[],"其他招式不召唤");
 spawn(t,u.m0);eq(ids(t),["m1","m2","m3","m4"],"四种眷属逐卡登场");
 for(const i of [1,2,3,4]){
   const z=u["m"+i];eq([z.spawnedBy,z.dist,z.gone],["m0",10000,false],"召唤者、行动距离及在场状态");
 }
 spawn(t,u.m0);eq(ids(t).length,4,"在场不重复召唤");
 t.hurtEnemy(u.m2,1e9,u.a);eq(u.m2.gone,true,"哲人阵亡");
 spawn(t,u.m0);eq(ids(t).at(-1),"m2","只补回已阵亡的卡片");
 eq(u.m2.ehc,u.m2.ehx,"重新登场恢复生命");
});
initCase([boss,names[3],names[0],names[3],names[2],"天谴猎手"],[1,2,3,5]);
probe((t,u)=>{
 eq([!!u.m4.gone,!!u.m5.gone],[false,false],"未勾选和其他形态正常开局");
 spawn(t,u.m0);eq(ids(t),["m1","m2","m3"],"同名两张与不同种类按原卡位顺序");
});
initCase([names[0]],[0]);
probe((t,u)=>eq(!!u.m0.gone,false,"缺少召唤者时照常登场"));
initCase([flowers],[]);
probe((t,{a,b,m0})=>{
  const fire=z=>t.enemyResources(m0,MON.sk[1494],1494,[a,b],z);
  a.er=200;a.e=10;b.e=4;
  fire(a);eq([a.e,b.e],[5,4],"不生仅扣指定目标固定五点，不乘充能");
  fire(b);eq(b.e,4,"不生跳过黄泉残梦");
  fire(null);eq(a.e,5,"未指定目标不扣能");
  a.e=2;fire(a);eq(a.e,0,"普通能量不低于零");
});


ctx.probe=null;
initCase([boss,names[1],names[0]],[1,2]);
const en=get().units[2];
Object.assign(en,{seq:[706],spd:200,base:200,opening:0,atkWho:"a"});
get().dg.eHp=false;get().cycles=2;
const battle=simulate();
eq(ids(battle),["m1","m2"],"完整行动轴执行实际召唤，未开扣血也生效");
eq(battle.actions.some(a=>a.uid==="m1" && a.t>50),true,"被召唤单位进入行动轴");
console.log("泰坦眷属和不生通过",checks,"项");
