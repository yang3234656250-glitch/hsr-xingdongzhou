// node tools/axis396beast.js index.html
const fs=require("node:fs"), assert=require("node:assert/strict"), {chromium}=require("playwright");
(async()=>{
  const file=process.argv[2]||"index.html", source=fs.readFileSync(file,"utf8");
  const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
  for(const key of [hook,loop]) assert.equal(source.split(key).length,2);
  const html=source.replace(hook,'  window.D={applyMon,applyDb,MON,simulate,get:()=>S,set:s=>S=s};\n'+hook)
    .replace(loop,'    if(window.probeD)return window.probeD({byId,killEnemy,dbSnap,edbSnap,atkAct,beastStatus,enTp,aiPick,doBreak,endTurn,onAha,ultLock});\n'+loop);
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
      function team(name){
        const a={kind:"ally",id:"a",name:"我方",effects:[],base:101,spd:101,maxE:100,startE:50,autoUlt:false};
        const z={kind:"enemy",id:"z",name,effects:[],base:100,spd:100,ehp:10000};
        applyMon(z,MON.m.findIndex(m=>m.n===name));if(z.mon!==name)throw Error(name);
        set({...structuredClone(init),cycles:6,dg:{...init.dg,eHit:false,eHp:false,mt:1},units:[a,z],events:[]});
        applyDb(a,1003);Object.assign(a,{act:"basic",atk:1200,autoUlt:false});
        return z;
      }
      function probe(fn){window.probeD=fn;try{simulate()}finally{window.probeD=null}}
      const z=team("渊兽原体"), action=()=>simulate().actions;
      const off=action(),seq=off.filter(x=>x.uid==="z");
      eq(seq.slice(0,4).map(x=>x.eskill),["饥饿的吐息","拟态发光诱饵","原初的圣餐","截击捕食行为"],"渊兽顺序");
      eq(seq[0].t,seq[1].t,"双行动");
      eq(off.some(x=>x.paralyzed),false,"默认无毒");
      z.beastHit=true;
      const on=action().filter(x=>x.uid==="a");
      eq(on.some(x=>x.paralyzed && !x.act),true,"麻痹跳过");
      probe(t=>{
        const {a,z}=t.byId;
        const poison=()=>t.beastStatus(z,1234,[a]);
        poison();eq(t.dbSnap(a).some(b=>b[0]==="beastFatigue" && b[2]===75),true,"兽毒虚弱");
        a.turns++;t.endTurn(a);eq(a.beastSource,"z","一回合保留");a.turns++;t.endTurn(a);eq(a.beastSource,undefined,"两回合结束");
        poison();t.beastStatus(z,1235,[a]);eq([a.beastSource,t.ultLock(a)],[undefined,"麻痹"],"转化控制");
        t.endTurn(a);eq(t.ultLock(a),"","解除控制");
        poison();a.dist=3000;a.elation=true;t.onAha();eq([a.beastSource,a.dist],[undefined,0],"欢愉技解毒");
        poison();a.dist=3000;t.doBreak(z,a,"火",600);eq([a.beastSource,a.dist],[undefined,0],"击破解毒");
      });
      z.seq=[1233,1236];eq(action().filter(x=>x.uid==="z").slice(0,2).map(x=>x.eskill),["截击捕食行为","拟态发光诱饵"],"自编不改");
      for (const [name,base,el] of [["曙光",811,"虚"],["灰烬",816,"物"],["苍翼",821,"量"],["赤焰",826,"火"]]){
        team("破晓战队•"+name);
        const arr=action().filter(x=>x.uid==="z");
        eq(arr.slice(0,5).map(x=>x.eskill),["破晓战刃","破晓飞轮","破晓飞轮","破晓意志","破晓剑影舞"],"力场循环 "+name);
        eq(arr[0].t,arr[1].t,"双行动 "+name);
        probe(t=>{
          const {a,z}=t.byId;
          t.beastStatus(z,base+2,[]);eq(t.enTp(z),true,"力场保护 "+name);
          z.dist=5500;t.atkAct(a,false,"basic");eq(z.dist,el==="火"?0:5500,"火属性触发 "+name);
          for(let i=1;i<7;i++)t.atkAct(a,false,"basic");
          eq(t.aiPick(z,z.seq),base+4,"七击退散 "+name);
          t.beastStatus(z,base+4,[]);eq(t.enTp(z),false,"退散 "+name);
          eq(t.edbSnap(z).filter(b=>["vuln","resRed"].includes(b[0])).slice(-2),[["vuln","",30],["resRed","",40,el]],"失意 "+name);
          z.turns++;t.endTurn(z);z.turns++;t.endTurn(z);
          eq(z.buffs.some(b=>b.dawnLoss),false,"失意结束 "+name);
        });
      }
      return {n,failed};
    });
    console.log("axis396beast",result.n-result.failed.length,"passed",result.failed);
    assert.deepEqual(errors,[]);assert.deepEqual(result.failed,[]);
  }finally{await browser.close();}
})().catch(err=>{console.error(err.message.slice(0,700));process.exitCode=1;});
