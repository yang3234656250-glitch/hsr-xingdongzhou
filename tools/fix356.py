"""tv 356，敌人第 32 批。python -B tools/fix356.py index.html <StarRailRes index_new/cn> <monlib 数据目录>
MonsterConfig、MonsterTemplateConfig、EliteGroup、MonsterSkillConfig、TextMapCHS
取自 DimbreathBot/TurnBasedGameData。只追加形态，不重排旧技能编号。
"""
import json,re,sys
from fixlib import Fix
from monlib import Mon,WK,num
F=Fix(sys.argv[1],356,sys.argv[2])
M=Mon(sys.argv[3])
mon=F.grab('MON')
ms,sk=mon['m'],mon['sk']
old=len(sk)
def template(name):
    x,=[x for x in ms if x['n']==name]
    return x
def add(mid,owner,tag):
    assert mid in M.MC[owner]['SummonIDList']
    mc=M.MC[mid]
    name=M.name(mid)+'（'+tag+'）'
    assert all(t['n']!=name for t in ms)
    o=M.build(mon,mid,name)
    ids=[sid for sid in mc['SkillList'] if sid in M.MS and M.T(M.MS[sid].get('SkillName'))]
    for j in o['k']+o.get('p',[]):
        k=sk[j]
        k['n']=re.sub('<[^>]+>','',k['n'])
        same=[x for x in sk[:old] if all(x.get(f)==k.get(f) for f in ('n','t','sp','d'))]
        attrs=[{a:v for a,v in x.items() if a not in ('n','t','sp','d')} for x in same]
        if attrs and all(x==attrs[0] for x in attrs):k.update(attrs[0])
        if k['n']=='无生不灭':
            assert '行动条变化' in k['d'] and '无法被消灭' in k['d']
            k.update(ndp=1,zc=1)
    assert all(max(M.MS[x].get('PhaseList') or [0])<=1 for x in ids)
    rs={}
    for x in mc.get('DamageTypeResistance',[]):
        e=x['DamageType'];v=num(round(x['Value'].get('Value',0)*100,4))
        if v!=(0 if e in mc.get('StanceWeakList',[]) else 20):rs[WK[e]]=v
    if rs:o['rs']=rs
    ms.append(o)
    print(mid,name,[(j,sk[j]['n']) for j in o['k']])
    return o
def alt(parent,o):
    a,=[a for L in template(parent)['smn'].values() for a in L if a[0]==o['n'].split('（')[0]]
    if len(a)==2:a.append([])
    a[2].append(o['n'])
for mid in range(5013041,5013072,10):add(mid,5013090,'破晓战队')
for mid in range(2022072,2022103,10):
    o=add(mid,2024016,'不老仙')
    alt('弗有垂暮的不老仙',o)
for mid in (4032062,4032072):
    o=add(mid,4035012,'承露天人')
    assert all(any(sk[j].get(k) for j in o['p']) for k in ('zr','zc','ndp'))
spider=add(1012021,1013010,'灰熊')
for parent in ('自动机兵•灰熊','自动机兵•灰熊（错误）'):alt(parent,spider)
dice=add(8032032,8034011,'诡弈砂金·败罚')
assert '生命值最低为1' in sk[dice['p'][0]]['d']
dice['hpFloor']=1
regular=template('「所有或一无所有」')
assert '不会受到伤害' in sk[regular['p'][0]]['d']
regular['immuneDmg']=1
pony=template('月夜天马（狮震八方）')
assert '受到的伤害均由【狮震八方】承受' in sk[pony['p'][0]]['d']
pony['shareTo']=[template('狮震八方•皎阳似火的飞翼兽')['n']]
echo=template('旧梦的回声')
assert '齐响诗班' in sk[echo['p'][0]]['d']
echo['shareTo']=[o['n'] for o in ms if any('「旧梦的回声」受到的伤害均由' in sk[i]['d'] for i in o.get('p',[]))]
assert len(echo['shareTo'])==5
conductor=template('万籁齐响的指挥家')
assert any('回合结束时' in sk[i]['d'] and '恢复韧性' in sk[i]['d'] for i in conductor['p'])
conductor['recoverBroken']='旧梦的回声'

