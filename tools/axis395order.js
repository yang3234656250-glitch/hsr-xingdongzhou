// node tools/axis395order.js index.html
const fs=require('node:fs'), assert=require('node:assert/strict');
const {chromium}=require('playwright');
async function check(browser,path) {
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const src=fs.readFileSync(path,'utf8'), hook='  syncInfoRows(S);   // 说明行';
  assert.equal(src.split(hook).length,2);
  const html=src.replace(hook,'  window.axis={simulate,helperCheck,cycleOf,teamDmg,get:()=>S,set:s=>{S=s}};\n'+hook);
  await page.route('**/*',r=>r.request().isNavigationRequest()
    ?r.fulfill({contentType:'text/html; charset=utf-8',body:html}):r.abort());
  await page.goto('http://localhost/');
  const result=await page.evaluate(()=>{
    const {get,set,simulate,helperCheck,cycleOf,teamDmg}=window.axis;
    const init=structuredClone(get()),failures=[];
    let checks=0;
    function eq(actual,expected,name) {
      checks++;
      if(JSON.stringify(actual)!==JSON.stringify(expected)) failures.push({name,actual,expected});
    }
    const unit=(id,spd=100)=>({id,name:id,kind:'ally',spd,base:100,effects:[],autoUlt:false});
    const run=(units,events=[],cycles=1)=>{
      set({...structuredClone(init),cycles,c0:150,cn:100,units,events});
      return simulate();
    };
    const events=(n,type,av=20,value=1)=>Array.from({length:n},(_,i)=>({id:'m'+i,target:'a',av,type,value}));
    const many=run([unit('a')],events(80,'delay'));
    eq([!!many.stats.loop,many.marks.filter(m=>m.from==='事件').length],[false,80],'同一时刻推条事件不算行动');
    const tie=run(Array.from({length:60},(_,i)=>unit('a'+i)));
    eq([!!tie.stats.loop,tie.actions.length],[false,60],'自然同速不重复计数');
    for (const n of [60,120,121]) {
      const r=run([unit('a')],events(n,'extra'));
      eq([!!r.stats.loop,r.actions.filter(a=>a.extra).length,r.actions.filter(a=>!a.extra).length],
        [n>120,Math.min(n,120),n>120?0:1],'同一时刻额外行动 '+n);
    }
    const self=unit('a');
    self.effects=[{id:'advance',type:'advance',trigger:'turn',target:'self',value:100}];
    const infinite=run([self]);
    eq([!!infinite.stats.loop,infinite.actions.length],[true,120],'真实无限自拉条仍然停止');
    for(const boundary of [150,250]) {
      for(const dt of [-5e-7,0,5e-10,5e-7]) {
        const n=boundary===150?1:2, speed=10000/(boundary+dt);
        const one=run([unit('a',speed)],[],n);
        const more=run([unit('a',speed)],[],n+1), inside=dt<=1e-9;
        const cfg={who:'a',T:boundary,K:1};
        more.actions[0].__dmg={total:10};
        eq([one.actions.length,more.actions[0].cycle,helperCheck(more,more,cfg),teamDmg(more,boundary)],
          [Number(inside),inside?n-1:n,inside,inside?10:0],'轮界、配速助手与伤害统计 '+boundary+'+'+dt);
      }
    }
    return {checks,failures};
  });
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify(result));
  assert.equal(result.failures.length,0);
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});
  try {await check(browser,process.argv[2]||'index.html')}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
