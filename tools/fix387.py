"""普通反造物主 Monster_W4_IronTombCore_00_Ability.json (5b04217e)
MMonster_W4_IronTombCore_00_Status 的 _BreakCheck 为 0/1/2 时，
ConfigCharacter 中 PassiveSkill02 第 1/2 参数 / 移除减伤。
MonsterSkillConfig 403501010 ParamList [0.5,0.35,1,1.25,1]。
RS 的护盾使用独立逻辑，不能套用这个分支。
"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],387,None)
rep=F.rep
rep('      return z ? dbSnap(z) : dbSnap(EV0);','''      const snapshot=dbSnap(z || EV0);
      if (z && ["反造物主，流溢之恨","被囚禁的秘所思","被操弄的逻各斯"].includes(z.mon)) {
        const bosses=U.filter(x=>x.kind==="enemy" && !x.gone && x.mon==="反造物主，流溢之恨");
        if (bosses.length===1) {
          const n=U.filter(x=>x.kind==="enemy" && !x.gone && x.zcS && (x.mon==="被囚禁的秘所思" || x.mon==="被操弄的逻各斯")).length;
          if (n<2) snapshot.push(["coreDR","",n===0?50:35]);
        }
      }
      return snapshot;''')
rep('m: Object.fromEntries(ens.map(z => [z.id, dbSnap(z)]))','m: Object.fromEntries(ens.map(z => [z.id, edbSnap(z)]))')
rep('    const vulnM = (1 + (num(cfg.vuln)', '    const coreM = 1 - ED("coreDR")/100;\n    const vulnM = (1 + (num(cfg.vuln)')
rep('return dM * rM * vM * (bk ? 1 : 0.9) * xF;', 'return dM * rM * vM * (bk ? 1 : 0.9) * xF * (1-E2("coreDR")/100);')
rep(' * vulnM * toughM',' * vulnM * coreM * toughM',4)
rep(' * c.vulnM * c.toughM',' * c.vulnM * c.coreM * c.toughM',2)
rep('oneHit, dmgM, critM, defM, resM, vulnM, toughM,','oneHit, dmgM, critM, defM, resM, vulnM, coreM, toughM,')
rep('defM, resM, vulnM, dmgM, toughM, stat:', 'defM, resM, vulnM, coreM, dmgM, toughM, stat:')
rep(' * num(r.vulnM, 1) * num(r.toughM, 1)', ' * num(r.vulnM, 1) * num(r.coreM, 1) * num(r.toughM, 1)',2)
rep(' × 易伤 ${fmt(r.vulnM, 3)} × 韧性',' × 易伤 ${fmt(r.vulnM, 3)}${r.coreM<1 ? " × 罪业回环 "+fmt(r.coreM,2) : ""} × 韧性')
F.finish('第 248 批，反造物主三档减伤。','<li><b>2026-12-29 · tv 387</b> 按普通反造物主 PassiveSkill02 和技能 403501010，首领及部件在 0 / 1 / 2 个部件重创时分别减伤 50% / 35% / 0%。按攻击时状态逐目标计算，生命联动不二次减伤。旧配置自动生效，承露天人版不套用此规则。</li>','2026-12-29 tv 387（tools/fix387.py）普通反造物主三档减伤，取出手快照。')
