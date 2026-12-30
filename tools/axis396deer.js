// node tools/axis396deer.js index.html。临时页面、断网、仅使用合成配置。
const fs=require("node:fs"), assert=require("node:assert/strict"), {chromium}=require("playwright");
(async()=>{
  const file=process.argv[2]||"index.html", source=fs.readFileSync(file,"utf8");
  const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
  for(const key of [hook,loop]) assert.equal(source.split(key).length,2);
  const html=source.replace(hook,'  window.D={applyMon,applyDb,MON,simulate,get:()=>S,set:s=>S=s};\n'+hook)
    .replace(loop,'    if(window.probeD)return window.probeD({byId,killEnemy,enemyHitRatio,dbSnap,atkAct,flower:typeof ifFlower==="function"?ifFlower:null,heal:typeof ifSummonHeal==="function"?ifSummonHeal:null});\n'+loop);
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage(),errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
    await page.goto("http://localhost/");
    const result=await page.evaluate(()=>{
      const {get,set,MON,applyMon,simulate,applyDb}=window.D, init=structuredClone(get());
      let n=0; const failed=[];
      const eq=(x,y,note)=>{n++;if(JSON.stringify(x)!==JSON.stringify(y))failed.push([note,x,y]);};
      const deer="弗有垂暮的不老仙",leaf="缃叶之杪（不老仙）",flower="繁花之杪（不老仙）",fruit="嘉实之杪（不老仙）",wind="肃风之杪（不老仙）";
      function team(names,hp=true){
        const a={kind:"ally",id:"a",name:"我方",effects:[],base:101,spd:101,maxE:100,startE:50,autoUlt:false};
        const b={...a,id:"b",name:"我方2",effects:[]};
        const enemies=names.map((name,i)=>{
          const z={kind:"enemy",id:"e"+i,name,effects:[],base:100,spd:100,ehp:10000};
          applyMon(z,MON.m.findIndex(m=>m.n===name));
          if(z.mon!==name)throw Error(name);
          z.spd=z.base=160;return z;
        });
        set({...structuredClone(init),cycles:3,dg:{...init.dg,eHit:true,eHp:hp,mt:1},units:[a,b,...enemies],events:[]});
        applyDb(a,1003);Object.assign(a,{act:"basic",atk:1200,autoUlt:false});
      }
      function probe(fn){window.probeD=fn;try{simulate()}finally{window.probeD=null}}
      const bonus=(t,u)=>t.dbSnap(u).filter(b=>b[0]==="dmg" && b[1]==="").map(b=>b[2]);
      for (const hp of [true,false]){
        team([deer,leaf,leaf,flower],hp);
        probe(t=>{
          const {a,e0:d,e1:l,e2:l2,e3:f}=t.byId;
          for(const z of [d,l,l2,f])z.dist=10000;
          t.atkAct(a,false,"basic");
          eq([d.dist,l.dist,l2.dist,f.dist],[9400,10000,10000,10000],"单体实际受击且图腾不叠加");
          t.atkAct(a,false,"ult");
          eq([d.dist,l.dist,l2.dist,f.dist],[8800,10000,10000,9400],"群体排除缃叶自身");
          l.gone=l2.gone=true;
          t.atkAct(a,false,"basic");eq(d.dist,8800,"光环结束");
        });
      }
      team([deer,leaf,flower,wind,fruit,"缃叶之杪"]);
      probe(t=>{
        const {a,b,e0:d,e1:l,e2:f,e3:w,e4:g,e5:normal}=t.byId;
        for(const z of [d,l,f,w,g,normal]){z.ehc=2000;z.ehx=10000;}
        d.ehx=50000;
        for(const z of [d,l,f,w])t.flower?.(z);
        eq([d.ehc,l.ehc,f.ehc,w.ehc],[2000,2500,2000,2500],"回生图腾按目标生命上限");
        l.ehc=9999;t.flower?.(l);eq(l.ehc,10000,"不超过生命上限");
        f.gone=true;t.flower?.(w);eq(w.ehc,2500,"繁花离场");
        t.heal?.(d);eq([w.ehc,f.ehc,d.ehc,normal.ehc],[3250,2000,2000,2000],"回生按不老仙上限，仅在场专属枝梢");
        eq(t.enemyHitRatio(d,396)[0],6.4,"斑龙触三枝");
        const base=bonus(t,a),other=bonus(t,b);
        t.killEnemy(w,a);
        eq(bonus(t,a),base.concat(10),"击杀者首层");eq(bonus(t,b),other,"其他人不加层");
        t.killEnemy(l,a);eq(bonus(t,a),base.concat(20),"第二层");
        eq(t.enemyHitRatio(d,396)[0],4.8,"斑龙触一枝");
        t.killEnemy(normal,a);eq(bonus(t,a),base.concat(20),"普通枝梢不叠层");
        t.killEnemy(g,b);eq(bonus(t,b),other.concat(10),"第二名击杀者独立计数");
        eq(t.enemyHitRatio(d,396)[0],4,"斑龙触零枝");
      });
      team(["丰饶玄鹿",leaf,flower]);
      probe(t=>{
        const {a,e0:d,e1:l,e2:f}=t.byId;
        d.dist=10000; l.ehc=1000;t.flower?.(l);t.heal?.(d);t.atkAct(a,false,"basic");
        eq([d.dist,l.ehc],[10000,1000],"非不老仙不触发");
        const base=bonus(t,a);t.killEnemy(f,a);eq(bonus(t,a),base,"普通玄鹿阵容击杀不增伤");
      });
      team([deer,leaf,flower,fruit]);eq(simulate().actions.length>0,true,"完整模拟");
      return {n,failed};
    });
    console.log("axis396deer",result.n-result.failed.length,"passed",result.failed);
    assert.deepEqual(errors,[]);assert.deepEqual(result.failed,[]);
  }finally{await browser.close();}
})().catch(err=>{console.error(err.message.slice(0,700));process.exitCode=1;});
