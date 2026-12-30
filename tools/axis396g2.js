// node tools/axis396g2.js index.html
const fs=require("node:fs"), assert=require("node:assert/strict");
const { chromium }=require("playwright");
async function run(browser,path) {
  const page=await browser.newPage(),errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  const html=fs.readFileSync(path,"utf8"),hook="  syncInfoRows(S);   // 说明行", hit="          const skIdx = skI;";
  for(const a of [hook,hit])assert.equal(html.split(a).length,2);
  const body=html.replace(hook,'  window.axis={get:()=>S,set:s=>S=s,MON,applyMon,simulate,monPhV,options:typeof enemyOptions396==="function"?enemyOptions396:null};\n'+hook)
    .replace(hit,hit+' rec.testTargets=tgs.map(x=>x.id); rec.testStatus=statusTargets.map(x=>x.id);rec.testK=skI;');
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body}):route.abort());
  await page.goto("http://localhost/");
  const result=await page.evaluate(()=>{
    const {get,set,MON,applyMon,simulate,monPhV,options}=window.axis,init=structuredClone(get());
    let checks=0;
    const failures=[];
    function eq(actual,expected,name) {
      checks++;
      if(JSON.stringify(actual)!==JSON.stringify(expected)) failures.push({name,actual,expected});
    }
    function enemy(seq,extra={},id="x",name=null) {
      const z={name:id,kind:"enemy",id,effects:[]};
      const index=MON.m.findIndex(m=>name?m.n===name:m.k?.includes(seq[0]));
      if(index<0) throw Error(name||seq);
      applyMon(z,index);
      return Object.assign(z,{seq:seq||z.seq,base:100,spd:100,opening:0,atkWho:"rot",ehp:100000},extra);
    }
    function fight(units,cycles=2,eHp=true) {
      const allies=["a","b","c","d"].map(id=>({kind:"ally",id,name:id,base:1,spd:1,effects:[],hp:4000,autoUlt:false}));
      set({...structuredClone(init),cycles,c0:150,cn:100,dg:{...init.dg,eHp},units:[...allies,...units],events:[]});
      return simulate().actions.filter(a=>a.testK!=null);
    }
    const test=(k,options={})=>fight([enemy([k],options)],1)[0].testTargets;
    const mode={targetCount396:true,atkWho:"d"};
    for (const [k,targets] of [[291,"dab"],[507,"abcd"],[354,"da"],[495,"da"],[730,"d"],[737,"d"]]) {
      eq(test(k,mode),[...targets],"技能人数 "+k);
    }
    eq(test(354),["a"],"旧档不改人数");
    eq(test(291),[..."abcd"],"旧档群攻");
    eq(test(730,{...mode,atkWho:"all"}),[..."abcd"],"强制全体优先");
    eq(test(438,{...mode,lotusCount396:"3"}),[..."dab"],"手填邪愿散华");
    for (const k of [172,302]) {
      eq(test(k,{shock396:true,shock396_a:true,shock396_d:true}),["a","d"],"触电不重复 "+k);
      eq(test(k),[..."abcd"],"旧档触电 "+k);
    }
    for(const [a,b] of [[763,764],[1514,1515],[837,836],[838,836],[1342,1340],[1343,1340]]) {
      const rows=fight([enemy([a,b],{targetCount396:true})]);
      eq(rows[1]?.testTargets,["a","b"],"双锁定 "+a);
    }
    for(const [a,b,name] of [[1170,99,"反造物主，流溢之恨"],[1550,1374,"反造物主，流溢之恨（承露天人）"]]) {
      const rows=fight([enemy([a],{targetCount396:true}),enemy(null,{},"y",name)],1);
      const cast=rows.find(x=>x.uid==="y");
      eq([cast?.testK,cast?.testTargets],[b,["a","b"]],"跨单位双锁定 "+a);
    }
    const forced=fight([enemy([1168,1167]),enemy([94,95,96],{},"y","反造物主，流溢之恨")]);
    eq(forced.filter(a=>a.uid==="y").map(a=>a.testK),[97,94],"点名后从原出招表继续");
    const curse=fight([enemy([652])],1)[0];
    eq([curse.testStatus,curse.testTargets],[[..."abcd"],[]],"末日诅咒仅指定状态目标");
    for (const k of [367,370,489,963]) {
      const rows=fight([enemy([k],{assist396:"y"}),enemy([354],{spd:50},"y")],1);
      eq(rows.map(x=>[x.uid,x.t]),[["x",100],["y",100]],"立即行动 "+k);
    }
    for (const k of [1119,1510]) {
      const rows=fight([enemy([k],{assist396:"y",spd:200}),enemy([354],{},"y")],1);
      eq(rows.filter(x=>x.uid==="y").map(x=>x.t),[100,100],"风行触发回合不连锁 "+k);
    }
    const boss=enemy(null,{phs:"100,100,100"},"x","不死神实•幻胧");
    eq(fight([boss],4).map(x=>x.testK),[53,54,55,56],"幻胧首阶段");
    const p=monPhV(boss,3);
    eq(p.mp[56],[1,3],"手填单次使用合并后的阶段");
    eq(p.mp[59],[2,3],"锁定合并后的阶段");
    eq(monPhV({mon:"「哲学的胎儿」星期日"},3).mp[11],undefined,"无阶段限制优先");
    eq(fight([boss],5,false).map(x=>x.testK),[53,54,55,56,57],"未开扣血保持原样");
    eq(fight([enemy(null,{phs:"50,100"},"x","乘间抵隙的煽动者")],8).map(x=>x.testK).slice(-1),[69],"煽动者第八招");
    for(const [k,field] of [[291,"targetCount396"],[438,"lotusCount396"],[172,"shock396"],[367,"assist396"]]){
      eq(!!options?.(enemy([k]),0).includes(field),true,"敌人卡显示 "+field);
    }
    return {checks,failures};
  });
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify(result));
  assert.equal(result.failures.length,0);
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});
  try {await run(browser,process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
