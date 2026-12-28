// node tools/axis367.js index.html
// 注入只用于断言的模拟器接口，隔离网络与真实存档。
const fs = require("node:fs");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

async function run(browser, path) {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const hook = "  syncInfoRows(S);   // 说明行";
  const src = fs.readFileSync(path, "utf8");
  assert.equal(src.split(hook).length, 2);
  const call = "    while (guard++ < 3000 && U.length)";
  assert.equal(src.split(call).length,2);
  const html=src.replace(hook,"  window.axis={fuaDmgOf,ultDmgOf,applyMon,MON,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({ENo,hitN,hitEns,byId,hurtEnemy,atkAct,jdHit,ctx:(u,k,dh)=>{atkCtx={u,k};curRec={uid:u.id,dh}}});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
  await page.goto("http://localhost/");
  const n=await page.evaluate(()=>{
    const {get,set,simulate,applyDb,applyEquip,migrateTpl}=window.axis,init=structuredClone(get());
    let checks=0;
    const eq=(actual,expected,name)=>{
      if(JSON.stringify(actual)!==JSON.stringify(expected)) throw Error(name+" "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
      checks++;
    };
    function setup(id,eid=0) {
      const units=["a","b","c","x","y","z"].map((id,i)=>({id,name:id,kind:i<3?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300}));
      set({...structuredClone(init),cycles:2,units,events:[]});
      const a=units[0];
      applyDb(a,id);
      Object.assign(a,{eid,act:"skill",hp:4000,atk:1500,def:500,autoUlt:false,skTargets:["b","c"]});
      applyEquip(a);
      return a;
    }
    function probe(id,eid,fn,prep) {
      const a=setup(id,eid);
      if(prep) prep(a);
      window.testCase=t=>fn(t,t.byId.a,t.byId);
      simulate();
      window.testCase=null;
    }
    const {MON,applyMon,ultDmgOf,fuaDmgOf}=window.axis;
    const ids=l=>l.map(z=>z.id);
    const prep=mt=>{
      get().dg={...get().dg,mt,eHp:true};
      const b=get().units[1]; applyDb(b,1401); applyEquip(b);
    };
    for(const [mt,order,n] of [[1,"xyz",2],[2,"yxz",3],[3,"zyx",2],[0,"yxz",3]]) {
      probe(1221,0,(t,a,{b})=>{
        eq(ids(t.ENo()).join(""),order,"目标顺序");
        a.lastAct="skill";t.ctx(a,"s");
        eq(t.hitN(a),n,"扩散人数");
        eq(ids(t.hitEns()).join(""),order.slice(0,n),"扩散范围");
        b.e=0;t.atkAct(a,false,"skill");
        eq(b.e,n*3,"大黑塔回能");
        t.ctx(a,"f");eq(t.hitN(a),n,"追击独立计数");
      },()=>prep(mt));
    }
    probe(1221,0,(t,a,{x,y,z})=>{
      eq(ids(t.ENo()),["x","z"],"受保护本体就近改选");
      a.lastAct="ult";t.ctx(a,"u");
      eq(t.hitN(a),2,"群攻排除本体");
      Object.assign(y,{ehx:1000,ehc:1000});
      t.hurtEnemy(y,50,a);eq(y.ehc,1000,"保护中免扣血");
      x.gone=true;eq(ids(t.ENo()),["z"],"最后一个部件");
      eq(t.ENo().na,0,"单目标");
      z.gone=true;eq(ids(t.ENo()),["y"],"恢复手选本体");
      t.hurtEnemy(y,50,a);eq(y.ehc,950,"解除后扣血");
      y.gone=true;eq(ids(t.ENo()),[],"无目标");
    },()=>{prep(2);[516,482,518].forEach((m,i)=>applyMon(get().units[3+i],m))});
    probe(1003,0,(t,a,{b,x,y,z})=>{
      a.lastAct="skill"; b.e=0;
      t.atkAct(a,false,"skill");
      eq(b.e,9,"双智识回能保底");
      y.hid=true;get().dg.mt=2;
      eq(ids(t.ENo()),["x","y","z"],"潜伏不能主选");
      t.ctx(a,"s");eq(ids(t.hitEns()),["x","y"],"潜伏仍吃扩散");
      t.ctx(a,"f");eq(t.hitN(a),3,"姬子追击按群攻");
      x.hid=z.hid=true;eq(t.ENo()[0].id,"y","全部潜伏保留原目标");
      y.gone=true;eq(t.ENo()[0].id,"x","原目标离场同距先左");
    },()=>prep(1));
    for(const dh of [1,2,3]) probe(1213,0,(t,a,{x,y,z})=>{
      a.lastAct="ebasic";t.ctx(a,"b2",dh);
      const n=dh===1?1:3;
      eq(t.hitN(a),n,"强化普攻人数");
      eq(t.hitEns().length,n,"强化普攻削韧范围");
      x.jd=y.jd=z.jd=0;t.jdHit(a,"b2");
      eq([x.jd,y.jd,z.jd],n===1?[0,1,0]:[1,1,1],"解读层数");
    },()=>prep(2));
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
