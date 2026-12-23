"""tv 359。python -B tools/fix359.py index.html ../data ../mondata
对照 Config/ConfigAbility/Monster 同名技能的操作类型和 MonsterSkillConfig 参数。
"""
import sys
from fixlib import Fix
from monlib import Mon
F=Fix(sys.argv[1],359,sys.argv[2])
M=Mon(sys.argv[3])
mon=F.grab('MON')
sk=mon['sk']
rep=F.rep
def param(i,sid,n=0):
    x=M.MS[sid]
    assert M.T(x['SkillName'])==sk[i]['n'],(i,sid)
    return x['ParamList'][n]['Value']
# W1_Mecha01_03 ModifyTeamBoostPoint，SW_Boss_01_Ability_IF 死亡插入技。
for i,sid,sign in [(1155,300202102,-1),(1415,300202102,-1),(1183,300202401,1),(1184,300202402,-1),(1414,300202101,1)]:
    sk[i]['bp']=sign*param(i,sid)
sk[1472]['kbp']=param(1472,802202105)
# W3_TV_00/02 的 AddMaxSPRatio 受充能影响，FixedAddMaxSPRatio / FixedAddValue 为固定变化。
for i,sid in [(974,300201001),(1085,300201401),(991,300201501),(1145,300201101)]:
    sk[i]['giveER']=param(i,sid)
for i,sid in [(975,300201002),(1086,300201402)]:
    sk[i]['fixedRatio']=-param(i,sid,1)
for i,sid in [(992,300201502),(1146,300201102)]:
    sk[i]['fixedE']=-param(i,sid,1)
# W3_Death_00 Skill06 FixedAddMaxSPRatio=1。W3_Aventurine_00 Skill03 两个攻击倍率对应不同的固定扣能。
for i in [381,407]:
    assert sk[i]['n']=='步入良夜'
    sk[i]['fixedRatio']=1
for o in mon['m']:
    if 202 in o.get('k',[]):
        sid={2.5:803401003,2:803401103}[o['x']['202'][0]]
        o['fixedE']={'202':-param(202,sid,1)}
# W3_Clock_02 Skill02/03，AddNormalizedValue 分别作用于 AllDarkTeam / AllLightTeam。
for i,sid in [(1070,300204401),(1071,300204402),(1150,300204101),(1151,300204102)]:
    sk[i]['advanceSide']='ally' if i in (1070,1150) else 'enemy'
    sk[i]['advanceRatio']=param(i,sid)
# W3_AventurinePart_00_IF 两种 DeathRattle 均为强制虚数削韧和 LoseHPByRatio(MaxHP,Floor=1)。
for i,sid in [(953,803203402),(1480,803203301)]:
    sk[i]['bet']=[param(i,sid),param(i,sid,1)]
# XP_Elite01_02_LocalLegend Skill05 TrueDamage，目标 MaxHP。
sk[861]['trueHp']=param(861,403301105)
F.put('MON',mon)