# 核对同名组长，去掉 unbreak 后已有相同技能，勿再追加。
leader=template('资深员工•组长（幻象）')
names={re.sub('<[^>]+>','',M.T(M.MS[x].get('SkillName')) or '') for x in M.MC[803301202]['SkillList'] if x in M.MS}
assert names-{''}=={sk[i]['n'] for i in leader['k']+leader['p']}
F.put('MON',mon)
rep=F.rep
rep('      if (!FG) endTurn(actor);','''      if (!FG) endTurn(actor);
      const recoverName = !FG && actor.kind === "enemy" && !actor.gone && monOf(actor)?.recoverBroken;
      if (recoverName) for (const z of U) if (z.kind === "enemy" && z.mon === recoverName && !z.gone && z.broken) {
        z.broken = false; z.yh = 0; z.cmzUsed = false; z.cmz = null; z.tcur = toughMax(z);
        marks.push({t,uid:z.id,label:"韧性恢复",color:z.color,from:actor.name});
        addLog(`${actor.name}【大梦初醒】使 ${z.name} 的韧性恢复`, false, z.color, z.id);
      }''')
rep('    const hurtEnemy = (en, a, killer) => {','''    const bearer = en => {
      const names = monOf(en)?.shareTo;
      if (!names) return null;
      const live = U.filter(z => z.kind === "enemy" && z !== en && !z.gone && z.ehx > 0 && names.includes(z.mon));
      return live.length === 1 ? live[0] : null;
    };
    // 承伤转移、保底生命的目标不会因为自身生命不足而把弹射余量分给其他人。
    const lethalCap = z => monOf(z)?.hpFloor || bearer(z) ? Infinity : Math.max(0,z.ehc);
    const hurtEnemy = (en, a, killer) => {''')
a=F.s.index('      const swCut = (d, rec, main, killer)')
b=F.s.index('      const one = (rec, f)',a)
part=F.s[a:b]
assert part.count('Math.max(0, z.ehc)')==5
rep(part,part.replace('Math.max(0, z.ehc)','lethalCap(z)').replace('hurtEnemy(z, lethalCap(z) +','hurtEnemy(z, Math.max(0, z.ehc) +').replace('Math.max(0, z0.ehc)','lethalCap(z0)').replace('z.ehx > 0 && z !== z0','z.ehx > 0 && z !== z0 && !monOf(z)?.immuneDmg'))

# 免伤仍能被选中，保留其位置及弹射占用的段数；只去掉分配给该目标的伤害。
rep('return { na: ens.na, ord: ens.map(z => z.id), fz:', '''const immune = ens.filter(z => monOf(z)?.immuneDmg).map(z => z.id);
      return { na: ens.na, immune: immune.length ? immune : undefined, ord: ens.map(z => z.id), fz:''')
rep('      if (en.zcS) return;   // 【重创】','''      const rule = monOf(en);
      if (rule?.immuneDmg) return;
      if (rule?.shareTo) {
        const owner = bearer(en);
        if (owner) { hurtEnemy(owner, a, killer); return; }
      }
      if (rule?.hpFloor) {
        const floor = Math.min(rule.hpFloor, en.ehx);
        a = Math.min(a, Math.max(0, en.ehc - floor));
        if (!(a > 0)) return;
        if (en.ehc - a <= floor && en.ehc > floor)
          marks.push({t,uid:en.id,label:"时来",color:"var(--enemy)",from:"运数莫测"});
      }
      if (en.zcS) return;   // 【重创】''')
rep('    const total = ((mainDmg + rider','    let total = ((mainDmg + rider')
rep('    return { total, reF, reTxt, xr,','''    let targets = nAll + nAdj;
    if (EA?.immune?.length) {
      const blocked = id => EA.immune.includes(id);
      if (tw?.length) {
        const valid = tw.filter(row => !blocked(row[0]));
        const fraction = valid.reduce((s,row) => s+row[1],0);
        if (valid.length !== tw.length) {
          total *= fraction;
          tw = fraction > 0 ? valid.map(([id,w,r])=>[id,w/fraction,num(r)/fraction]) : [];
          targets = Math.min(targets,tw.length);
        }
      } else if (blocked(rec.en || EA.ord[0])) { total = 0; targets = 0; }
    }
    return { total, reF, reTxt, xr,''')
