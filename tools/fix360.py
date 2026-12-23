"""tv 360。python -B tools/fix360.py index.html ../data"""
import sys,json
from pathlib import Path
from fixlib import Fix

F=Fix(sys.argv[1],360,sys.argv[2])
rep=F.rep
notes={}
def rename(e,n):
    assert e['n']!=n
    notes[e['n']]=n
    e['n']=n

# Avatar_Lynx_00_SkillMazeInLevel 的 PointB3 与 Skill02/03 共用延长参数。
e=F.eff(1110,'秘技巧克力能量棒')
assert e['ho']==2
e['ho']=3
rename(e,e['n'].replace('持续 2 回合','持续 3 回合（含行迹极境求生 +1）'))
# Sampo 的 Modifier_Poison_DamagePercentage 是基础值加 _Rank06_DamagePercentageAdd。
for e in F.C[1108]['eff']:
    if e.get('v6')==[59.8,65.78]:
        e['v6']=72.2
        rename(e,e['n'].replace('6 魂时 59.8%，5 魂 65.78%', '6 魂时加 15 个百分点，每层 72.2%'))
# Topaz Skill02_Phase02 与 BE_UltraAttackDamage 都有 PointB3 回能和 UltraEnhance 扣层。
for i,n in [(16,'行迹技术性调整：强化期间战技让账账攻击后恢复 10 点能量'),(17,'终结技：战技让账账攻击时扣 1 次【涨幅惊人！】')]:
    e=F.C[1112]['eff'][i]
    assert e.pop('off')==1 and e['t']=='atk' and e['aw']=='self'
    rename(e,n)
# Mydeimos Revive：两条分支都先 HealByTargetMaxHP，随后才可能移除 Transfer。
e=F.eff(1404,'按退出【血仇】后的生命上限')
assert e.pop('hpm')==66.6667
rename(e,e['n'].replace('按退出【血仇】后的生命上限：×2/3','先按【血仇】中的生命上限治疗，再退出'))
rep('teamFire("fatal", tg, (e, u) => { const dead =', '''teamFire("fatal", tg, (e, u) => {
        if (u === tg && +u.tplId === 1404 && e.type === "heal" && !e.eq && e.needSt === "!水与泥土" && !hasSt(u,"血仇")) return false;
        const dead =''')
assert len(notes)==7
r,=[r for r in F.XR['1112'] if r['k']=='zf']
r['on']=['s','f']
rep('    const reSnap = (rec, a) =>', '''    const numbySkill = (u, act, db) => {
      if (+u.tplId !== 1112 || !(u.cnt > 0) || !["skill","fskill"].includes(act)) return db;
      const pig = U.find(x => x.sm?.key === "numby" && x.sm.owner === u.id && !x.gone);
      if (pig) for (const b of pig.buffs) if (b.key === u.id+":zf:dcd" || b.key === u.id+":zfx:drx")
        db.push([b.st,b.sc,dbV(b)]);
      return db;
    };
    const reSnap = (rec, a) =>''')
rep('snapRiders(rec); rec.db = snapOf(a);\n      if (rec.linkBonus)', 'snapRiders(rec); rec.db = numbySkill(a, rec.act, snapOf(a));\n      if (rec.linkBonus)')
rep('sup: k === "skill" ? "s" : "b", db: dbSnap(u)', 'sup: k === "skill" ? "s" : "b", db: numbySkill(u, k, dbSnap(u))')
anchor='      if (before > 1e-9 && u.cnt <= 1e-9 && cntDepth <= 3) {'
rep(anchor,anchor+'''
        if (+u.tplId === 1112) for (const z of U) if (z.sm?.owner === u.id && z.sm.key === "numby")
          z.buffs = z.buffs.filter(b => b.key !== u.id+":zf:dcd" && b.key !== u.id+":zfx:drx");''')
# 秘技的一次性回能标记由战技和账账共用，E2 仍只在账账独立行动后触发。
rep('          if (!okWho(e, u, who) || (filt && !filt(e, u))) continue;', '''          const numbyFirst = key === "atk" && u === who && +u.tplId === 1112 && e.first && e.allyWho === "sm" &&
            e.type === "energy" && !e.eq && /^秘技明补/.test(e.note || "") && !fuaAs && ["skill","fskill"].includes(who.lastAct);
          if ((!numbyFirst && !okWho(e, u, who)) || (filt && !filt(e, u))) continue;''')
# Hook Skill02/21：先检查 STAT_DOT_Burn，再施加本次战技的灼烧。
rep('    const onAction = (u, type) => {','''    const hookBurn = new Map();
    const actionEffect = (e, u, k) => {
      if (+u.tplId !== 1109 || k !== "skill" || !isAtk(u,k) || e.type !== "dot" || e.bk !== "zs" || e.dk !== "灼烧")
        return apply(e,u,u.color);
      const target = mainEn();
      const pending = hookBurn.get(u) || [];
      pending.push({e,target});
      hookBurn.set(u,pending);
    };
    const onAction = (u, type) => {''')
rep('for (const e of L) apply(e, u, u.color); }   // 同一时机里 pri','for (const e of L) actionEffect(e, u, k); }   // 同一时机里 pri')
rep('        for (const e of fx(u, k)) apply(e, u, u.color);\n        u.acting = was;', '        for (const e of fx(u, k)) actionEffect(e,u,k);\n        u.acting = was;')
anchor='teamFire("atk", who, fromFua ? e => !e.nf : null);'
rep(anchor,anchor+'''
      if (!fromFua && hookBurn.has(who) && (act === "skill" || act === "fskill")) {
        const pending = hookBurn.get(who);
        hookBurn.delete(who);
        for (const {e,target} of pending) if (!target?.gone)
          apply(target && e.target === "efirst" ? {...e,target:target.id} : e, who, who.color);
      }
     ''')
F.finish('第 222 批，万敌、玲可、桑博、虎克与托帕',
 '<li><b>2026-12-23 · tv 360</b> 万敌只在血仇期间自救，先治疗再退出。按技能配置修正玲可秘技持续时间、桑博六魂说明、虎克战技先判灼烧再挂灼烧。托帕战技享受账账强化，首次攻击可触发秘技，新模板开启技术性调整回能和扣次数。旧配置保留开关。</li>',
 '2026-12-23 tv 360（tools/fix360.py）万敌、玲可、桑博、虎克、托帕。')
p=Path(sys.argv[1])
raw=p.read_bytes()
needle=b'fixTpl(s, TPLFIX360);'
assert raw.count(needle)==1
code='''const notes = %s;
    for (const u of s.units || []) if ([1108,1110,1112,1404].includes(+u.tplId))
      for (const e of u.effects || []) if (!e.eq && Object.hasOwn(notes,e.note)) {
        if (+u.tplId === 1404 && e.hpm === 66.6667) delete e.hpm;
        if (+u.tplId === 1110 && e.hot === 2) e.hot = 3;
        if (+u.tplId === 1108 && e.v6?.[0] === 59.8 && e.v6[1] === 65.78) e.v6 = 72.2;
        e.note = notes[e.note];
      }''' % json.dumps(notes,ensure_ascii=False,separators=(',',':'))
p.write_bytes(raw.replace(needle,code.replace('\n','\r\n' if b'\r\n' in raw else '\n').encode()))
