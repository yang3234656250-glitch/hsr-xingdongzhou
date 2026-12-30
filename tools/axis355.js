// node tools/axis355.js index.html
// 直接调用两版页面模拟器，测试页不连接云端，也不读写用户存档。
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
  const html=src.replace(hook,"  window.axis={renderEditor,renderTurnActs,renderSkTargets,dmgOf,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html",body:html}):route.abort());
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
    for(const id of [1001,1101,1105,1110,1203,1211,1217,1301,1306]){
      const a=setup(id,6);
      const old=a.effects.filter(e=>e.trigger==="skill"&&e.target==="skpick");
      eq(!!old.length,true,"选人 "+id);
      old.forEach(e=>e.target="c");
      delete a.skTargets;
      const s=get();s.tv=354;
      migrateTpl(s);migrateTpl(s);
      eq(a.skTargets,["c"],"迁移 "+id);
      eq(old.every(e=>e.target==="skpick"),true,"关联 "+id);
      a.skTargets=["b","c"];
      window.testCase=({byId,resolve})=>{
        for(const [i,t] of ["b","c","c"].entries()){
          byId.a.skN=i+1;
          eq(resolve("skpick",byId.a)[0].id,t,"逐次选人");
        }
      };
      simulate();window.testCase=null;
    }
    for(const eid of [0,1])probe(1108,eid,({fx,apply},a,{x,y,z})=>{
      for(const e of fx(a,"skill")) if(e.type==="dot") apply(e,a,a.color);
      eq([x,y,z].map(u=>u.dots[0]?.n),[1+eid,3,1],"风化（tv 394，主目标 y 首段后再按 y、x、z 轮分）");
    });
    probe(1307,0,({dotHit,dotRecs},a,{y})=>{
      dotHit(y,{k:"奥迹",src:a.id,v:100,n:1,adjV:180},1,"turn");
      eq(dotRecs.map(r=>r.en),["y","x","z"],"奥迹");
    });
    probe(1301,0,({negOf},a,{x})=>{
      x.buffs=[{kind:"d",st:"vuln",src:a.id,key:"a:zm:dvuln",v:12}];
      x.st={"酩酊":{by:"a"}};
      eq(negOf(x),1,"酩酊");
      x.st["酩酊"].by="b";eq(negOf(x),2,"不同来源");
    });
    probe(1203,0,({fireEv,hpCur},a,{b,c})=>{
      hpCur(b);hpCur(c);b.hc=500;c.hc=1500;
      fireEv("hpLoss",c,200);
      eq([hpCur(b)>500,hpCur(c)],[true,1500],"罗刹");
    });
    probe(1304,0,({shOf,apply},a,{b,x})=>{
      a.cnt=0;b.shd={"a:jy":{v:1}};
      apply({type:"hit",target:"b",dmg:100},x,x.color);
      eq([a.cnt,shOf(b)],[1,0],"破盾");
      apply({type:"hit",target:"b",dmg:100},x,x.color);
      eq(a.cnt,1,"无盾");
    });
    probe(1225,6,({fx,apply,endSt},a,{b,c})=>{
      for(const e of fx(a,"skill")) if(["state","dbuf"].includes(e.type)) apply(e,a,a.color);
      const count=u=>u.buffs.filter(b=>b.key.includes(":hq:")).length;
      eq([count(b),count(c)],[4,4],"狐祈扩散");
      endSt(a,"炽灼");eq([count(b),count(c)],[4,0],"炽灼结束");
    });
    probe(1101,0,({dbAmt},a)=>{
      a.cd=100;
      a.buffs=[{kind:"d",st:"cd",sc:"",v:20},{kind:"d",st:"cd",sc:"",v:80,converted:true}];
      eq(dbAmt({srcS:"cd",mode:"cd"},a,50),60,"属性换算");
    });
    probe(1213,0,({fuaEnergy},a)=>{
      a.ex=true;eq(fuaEnergy(a),5,"奇缘");a.fuaE=0;eq(fuaEnergy(a),0,"自定义");
    });
    probe(1221,0,({marks})=>eq(marks.filter(m=>m.yunTech).length,1,"勘破"),a=>a.effects.find(e=>e.bk==="tech").off=false);
    probe(1214,0,({atkAct},a,{x,y,z})=>{
      a.cnt=0;a.lastAct="ult";x.tcur=y.tcur=z.tcur=31;
      atkAct(a,false,"ult");
      eq(a.cnt,2,"实际削韧量");
      atkAct(a,false,"ult");eq(a.cnt,2,"已破韧");
    });
    probe(1306,0,({apply,fireAll},a,{x})=>{
      const e=a.effects.find(e=>e.bk==="hx");
      apply(e,a,a.color);x.buffs=[];fireAll("eIn",x);fireAll("eIn",x);
      eq(x.buffs.filter(b=>b.sparkAura).length,1,"幻相");
    });
    probe(1006,4,({edbAll,dmgCalc,dmgEntry},a)=>{
      const eAll=edbAll();eAll.ng={x:0,y:2,z:9};
      const d=dmgCalc(get().units[0],dmgEntry(a,"u"),{uid:a.id,t:0,db:[],edb:[],eAll});
      eq(d.xr.parts.map(p=>p.target),["y","z"],"银狼逐个结算");
      eq(Math.round(d.xr.parts[1].amt/d.xr.parts[0].amt*10),25,"每个目标上限");
      eq(Math.round(d.tw.reduce((s,p)=>s+p[1],0)*100),100,"扣血分配");
    });
    probe(1220,1,({apply,dbSnap,dmgCalc,dmgEntry},a)=>{
      const e=a.effects.find(e=>e.eq==="e1"&&e.bk==="e1");
      apply({...e,off:false},a,a.color);
      const buff=dbSnap(a).find(x=>x[0]==="xtra");
      eq(Math.round(buff[2]*10),307,"飞霄分段");
      const dmg=edb=>dmgCalc(a,dmgEntry(a,"u"),{uid:a.id,t:0,db:[],edb}).total;
      eq(Math.round(dmg([["vuln","f",25]])/dmg([])*100),125,"视为追击");
    });
    const slow=setup(1104,2);
    slow.spd=150;slow.effects.find(e=>e.frz).off=false;
    const turns=simulate().actions.filter(a=>a.uid==="y");
    eq([!!turns[0].frz,turns[1].spd],[true,80],"解冻减速");
    const dh=setup(1213,0);
    Object.assign(dh,{act:"ebasic",dhOv:{1:2,2:3},spd:150,startE:0});
    get().spStart=5;
    get().units=get().units.filter(u=>u.id==="a"||u.kind==="enemy");
    const runDH=simulate(), dhActs=runDH.actions.filter(a=>a.uid==="a");
    eq(dhActs.slice(0,2).map(a=>[a.dh,a.sp,a.czNext]),[[2,3,2],[3,0,4]],"饮月三档费用与叱咤");
    eq(runDH.eH.a.filter(e=>e.d>0&&e.t>0).slice(0,2).map(e=>e.d),[35,40],"强化回能");
    eq(dhActs.slice(0,2).map(a=>{const d=window.axis.dmgOf(a,dh);return [d.v,d.adj,d.targets]}),[[3.8,0.6,3],[5,1.8,3]],"扩散倍率");
    probe(1213,6,({annRec,onAction,actE,atkAct,apply,dbSnap,getSP},a,{x,y,z})=>{
      a.dhOv={1:2,2:3};
      const e=a.effects.find(e=>e.eq==="e6"&&e.bk==="e6");
      apply(e,a,a.color);
      a.cnt=1;
      const sp=getSP();
      for(const turn of [1,2]){
        const rec={uid:"a",act:"ebasic",turn};
        annRec(rec);onAction(a,"ebasic");
        eq(dbSnap(a).some(b=>b[0]==="resPen"&&b[1]==="eb"),turn===2,"六魂仅三档");
        if(turn===1)eq([a.cnt,getSP()],[0,sp-1],"逆鳞优先");
        atkAct(a,false,"ebasic");
      }
      eq([x.tcur,y.tcur,z.tcur],[210,90,210],"分档削韧");
    });
    const u=setup(1213,0);
    Object.assign(u,{act:"ebasic",dhOv:{1:2,2:3},spd:150});
    window.axis.renderEditor();window.axis.renderTurnActs(simulate());
    const sel=document.querySelector('[data-dh="0"][data-k="1"]');
    eq(sel?.value,"2","强普选择框");
    sel.value="3";sel.dispatchEvent(new Event("change",{bubbles:true}));
    eq(u.dhOv[1],3,"选择框写回");
    const bronya=setup(1101,0);
    window.axis.renderEditor();window.axis.renderSkTargets(simulate());
    eq([...document.querySelectorAll('[data-skt="0"]')].slice(0,2).map(x=>x.value),["b","c"],"战技目标列表");
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
