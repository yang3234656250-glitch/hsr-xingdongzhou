/* node tools/axis395resources.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    return probe({byId, addEnergy, erOf, fatalOf, hpCur, dbSnap});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},fixMoon395,selectMoon395};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,fixMoon395,selectMoon395}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}

function team(rank){
  const units=["a","b","c","x"].map((id,i)=>({
    id,name:id,kind:i<3?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false
  }));
  set({...structuredClone(init),cycles:2,units,events:[]});
  for (const [i,id] of [1009,1101,1308].entries()){
    const u=units[i];
    applyDb(u,id);
    Object.assign(u,{lc:i===0?21032:0,lcR:rank,startE:0,er:i===1?120:100,autoUlt:false});
    applyEquip(u);
  }
  return units;
}
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.c);simulate();}
const moon=u=>u.effects.filter(e=>e.eq==="lc");
const choose=(u,i)=>{const e=moon(u)[i]; e.off=false;selectMoon395(u,e);};
for(const [i,p] of [6,7.5,9,10.5,12].entries()){
  const [a,b]=team(i+1);
  eq(moon(a).map(e=>!!e.off),[true,true,true],"三档默认关闭");
  probe((t,x,y)=>eq([t.erOf(x),t.erOf(y)],[100,120],"不勾选时保留面板"));
  choose(a,0);choose(a,2);
  eq(moon(a).map(e=>!!e.off),[true,true,false],"手选充能时关闭其他假设");
  eq(moon(a)[2].value,p,"叠影档位");
  probe((t,x,y,z)=>{
    eq([t.erOf(x),t.erOf(y),t.erOf(z)],[100+p,120+p,100],"装备者、队友、非标准资源");
    t.addEnergy(y,20,true);t.addEnergy(y,5,false);
    eq(Math.round(y.e*100),2900+20*p,"普通回能吃充能，固定回能不吃");
  });
  const old=structuredClone(get());old.tv=394;
  const u=old.units[0];u.effects=u.effects.filter(e=>e.bk!=="lc21032");
  moon(u)[1].off=false;moon(u)[0].value=37;
  const before=moon(u).map(e=>[e.id,e.value,e.off]);
  fixMoon395(old);fixMoon395(old);
  eq(moon(u).slice(0,2).map(e=>[e.id,e.value,e.off]),before,"迁移保留既有条目及手填");
  eq([moon(u).length,moon(u)[2].value,moon(u)[2].off],[3,p,true],"只补一次，默认关");
  a.lcR=6-i-1;applyEquip(a);
  eq([moon(a)[2].off,moon(a)[2].value],[false,12-1.5*i],"更换叠影保留手选");
}
const [a,b]=team(1);
b.lc=21032;b.lcR=5;applyEquip(b);choose(a,2);choose(b,2);
probe((t,x,y)=>{
  eq(t.erOf(x),112,"同档不重复叠加");
  for (const [u,p] of [[y,106],[x,100]]){
    t.hpCur(u);u.hc=0;t.fatalOf(u);
    eq(t.erOf(x),p,"持有者倒下只移除自己的效果");
  }
});
console.log("光锥及回能通过",checks,"项");