rep('adjN: nAdj, tg: e.tg, targets: nAll + nAdj,','adjN: nAdj, tg: e.tg, targets,')
rep('  function dotDmgOf(r, u) {','''  function dotDmgOf(r, u) {
    if (r?.en && S.units.some(z => z.id === r.en && z.mon === "「所有或一无所有」")) return null;''')
# 仅列举按持有者持续、有明确时长的效果。避开施放者计时的蒙福者、收债人、绝命对峙、幻相及各种结界。
groups={
 1003:'hjt',1005:'e1d',1015:'e2',1105:'tech',1108:'dv',1110:'e4',1111:'ult',1202:'rx',
 1203:'e6',1217:'ult zx',1218:'jw jw0 e6',1222:'cz',1224:'wb wbb',1225:'jx jx2',
 1304:'tech e2',1306:'mys yxp e6',1312:'e2',1321:'bx e4 zl',1405:'e1',1406:'xr e2',
 1414:'e1',1502:'xiong',1505:'xcd',1507:'shd shv',1508:'ultv',8009:'ultcd e2 e4',8010:'ultcd e2 e4'}
timers={}
for cid,keys in groups.items():
    c=F.C[cid]; found=set()
    for e in c['eff']+[z for r in c['eid'] for z in r['eff']]:
        if e['y']=='dbuf' and e.get('bk') in keys.split() and e.get('d') and not e.get('cnt') and not e.get('lse'):
            if e['tg']=='team':continue
            assert e['tg'] in ('skpick','ultpick','allies','others','ehit','enemies','efirst','evt','hsrc'),(cid,e)
            found.add(e['bk'])
            timers.setdefault(str(cid),[]).append([e['n'],e['bk'],e['d']])
            e['cnt']='own'
        if e['y']=='state' and (cid,e['sn']) in [(1202,'赐福'),(1306,'梦游鱼')] and e.get('ts')=='src':
            e.pop('ts')
            before=e['n']
            e['n']=before.replace('按停云的回合','按持有者的回合')
            timers[str(cid)+':st']=timers.get(str(cid)+':st',[])+[[before,e['n'],e['sn'],e['d']]]
    assert found==set(keys.split()),(cid,found)
print('dbuf',sum(len(v) for k,v in timers.items() if not k.endswith(':st')),'state',sum(len(v) for k,v in timers.items() if k.endswith(':st')))
# 梦游鱼和赐福在自己回合内刚获得时，状态和数值都从下一回合才开始扣。
rep('        tg.buffs.push(b); neg1 = 1;', '''        if (b.own && ((+src?.tplId === 1306 && ["mys","yxp","e6"].includes(bk)) ||
            (+src?.tplId === 1202 && ["cf","rx"].includes(bk)))) b.bornTurn = tg.turns;
        tg.buffs.push(b); neg1 = 1;''')
# 101502：只有本次回路连接自身产生的后续战技才能继承层数。其他额外回合和普通回合都从 0 开始。
arch,=[e for e in F.C[1015]['eff'] if e.get('bk')=='hl']
assert '持续至退出【回路连接】状态' in F.SK['101502']['desc']
oldArch=arch['n']
arch['n']='战技：【回路连接】内每次施放战技后，后续战技伤害 +100%（3 魂 108%），最多 2 层（6 魂 3 层）。退出连接时清空。'
rep('why: eff.trigger, xk: eff.xKey, xkE: eff.xkE', '''why: eff.trigger, xk: eff.xKey, xkE: eff.xkE,
            link: tg === src && +tg.tplId === 1015 && !eff.eq && eff.trigger === "aSk" && eff.allyWho === "self" ? num(tg.skChain) : 0''')
