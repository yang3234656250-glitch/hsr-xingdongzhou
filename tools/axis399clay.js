/* node tools/axis399clay.js index.html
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

for (const strict399 of [false,true])for(const left of [1,2,12]){
 const a={id:"a",kind:"ally",hp:5000,def:500,effects:[]},z=card(index.get("巨剑守护•陷坚挫锐的先锋将"),0),units=[a,z];
 set({...structuredClone(init),cycles:1,c0:105,cn:100,spStart:5,units,events:[],dg:{...init.dg,mt:5,noBrk:false,eHp:true,strict399}});
 applyDb(a,1506);
 Object.assign(a,{atk:3000,spd:110,act:"skill",autoUlt:true,cr:80,cd:120,elation:true,el:80});
 applyEquip(a);for(const e of a.effects)if(e.sk==="swq")e.off=true;
 Object.assign(get().sw,{uid:a.id,swq:false,start:100,auto:true});
 Object.assign(z,{phs:"500,900",lifeTrial399:"10"});
 ctx.setup=({byId})=>{byId.x0.lifeLeft399=left};
 const r=simulate(true),e=ctx.last.U.find(x=>x.id==="x0");
 const marks=r.marks.filter(x=>x.uid==="x0" && x.label.startsWith("生命计数")).map(m=>m.label);
 const cont=r.actions.filter(x=>x.re>0);
 assert.equal(e.ph,left===12?0:1);
 assert.equal(e.ehc,left===12?500:900);
 assert.equal(cont.length,left===12?0:1);
 assert.ok(cont.every(x=>Math.abs(x.re-.99)<1e-8));
 assert.deepEqual(Array.from(marks), (left===1?[0,23,22,21]:left===2?[1,0,23,22]:[11,10,9]).map(x=>"生命计数 "+x));
}
console.log("银狼与巨剑计数通过 30 项");
