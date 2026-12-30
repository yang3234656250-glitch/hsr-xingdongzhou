/* node tools/axis396hero.js index.html
 * 测试只运行内存中的模拟器，不读取用户存档，不加载资源。 */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const file=process.argv[2]||"index.html";
const src=fs.readFileSync(file,"utf8").split("<script>")[1].split("</script>")[0];
const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
for(const k of [hook,loop]) assert.equal(src.split(k).length,2);
const program=src.slice(0,src.indexOf(hook)).replace(loop,
  "    return probe({byId,marks,edbAll,apply,fx,atkAct,teamFire,dbSnap,shAmt,healAmt,endTurn,stNow,statVal});\n"+loop)+
  "  globalThis.axis={simulate,applyDb,applyEquip,get:()=>S,set:s=>{S=s},fixHero396,cardStat};})();";
const stub=new Proxy(()=>{}, {get:(_,key)=>key===Symbol.iterator?[][Symbol.iterator].bind([]):stub,apply:()=>stub});
const ctx={console,structuredClone,matchMedia:stub,addEventListener(){},document:stub,window:stub,localStorage:{getItem:()=>null},location:{hash:"",search:""},navigator:{userAgent:""},setTimeout:()=>0,clearTimeout(){}};
vm.runInNewContext(program,ctx,{filename:file,timeout:10000});
const {get,set,simulate,applyDb,applyEquip,fixHero396,cardStat}=ctx.axis;
const init=structuredClone(get());
let checks=0;
function eq(actual,expected,name){
  assert.deepEqual(JSON.parse(JSON.stringify(actual??null)),JSON.parse(JSON.stringify(expected)),name);
  checks++;
}

function team(id,eid=0,rP=0){
 const units=["a","b","x","y","z","w","v"].map((id,i)=>({
    id,name:id,kind:i<2?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300
 }));
 set({...structuredClone(init),cycles:5,spStart:1,units,events:[],dg:{...init.dg,mt:1,noBrk:false}});
 const a=units[0];applyDb(a,id);
 Object.assign(a,{eid,rP,startE:0,autoUlt:false,act:"skill"});
 applyEquip(a);
 applyDb(units[1],1009);
 return a;
}
function probe(fn){ctx.probe=t=>fn(t,t.byId.a,t.byId.b,t.byId.x);simulate();}
const rounded=n=>Math.round(n*1e7)/1e7;
for (const choice of ["","def","spd","atk"]){
 const a=team(1006,3);a.swE2Choice=choice;
 probe((t,u,b,x)=>{
   b.lastAct="skill";
   t.atkAct(b,false,"skill");
   const q=z=>z.buffs.filter(v=>v.key?.startsWith("a:qx"));
   eq(["x","y","z","w","v"].map(id=>q(t.byId[id]).length),choice?[1,1,1,1,0]:[0,0,0,0,0],"银狼二魂实际弹射目标 "+choice);
   if (!choice) return;
   eq([q(x)[0].v,q(x)[0].left],[choice==="def"?13.2:choice==="spd"?-6.6:11,4],"等级和持续回合 "+choice);
   t.endTurn(x);t.endTurn(u);eq(q(x)[0].left,3,"只按敌人自己的回合减少");
   t.atkAct(b,false,"basic");eq([q(x).length,q(x)[0].left],[1,4],"再次攻击刷新");
   if(choice==="def"){u.lastAct="basic";t.atkAct(u,false,"basic");eq(q(x).length,1,"与天赋共用同名缺陷");}
 });
}
for(const level of [0,1,2,5]) {
 const u=team(1104,level);
 let e=u.effects.find(x=>x.frz);
 eq([e.off,e.value,e.note.includes("100%")],[true,level>=5?66:60,true],"杰帕德默认关与等级");
 e.off=false;u.eid=level?0:1;applyEquip(u);fixHero396(get());fixHero396(get());
 eq(e.off,false,"切换星魂和迁移保留手选");
}
for(const [r,m,p,pct] of [[303,"atk",80,20],[303,"atk",121,25],[304,"def",49.9,0],[304,"def",50,15]]){
 const u=team(1104,0,r);u["panelEhr"+r]=p;
 eq(cardStat(u,m),u[m],"面板默认不追加");
 u["addEhr"+r]=true;const wanted=rounded(u[m]+u[m+"B"]*pct/100);
 eq(rounded(cardStat(u,m)),wanted,"补条件部分");
 probe((t,a)=>{
  eq(rounded(t.stNow(a,m)),wanted,"战斗属性");
  eq(rounded(t.shAmt(a,m,100,0)),wanted,"护盾按修正后的属性计算");
  eq(rounded(t.healAmt({mode:m},a,a,100,0,false)),wanted,"治疗按修正后的属性计算");
 });
 eq(u[m],m==="def"?500:1500,"不改面板");
 u.rP=301;applyEquip(u);eq(cardStat(u,m),u[m],"换套后停止生效");
}
for(const [id,bk] of [[8009,"ultcd"],[1407,"roar"],[1407,"tal"],[1413,"tcd"],[1413,"talcd"]]){
 const a=team(id);
 const e=a.effects.find(x=>x.bk===bk&&x.target!=="self"&&x.target!=="ultpick");
 eq(e.count,"own","新模板计时 "+bk);
 delete e.count;delete e.skipBorn;fixHero396(get());fixHero396(get());
 eq(e.count,"own","旧模板计时 "+bk);
 if(e.target!=="team")continue;
 probe((t,u,b)=>{
  const effect=u.effects.find(x=>x.id===e.id);
  t.apply({...effect,wxA:undefined},u,u.color);
  const buff=()=>b.buffs.find(x=>x.key.startsWith("a:"+bk+":"));
  eq(buff()?.left,3,"全体效果分开计时");
  u.turns++;t.endTurn(u);eq(buff()?.left,3,"施放者结束不扣队友时长");
  b.turns++;t.endTurn(b);eq(buff()?.left,2,"队友结束扣自身时长");
 });
}
console.log("角色与位面专项通过",checks,"项");