rep('if (q.xk) rec.xk = q.xk;', 'if (q.xk) rec.xk = q.xk; if (q.link) rec.link = q.link;')
rep('u.skChain = curRec && curRec.uid === u.id && curRec.extra ? num(u.skChain) + 1 : 1;', '''u.skChain = +u.tplId === 1015 ? (curRec?.uid === u.id ? num(curRec.link) : 0) + 1 :
        curRec && curRec.uid === u.id && curRec.extra ? num(u.skChain) + 1 : 1;''')
rep('      if (eff.type === "dbuf") { doDBuf(eff, src, srcColor, val); return; }','''      if (eff.type === "dbuf" && +src?.tplId === 1015 && !eff.eq && eff.bk === "hl" && eff.trigger === "skill" && eff.target === "self") {
        if (curRec?.uid === src.id && curRec.link) {
          const cap = eff.stE && num(src.eid) >= num(eff.stE[0]) ? num(eff.stE[1]) : num(eff.stack);
          curRec.linkBonus = val * Math.min(cap, curRec.link);
        }
        return;
      }
      if (eff.type === "dbuf") { doDBuf(eff, src, srcColor, val); return; }''')
rep('const reSnap = (rec, a) => { if (!a) return; snapRiders(rec); rec.db = snapOf(a);','''const reSnap = (rec, a) => { if (!a) return; snapRiders(rec); rec.db = snapOf(a);
      if (rec.linkBonus) rec.db.push(["dmg","s",rec.linkBonus]);
     ''')
F.finish('第 218 批，敌人形态与伤害分配','''<li><b>2026-12-22 · tv 356</b> 依据敌人技能、召唤列表及模板数值补充 12 个形态。普通「所有或一无所有」免伤，带【败罚】的骰子最低保留 1 点生命。狮震八方替对应月夜天马承伤，旧梦的回声由对应首领承伤（场上有唯一匹配首领时）。指挥家回合结束恢复已击破回声的韧性。停云赐福、花火梦游鱼及多项限时增减益改按持有者计时，可能改变回能和伤害。Archer 的回路连接从第二发战技起增伤，每次重新进入时清层。旧方案不自动更换模板，普通骰子的伤害统计和相关敌人的生命值、离场时点可能变化。未模拟赌局随机点数、未标明数值的图腾和滋养增益。</li>''','2026-12-22 tv 356（tools/fix356.py）敌人第 32 批，补召唤形态、运数莫测免伤及生命下限、月夜天马伤害转移。')
# 按旧说明、持续时间与分组识别模板，用户调整过周期或另写的效果不碰。
from pathlib import Path
p=Path(F.P)
raw=p.read_bytes()
needle=b'fixTpl(s, TPLFIX356);'
assert raw.count(needle)==1
code='''const timers = TPLFIX356;
    for (const u of s.units || []) {
      if (u.kind !== "ally" || u.sm) continue;
      const id = tidOf(u), defs = timers[id];
      if (!defs) continue;
      for (const e of u.effects || []) {
        if (id === "1015" && e.bk === "hl" && e.note === "OLDARCH") e.note = "NEWARCH";
        if (e.type === "dbuf" && !e.lsEnd && (!e.count || e.count === "src") &&
            defs.some(([n,k,d]) => e.note === n && e.bk === k && +e.duration === d)) e.count = "own";
        if (e.type === "state" && e.stTick === "src") {
          const old = (timers[id+":st"] || []).find(([n,,k,d]) => e.note === n && e.stKey === k && +e.duration === d);
          if (old) { delete e.stTick; e.note = old[1]; }
        }
      }
    }'''
assert b'const TPLFIX356 = {};' in raw
code=code.replace("OLDARCH",oldArch).replace("NEWARCH",arch["n"])
p.write_bytes(raw.replace(b'const TPLFIX356 = {};',('const TPLFIX356 = '+json.dumps(timers,ensure_ascii=False,separators=(',',':'))+';').encode()).replace(needle,code.replace('\n','\r\n' if b'\r\n' in raw else '\n').encode()))
