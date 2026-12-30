// node tools/axis396g3.js index.html。临时页面、断网、仅使用合成配置。
const fs=require("node:fs"), assert=require("node:assert/strict"), {chromium}=require("playwright");
(async()=>{
  const file=process.argv[2]||"index.html", source=fs.readFileSync(file,"utf8");
  const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
  for(const key of [hook,loop]) assert.equal(source.split(key).length,2);
  const html=source.replace(hook,'  window.G3={applyMon,MON,simulate,renderEditor,get:()=>S,set:s=>S=s,migrate:typeof fixG3==="function"?fixG3:null};\n'+hook)
    .replace(loop,'    if(window.g3Probe)return window.g3Probe({byId,monOf,killEnemy,enemyResources,attackable,enTp,start:typeof beginCoreCharge==="function"?beginCoreCharge:null});\n'+loop)
    .replace("beginCoreCharge(actor);","{beginCoreCharge(actor); if(window.stopCharge) for(const part of coreParts(actor))killEnemy(part,byId.a);}");
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage(),errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
    await page.goto("http://localhost/");
    const result=await page.evaluate(()=>{
      const {get,set,MON,applyMon,simulate,migrate,renderEditor}=window.G3, init=structuredClone(get());
      let n=0; const failed=[];
      const eq=(x,y,note)=>{n++;if(JSON.stringify(x)!==JSON.stringify(y))failed.push([note,x,y]);};
      function team(names){
        const a={kind:"ally",id:"a",name:"我方",effects:[],base:101,spd:101,maxE:100,startE:50,autoUlt:false};
        const enemies=names.map((name,i)=>{
          const z={kind:"enemy",id:"e"+i,name,effects:[],base:100,spd:100,ehp:10000};
          applyMon(z,MON.m.findIndex(m=>m.n===name));
          if(z.mon!==name)throw Error(name);
          z.spd=z.base=160;return z;
        });
        set({...structuredClone(init),cycles:14,dg:{...init.dg,eHp:true,mt:1},units:[a,...enemies],events:[]});
        return enemies;
      }
      function probe(fn){window.g3Probe=fn;try{simulate()}finally{window.g3Probe=null}}
      const acts=()=>simulate().actions.filter(a=>a.uid==="e0").map(a=>a.eskill);
      for (const name of ["被征服者","征服或被征服","永眠墓碣"]) {
        const [u]=team([name]);eq(acts().length,0,name);
        probe(t=>eq(t.attackable().map(z=>z.id),["e0"],"仍可选 "+name));
        u.noAct=false;eq(acts().length>0,true,"允许保留空回合 "+name);
      }
      for(const name of ["兴风者","兴风者（错误）"]){
        const [u]=team([name]);
        eq(u.seq.includes(643),false,"成功和失败不再连放 "+name);
        const q=name==="兴风者"?[638,639,640,643,641]:[638,639,640,643,644,645];
        u.seq=q.slice();u.skOv={4:643};migrate?.(get());eq(u.seq,q,"保留逐次指定");
        delete u.skOv;migrate?.(get());eq(u.seq,q.filter(k=>k!==643),"迁移默认循环");
        u.seq=[640,643];migrate?.(get());eq(u.seq,[640,643],"保留自编失败招");
      }
      const [arm]=team(["哀悯长臂"]);arm.stw="雷风量";arm.monWeak="冰量";
      probe(t=>eq(t.monOf(t.byId.e0).w,"冰量","覆盖关卡弱点"));
      renderEditor();
      const field=document.querySelector('[data-f="monWeak"]');
      eq(!!field,true,"模板弱点编辑");
      if(field){field.value="";field.dispatchEvent(new Event("change",{bubbles:true}));}
      probe(t=>eq(t.monOf(t.byId.e0).w,"雷风量","清空恢复关卡弱点"));
      for (const [name,first,last,k] of [["「哲学的胎儿」星期日","太初有道","太初有为",7],["「齐响诗班」神主日","太初有道","太初有为",7],["黑潮斗将","死斗绝命","破心灭道",3],["黑潮斗将（错误）","死斗绝命","破心灭道",2],["云骑骁卫•彦卿（完整）","剑气凝","风归云动，天河泻梦",2]]){
        const [u]=team([name]);u.waitCharge=true;
        const a=acts(),i=a.indexOf(first);eq(i>=0,true,"出现蓄力 "+name);
        eq(a.indexOf(last)-i,k,"释放间隔 "+name);
        u.seq=u.seq.filter(v=>[first,last].includes(MON.sk[v].n)); eq(acts()[1],last,"自编顺序 "+name);
      }
      for(const suffix of ["","（承露天人）"]){
        const boss="反造物主，流溢之恨"+suffix, logos="被操弄的逻各斯"+suffix, mythos="被囚禁的秘所思"+suffix;
        const other="被操弄的逻各斯"+(suffix?"":"（承露天人）");
        team([boss,logos,mythos,other]);
        probe(t=>{
          const {a,e0:b,e1:l,e2:m,e3:o}=t.byId;
          l.ehc=51;m.ehc=28;o.ehc=87;
          t.start?.(b);
          eq([l.ehc,m.ehc,o.ehc],[10000,10000,87],"回满同形态部件 "+boss);
          eq(t.attackable().includes(b),false,"首领暂时不可选");
          eq(t.enTp(b),true,"蓄力保护");
          t.killEnemy(l,a);eq(t.attackable().includes(b),false,"单个重创");
          a.e=85;
          const sk=suffix?1376:101;
          t.enemyResources(b,MON.sk[sk],sk,[a],a);
          eq(a.e,85,"异形态逻各斯不扣能");
          t.killEnemy(m,a);eq(t.attackable().includes(b),true,"解除不可选");
          eq(b.coreCanceled,true,"全部重创取消蓄力");
        });
        const [b]=team([boss,logos,mythos]); b.seq=suffix?[1375,1376]:[100,101];
        eq(acts()[1],"烧尽神国，弃绝世界","正常释放 "+boss);
        window.stopCharge=true;
        try {eq(acts()[1],"蓄力已解除","重创后不再释放 "+boss);}finally{window.stopCharge=false;}
      }
      return {n,failed};
    });
    console.log("axis396g3",result.n-result.failed.length,"passed",result.failed);
    assert.deepEqual(errors,[]);assert.deepEqual(result.failed,[]);
  }finally{await browser.close();}
})().catch(err=>{console.error(err.message.slice(0,700));process.exitCode=1;});
