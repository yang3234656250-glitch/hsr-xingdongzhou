/* node tools/axis395bounce.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    return probe({byId, marks, edbAll, doFua, settleDmg, dotRecs});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},dotDmgOf,fuaDmgOf};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,dotDmgOf,fuaDmgOf}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}
function run(id,eid,fn,count=5){
  const units=["a","b",...Array.from({length:count},(_,i)=>"e"+i)].map((id,i)=>({
    id,name:id,kind:i<2?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300,ehp:1000000
  }));
  set({...structuredClone(init),cycles:2,units,events:[],dg:{...init.dg,mt:1,eHp:true,noBrk:false}});
  applyDb(units[0],1308);
  applyDb(units[1],id);
  for(const [i,u] of units.slice(0,2).entries()){
    Object.assign(u,{ex:i===0,eid:i?eid:0,startE:0,autoUlt:false});
    applyEquip(u);
  }
  ctx.probe=t=>fn(t,units[1],t.byId.a,t.byId.b);
  simulate();
}
for(const [kind,eid,hit] of [["zhan",0,false],[null,0,false],["mie",0,true],["mie",1,true],["tech",0,true]]){
  run(1221,eid,(t,card,a,b)=>{
    a.redMap=new Map([[t.byId.e4,1]]);
    t.doFua(b,b.color,"测试",false,kind==="tech"?30:null,kind==="tech"?null:kind);
    const m=t.marks.find(m=>m.uid==="b" && m.label==="追击");
    const d=fuaDmgOf(m,card);
    eq(d.tw.map(x=>x[0]),hit?["e0","e1","e2","e3","e4"]:["e0","e1"],"云璃实际伤害目标 "+kind);
    eq(t.marks.filter(m=>m.uid==="a" && m.label==="追击").length,Number(hit),"仅勘破灭弹射命中远端集真赤 "+kind);
    eq(d.targets,hit?5:2,"伤害目标统计 "+kind);
  });
}
for (const eid of [0,1]) {
  run(1221,eid,(t,card,a,b)=>{
    a.redMap=new Map([[t.byId.e6,1]]);
    t.doFua(b,b.color,"测试",false,null,"mie");
    const m=t.marks.find(m=>m.uid==="b" && m.label==="追击");
    eq(fuaDmgOf(m,card).targets,eid?7:6,"七目标按实际段数覆盖");
    eq(t.marks.filter(m=>m.uid==="a" && m.label==="追击").length,eid,"仅一魂九段能打到第七位集真赤");
  },7);
}
run(1210,0,(t,card,a,b)=>{
  const foes=Array.from({length:5},(_,i)=>t.byId["e"+i]);
  const hp=foes.map(z=>z.ehc);
  const r={uid:b.id,en:"e0",sup:"q",t:0,db:[],edb:[],eAll:t.edbAll()};
  const d=dotDmgOf(r,card);
  eq(d.hits,[1,1,1,1,0],"桂乃芬秘技四段");
  eq(d.hitIds,r.eAll.ord,"秘技沿用出手快照");
  t.dotRecs.push(r);
  t.settleDmg();
  eq(foes.map((z,i)=>Math.round(4*(hp[i]-z.ehc)/d.total)),[1,1,1,1,0],"秘技逐段实际扣血");
});
run(1510,0,(t,card)=>{
  t.byId.e4.gone=true;
  const r={uid:"b",en:"e0",sup:"z",t:0,db:[],edb:[],eAll:t.edbAll()};
  const d=dotDmgOf(r,card);
  eq(d.hits,[1,1,1,0],"助战技排除已退场敌人");
  eq(d.tw.map(([id,w])=>[id,Math.round(w*d.mult*100)]),[["e0",184],["e1",184],["e2",184],["e3",160]],"助战技群攻与随机段分开");
});
console.log("弹射回归通过",checks,"项");
