// node tools/axis354.js <tv353.html> index.html [改动前的页面.html]
// 第一个版本用来检验历史迁移。跨版本复测时，用可选的第三个文件核对全部模板队伍。
// 直接调用两版页面模拟器，测试页不连接云端，也不读写用户存档。
const fs = require("node:fs");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

async function run(browser, path, saved) {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const hook = "  syncInfoRows(S);   // 说明行";
  const src = fs.readFileSync(path, "utf8");
  assert.equal(src.split(hook).length, 2);
  await page.route("**/*", route => route.request().isNavigationRequest()
    ? route.fulfill({ contentType: "text/html", body: src.replace("const FACE = [];", `const FACE = (S.testFaces || []).map((at,i) => ({
      boss:U.find(u=>u.id==="boss"), n:"face"+i, seq:[], k:0, at, o:i, sm:0.1, n2:1, i2:0
    }));`).replace(hook,
      "  window.axis = {simulate, applyDb, applyEquip, migrateTpl, DB, get:()=>S, set:s=>{S=s}};\n"+hook) })
    : route.abort());
  await page.goto("http://localhost/");
  const result = await page.evaluate(saved => {
    const {get,set,simulate,applyDb,applyEquip,migrateTpl,DB} = window.axis;
    const init = structuredClone(get());
    const report = {};
    const unit = (id,spd,opts={}) => ({id,kind:"ally",name:id,spd,base:100,opening:0,autoUlt:false,effects:[],...opts});
    const ev = (av,target,type,value) => ({id:"v"+av+target+type,av,target,type,value});
    const reset = (units,events=[]) => {
      set({...structuredClone(init),cycles:4,c0:150,cn:100,units,events});
    };
    const sim = () => {
      const r=simulate();
      if (r.stats.cap || r.stats.loop || r.actions.some((a,i,L) =>
        !Number.isFinite(a.t) || (i && a.t<L[i-1].t-1e-8))) throw Error("行动时间异常");
      return r;
    };
    const rows = r => r.actions.filter(a=>a.uid!=="aha").map(a=>[a.uid,a.t,a.spd,a.cycle,!!a.extra]);
    const probe = (name,units,events) => {reset(units,events);report[name]=rows(sim())};
    const pair = () => [unit("A",100),unit("B",125)];
    probe("base",pair());
    probe("tie",[unit("A",100),unit("B",100)]);
    probe("edge",[unit("A",200),unit("B",199.999)]);
    probe("group",pair(),[ev(10,"allies","advance",100)]);
    probe("repull",pair(),[ev(10,"A","advance",100),ev(10,"A","delay",20),ev(10,"allies","advance",100)]);
    probe("delay",pair(),[ev(40,"A","delay",25)]);
    probe("advance",pair(),[ev(40,"A","advance",25)]);
    probe("speed",[unit("A",100),unit("B",200,{effects:[{id:"s",type:"spd",trigger:"turn",target:"A",mode:"pct",value:100,duration:0,every:99}]})]);
    probe("extra",pair(),[ev(35,"A","extra",1)]);
    probe("frozen",[unit("E",100,{kind:"enemy",frozen:true})]);
    if (saved) {
      reset([unit("boss",100,{kind:"enemy"}),unit("x",100,{kind:"enemy",xq:true,xqS:200})]);
      get().testFaces=[20,20];
      report.faces=sim().actions.slice(0,4).map(a=>[a.face||a.uid,a.t]);
      const trigger={id:"target",trigger:"turn",type:"advance",target:"nxt",value:100,every:99};
      probe("target",[unit("C",200,{effects:[trigger]}),unit("A",190,{paused:true}),unit("B",100)]);
      probe("reset",[unit("A",100,{effects:[{id:"drag",type:"advance",trigger:"turn",target:"self",value:25,every:99}]})]);
      probe("chain",[unit("E",100,{kind:"enemy",dblN:2})]);
      probe("fraction",[unit("A",133.3),unit("B",133.31)]);
      probe("breakDelay",[unit("A",100)],[ev(10,"A","delay",120)]);
      probe("paused",[unit("A",100,{paused:true})]);
    }
    const cards=[20019,23008,23047,23063,20014,21045,21047,24004];
    const states={};
    for (const lc of cards) {
      const a=unit("A",133,{lc,lcR:1,autoUlt:lc===23008,startE:lc===23008?100:0,maxE:120});
      const b=unit("B",160);
      reset([a,b]);
      applyEquip(a);
      states[lc]=structuredClone(get());
      const r=sim();
      report[lc]=rows(r);
      if (lc===23008) report.ultCount=r.ultMarks.length;
      if (saved) {
        const s=saved[lc];
        const e=s.units[0].effects.find(e=>e.eq==="lc"&&e.type==="spd"&&e.duration>0);
        e.off=true; e.every=7;
        migrateTpl(s);migrateTpl(s);
        const z=s.units[0].effects.find(z=>z.id===e.id);
        if (!z.off || z.every!==7 || !z.lsEnd || (z.count==="own")!==[20019,23008,23047].includes(lc)) throw Error("迁移 "+lc);
        if(lc===20019) {
          z.off=false; z.every=1; set(s);
          report.migrated=rows(sim());
        }
      }
    }
    for (const id of [1306,1513,125]) {
      const a=unit("A",100);
      reset([a]);
      if (id===125) {a.rA=125;a.r4=true}
      else {applyDb(a,id);a.eid=1;a.act="basic";a.autoUlt=false}
      applyEquip(a);
      states[id]=structuredClone(get());
      const relevant=e=>e.type==="spd" && (id===125 ? e.bk==="valk" : id===1306 ? e.bk==="e1s" : e.trigger==="ult");
      if (saved) {
        const s=saved[id]; migrateTpl(s);
        if (!s.units[0].effects.find(relevant)?.lsEnd) throw Error("标记缺失 "+id);
      }
      const boost=a.effects.find(relevant);
      if(!boost)throw Error("加速缺失 "+id);
      // 隔离加速，固定开局一次触发，检验计数与消失时点。
      a.effects=[{...boost,trigger:"start",or:null,off:false}];
      Object.assign(a,{base:100,spd:100,opening:0,autoUlt:false});
      get().units=[a]; get().cycles=8;
      report["buff"+id]=rows(sim()).map(a=>a[2]);
    }
    {
      // 海洋为何而歌：隔离触发条件，攻击者自己计时，额外行动不减持续时间。
      const a=unit("A",110,{lc:23047,lcR:1}), b=unit("B",140);
      reset([a,b],[ev(50,"B","extra",1)]);
      applyEquip(a);
      const effect=a.effects.find(e=>e.type==="spd");
      a.effects=[{...effect,trigger:"start",target:"B",eDk:null}];
      report.ocean=rows(sim()).filter(x=>x[0]==="B"&&!x[4]).map(x=>x[2]);
    }
    const units=DB.chars.map(c=>c.id);
    const teams=[];
    for(const eid of [0,6]) for(let i=0;i<units.length;i+=4) {
      const ids=units.slice(i,i+4);
      const allies=ids.map((_,j)=>unit("u"+j,134+3*j));
      reset([...allies,unit("en",132,{kind:"enemy",atkWho:"all"})]);
      ids.forEach((id,j)=>{let u=allies[j];applyDb(u,id);u.eid=eid;u.autoUlt=true;applyEquip(u)});
      const r=sim();
      // 不同版本模板效果条数不同，召唤物的自动编号会变化，按主人和召唤键比较。
      const summons=get().units.filter(u=>u.sm);
      const nameOf=id=>{ const z=summons.find(u=>u.id===id); return z ? JSON.stringify([z.sm.owner,z.sm.key,z.name]) : id; };
      teams.push({ids,eid,acts:r.actions.map(a=>[a.t.toFixed(7),nameOf(a.uid),a.act,a.energy,a.sp,!!a.extra,a.frz]),ults:r.ultMarks.map(a=>[a.t.toFixed(7),nameOf(a.uid)])});
    }
    return {report,states,teams};
  }, saved);
  await page.close();
  assert.deepEqual(errors,[]);
  return result;
}
(async()=>{
  const b=await chromium.launch();
  try {
    const before=await run(b,process.argv[2]);
    const after=await run(b,process.argv[3],before.states);
    const reference=process.argv[4]?await run(b,process.argv[4],before.states):before;
    const r=after.report;
    const times=(key,id="A")=>r[key].filter(a=>a[0]===id).map(a=>a[1]);
    const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,a+" vs "+b);
    const ids=k=>r[k].slice(0,2).map(a=>a[0]).join("");
    for(const k of ["repull","20019","23008","23063","extra","frozen"])console.log(k,JSON.stringify(r[k].slice(0,5)));
    console.log("受影响的模板组",after.teams.filter((v,i)=>JSON.stringify(v)!==JSON.stringify(reference.teams[i])).map(v=>[v.ids,v.eid]));
    assert.equal(ids("tie"),"AB"); assert.equal(ids("group"),"BA"); assert.equal(ids("repull"),"AB");
    assert.equal(before.report.repull[0][0],"B");
    near(times("base")[0],100); near(times("base","B")[0],80);
    near(times("delay")[0],125); near(times("advance")[0],75);
    near(times("speed")[0],75); near(times("extra")[0],35); near(times("extra")[1],100);
    near(times("frozen","E")[1],150);
    assert.equal(r.edge.filter(a=>a[0]==="A")[2][3],0);
    assert.equal(r.edge.filter(a=>a[0]==="B")[2][3],1);
    for(const [id,speed] of [["A",133],["B",160]]){
      const first=10000/(speed+12);
      near(times(20019,id)[0],first); near(times(20019,id)[1],first+10000/speed);
      near(times(23008,id)[1],first+10000/speed);
    }
    near(times(23063)[2],17000/153+10000/133);
    near(times(23063,"B")[2],17000/153+10000/160);
    near(times(21047)[2],20000/141+10000/133);
    near(times("target","B")[0],50);
    near(times("reset")[1],175);
    near(times("breakDelay")[0],220);
    assert.deepEqual(r.paused,[]);
    assert.equal(ids("fraction"),"BA");
    assert.deepEqual(times("chain","E").slice(0,4),[100,100,200,200]);
    assert.deepEqual(r.faces,[["face0",20],["face1",20],["x",50],["boss",100]]);
    for (const [k,d,v] of [[1306,2,115],[1513,4,130],[125,2,106]]) {
      const speeds=r["buff"+k];
      assert.deepEqual(speeds.slice(0,d+1),[...Array(d).fill(v),100]);
      assert.equal(before.report["buff"+k][d],v);
    }
    assert.deepEqual(r.ocean.slice(0,4),[150,150,150,140]);
    assert.deepEqual(r.migrated,r[20019]);
    assert.ok(r.ultCount>0);
    assert.deepEqual(after.teams,reference.teams);
    console.log("通过",after.teams.length,"组模板");
  } finally {await b.close()}
})().catch(err=>{console.error(err.message.slice(0,600),err.stack.split("\n").slice(-3));process.exitCode=1});
