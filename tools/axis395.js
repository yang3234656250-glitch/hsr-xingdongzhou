// node tools/axis395.js index.html [本地394.html 云端394.html]
// 同一版本号的两种方案都要正确升级。测试 VM 不访问网络和真实存档。
const fs=require("node:fs"), vm=require("node:vm"), assert=require("node:assert/strict");
function page(file) {
  const script=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
  const hook="  syncInfoRows(S);   // 说明行";
  assert.equal(script.split(hook).length,2);
  const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
  const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
  vm.runInNewContext(script.slice(0,script.indexOf(hook))+
    "  globalThis.api={applyDb,applyEquip,migrateTpl,elationDmgOf,get:()=>S,set:s=>{S=s},span:()=>{R_REF={spans:[{a:0,b:50}]}}};})();",ctx,{timeout:10000});
  return ctx.api;
}
const file=process.argv[2]||"index.html",current=page(file);
function make(api,ids,n=2){
  const units=Array.from({length:ids.length+n},(_,i)=>({id:"u"+i,name:"a"+i,kind:i<ids.length?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300}));
  api.set({...structuredClone(api.get()),tv:394,units,events:[]});
  ids.forEach((id,i)=>{const u=units[i];api.applyDb(u,id);Object.assign(u,{ex:true,eid:0,fuaE:8});api.applyEquip(u)});
  return api.get();
}
const prior=process.argv.slice(3);
for(const source of prior.length?prior:[file]){
  const api=page(source);
  for(const id of [1204,1213]){
    const s=structuredClone(make(api,[id])),u=s.units[0];
    const ex=()=>u.effects.filter(e=>e.eq==="ex"),buff=()=>ex().find(e=>e.type==="dbuf");
    const saved={id:buff().id,every:3,off:true,or:"turn"};
    Object.assign(buff(),saved);
    // 单独运行时在当前数据上重现云端 394 缺少的状态和计时字段。
    if(!prior.length){
      if(id===1204){
        u.effects=u.effects.filter(e=>e.eq!=="ex"||e.type!=="state");
        buff().note="奇缘星魂：【神君】获得强化期间景元造成的伤害 +240%（战斗开始和【神君】每次行动后获得，持续 4 回合；按一直有算）";
        delete buff().ec;
      }else{delete buff().count;delete buff().skipBorn}
    }
    current.migrateTpl(s);
    assert.ok(s.tv>=395);
    assert.equal(u.fuaE,8);
    for(const [k,v] of Object.entries(saved))assert.equal(buff()[k],v,k);
    if(id===1204){
      assert.equal(ex().filter(e=>e.type==="state").length,2);
      assert.equal(ex().filter(e=>e.needSt==="神君强化").length,4);
    }else{
      assert.equal(buff().count,"own");assert.equal(buff().skipBorn,1);
    }
    const once=JSON.stringify(s);current.migrateTpl(s);assert.equal(JSON.stringify(s),once);
  }
}
function pearl(n,immune=[]){
  const s=make(current,[1503,1506],n);current.span();
  const ord=s.units.filter(u=>u.kind==="enemy").map(u=>u.id);
  const r=current.elationDmgOf({uid:"aha",t:1,seq:1,db:[],edb:[],eAll:{ord,m:{},bk:{},immune:immune.map(i=>ord[i])}}).parts.find(p=>p.u.tplId==1506).r;
  assert.ok(r.prl>0);
  return r;
}
const one=pearl(1);
for(const [n,immune,targets] of [[2,[],2],[5,[],5],[7,[],6],[5,[1],4]]){
  const r=pearl(n,immune);
  assert.equal(r.targets,targets);
  assert.ok(Math.abs(r.prl/one.prl-targets)<1e-8,"真珠附伤按实际目标数 "+r.prl/one.prl+" vs "+targets);
  assert.ok(Math.abs(r.tw.reduce((a,x)=>a+x[1],0)-1)<1e-9);
  for(const [,all,segments] of r.tw)assert.ok(Math.abs((all-segments)*r.total-one.prl)<1e-6,"附伤每目标一次，独立于可转移段数");
}
console.log("奇缘存档迁移与真珠附伤检查通过");
