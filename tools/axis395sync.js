// node tools/axis395sync.js index.html。仅用离线快照与可控计时器。
const fs=require("node:fs"), vm=require("node:vm"), assert=require("node:assert/strict");
const src=fs.readFileSync(process.argv[2]||"index.html","utf8");
const i=src.indexOf('    const ref = db.doc("axis/config")'), j=src.indexOf('  })();',i);
assert(i>=0 && j>i);
function fixture(hadLocal=true) {
  const pending=new Map(), listeners={}, writes=[], history=[], stored=[];
  let resolve, notify, unblock;
  const read=new Promise(r=>resolve=r);
  const snap=(v,ts,w=false)=>({exists:!!v,metadata:{hasPendingWrites:w},data:()=>({cfg:JSON.stringify({v}),ts})});
  const ref={get:()=>read,onSnapshot:f=>notify=f,set:x=>{writes.push(x);return new Promise(r=>unblock=r);}};
  const c={db:{doc:()=>ref},document:{activeElement:null,addEventListener:(k,v)=>listeners[k]=v},S:{v:1},localTs:0,localEdited:false,
    hadLocal,undoing:false,adopting:false,cloudSig:null,cloudPush(){},cloudMsg(){},beforeReplace(){history.push(c.S.v);},
    persistLocal:(s,t)=>stored.push([JSON.parse(s).v,t]),loadConfig:x=>c.S=x,
    setTimeout:f=>{pending.set(f,f);return f;},clearTimeout:f=>pending.delete(f),localStorage:{setItem(){}},TSKEY:"ts"};
  const boot=vm.runInNewContext("(async()=>{"+src.slice(i,j)+"})();",c);
  return {c,history,stored,writes,open:(v,t)=>{resolve(snap(v,t));return boot;},send:(...a)=>notify(snap(...a)),
    edit:(v,t)=>{c.S={v};c.localTs=t;c.localEdited=true;c.cloudPush();},
    focus:()=>c.document.activeElement={tagName:"INPUT"},blur:()=>{c.document.activeElement=null;listeners.focusout?.();},
    run:()=>[...pending.keys()].map(f=>{pending.delete(f);return f();}),finish:()=>unblock()};
}
(async()=>{
  const results={};
  let f=fixture(false);
  f.edit(2,30);f.run();results.wait=!f.writes.length;
  await f.open(3,10);f.run();results.initial=f.c.S.v===2&&f.writes[0]?.ts===30;
  f=fixture();await f.open(1,10);results.sameInitial=f.stored[0]?.[1]===10;
  f.send(1,20);results.sameNext=f.stored.at(-1)?.[1]===20;
  f.focus();f.send(4,40);f.send(3,30);results.hold=f.c.S.v===1;
  f.blur();f.run();results.latest=f.c.S.v===4;
  f.focus();f.send(5,50);f.edit(6,60);f.blur();f.run();results.newEdit=f.c.S.v===6;
  f=fixture();await f.open(1,10);f.edit(2,20);const wait=f.run();
  f.send(3,30);results.busy=f.c.S.v===2;f.finish();await Promise.all(wait);results.afterWrite=f.c.S.v===3;
  f=fixture(false);await f.open(2,20);results.quiet=f.history.length===0;
  f.send(3,30);results.history=f.history[0]===2;f.send(4,40,true);results.noEcho=f.c.S.v===3;
  f=fixture(false); f.focus();await f.open(2,20);f.send(2,20);f.blur();f.run();
  results.initialEcho=f.history.length===0&&f.c.S.v===2;
  const bad=Object.keys(results).filter(k=>!results[k]);
  console.log("axis395sync",Object.keys(results).length-bad.length,"passed",bad);assert.deepEqual(bad,[]);
})().catch(err=>{console.error(err.message);process.exitCode=1;});