anchor='    const killEnemy = (en, killer) => {'
rep(anchor,'''    const settleBet = (en, k) => {
      const bosses = U.filter(z => z.kind === "enemy" && !z.gone && z.mon === "孤注一掷的掷骰者");
      if (bosses.length !== 1) return;
      const boss = bosses[0], mx = toughMax(boss);
      let cut = 0;
      if (brkOn && mx > 0 && !boss.broken) {
        const before = boss.tcur ?? mx;
        cut = Math.min(before, k.bet[0]);
        boss.tcur = before - cut;
        if (boss.tcur <= 1e-9) doBreak(boss, boss, "虚", mx);
      }
      const loss = Math.max(0, Math.min(boss.ehc - 1, boss.ehx * k.bet[1])) || 0;
      if (loss > 0) {
        const before = boss.ehc;
        boss.ehc -= loss;
        if (before > boss.ehx / 2 && boss.ehc <= boss.ehx / 2) fireEv("ehp50", boss);
      }
      addLog(`${en.name}【${k.n}】：${boss.name} 削韧 ${fmt(cut / 3, 1)} 点，损失 ${fmt(loss, 1)} 生命值`, false, "var(--enemy)");
    };
''' + anchor)
rep('if (k && num(k.kbp)) { const s0 = sp;', 'if (k?.bet) settleBet(en, k); if (k && num(k.kbp)) { const s0 = sp;')
# 施加者和承受者都是掷骰者，保留禁锢和行动延后，不虚构我方击破伤害。
rep('      dotRecs.push(r);\n      let extra = "";','      if (o !== en) dotRecs.push(r);\n      let extra = "";')
rep('行动延后 25%${extra}`, false, o.color); log[log.length - 1].dd = [r];','行动延后 25%${extra}`, false, o.color); if (o !== en) log[log.length - 1].dd = [r];')
anchor='    const takeHit = (tg, d, src) => {'
rep(anchor,'''    const enemyResources = (actor, sk, skI, pool, main) => {
      const fixed = sk.fixedE ?? monOf(actor)?.fixedE?.[skI];
      if (sk.giveER || sk.fixedRatio || fixed) {
        const targets = sk.giveER ? (main ? [main] : []) : pool;
        const changes = [];
        for (const z of targets) {
          if (z.gone || !hasEnergy(z) || noStdE(z)) continue;
          const before = z.e;
          curWhy = actor.name + "【" + sk.n + "】";
          addEnergy(z, fixed ?? (eTop(z) * (sk.giveER || sk.fixedRatio)), !!sk.giveER);
          changes.push(`${z.name} ${fmt(before,1)} → ${fmt(z.e,1)}`);
        }
        if (changes.length) addLog(`${actor.name}【${sk.n}】：能量 ${changes.join("、")}`, false, "var(--enemy)");
        else if (sk.giveER && !main) addLog(`${actor.name}【${sk.n}】：未指定单体目标，未回能`, false, "var(--enemy)");
      }
      if (sk.advanceSide) {
        const targets = U.filter(z => z.kind === sk.advanceSide && !z.gone && !z.noAct && !z.paused && !z.domP && !z.stP && (!z.sm || z.sm.mem));
        for (const z of targets) if (z !== actor) pull(z, sk.advanceRatio * 10000);
        addLog(`${actor.name}【${sk.n}】：${sk.advanceSide === "ally" ? "我方" : "敌方"}行动提前 ${sk.advanceRatio * 100}%`, false, "var(--enemy)");
      }
    };
    const takeHit = (tg, d, src, isTrue) => {''')
rep('      { const dn = tg.kind === "ally" && !tg.sm ? tx(tg).drNot', '      if (!isTrue) { const dn = tg.kind === "ally" && !tg.sm ? tx(tg).drNot')
rep('      d *= drOf(tg, src) *', '      if (!isTrue) d *= drOf(tg, src) *')
rep('takeHit(tg, num(eff.dmg), src);','takeHit(tg, num(eff.dmg), src, eff.trueHp);')
rep('const dmgTo = tg => !xr || !(eA > 0) ? 0 :','const dmgTo = tg => sk.trueHp && eHitOn ? num(hpNow(tg)) * sk.trueHp : !xr || !(eA > 0) ? 0 :')
rep('value: num(sk.sp), dmg: dmgTo(tg) }','value: num(sk.sp), dmg: dmgTo(tg), trueHp: sk.trueHp }',2)
rep('          if (num(sk.bp)) { const s0 = sp;', '''          enemyResources(actor, sk, skI, pool, main);
          if (sk.advanceSide === "enemy" && !FG) rec.selfAdvance = sk.advanceRatio;
          if (num(sk.bp)) { const s0 = sp;''')
rep('      resetOrder(actor);\n','      resetOrder(actor);\n      if (rec.selfAdvance && !actor.gone) pull(actor, rec.selfAdvance * 10000);\n')
rep("sp + num(sk.bp))); addLog", "sp + num(sk.bp))); rec.sp = sp; addLog")
F.finish('第 221 批，敌人回能、扣能、战技点、行动提前、骰子和真实伤害',
    '<li><b>2026-12-23 · tv 359</b> 按敌人技能配置补上电视机、斯科特、蕉研组、砂金和步入良夜的能量、战技点或行动提前。补上次蛰虫滋补与两种投注，浑流奔涌按目标生命上限计算真实伤害。旧配置沿用出招表和开关，相关敌人可改变行动顺序、开大时间和生存结果。</li>',
    '2026-12-23 tv 359（tools/fix359.py，敌人第 33 批）技能参数及事件结算。')
