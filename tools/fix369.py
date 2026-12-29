"""python -B tools/fix369.py index.html （从 tv 368 生成 tv 369）"""
import sys
from fixlib import Fix
F=Fix(sys.argv[1],369,None)
rep=F.rep
rep('    const doDBuf = (eff, src, srcColor, v) => {','''    // 仅限已核对的在场效果。不能按持续时间 0 推断，单次施加的永久减益也可能是 0。
    const fieldKeys = {
      1222: ["e1", "e6"], 1321: ["e2"], 1406: ["trv"], 1407: ["realm"],
      1415: ["e6def"], 1504: ["se", "e1", "e1b", "e6"], 1512: ["bandv"]
    };
    const fieldEffect = (src, eff, bk) => src?.kind === "ally" && eff.target === "enemies" && (
      bk.startsWith("st:") || fieldKeys[src.tplId]?.includes(bk) ||
      (eff.eq === "lc" && +src.lc === 23047 && bk === "hm"));
    const doDBuf = (eff, src, srcColor, v) => {''')
rep('        if (eff.srcS) b.converted = true;', '''        if (tg.kind === "enemy" && ((dur === 0 && fieldEffect(src, eff, bk)) ||
            (linked === "结界" && b.untilState && eff.target === "enemies"))) {
          b.fieldAura = true;
          b.alv = 1;
        }
        if (eff.srcS) b.converted = true;''')
rep('    const endBar = (en, killer) => {','''    // enemies 在施加时已覆盖候场卡。保留有效的全场项，不重放开战或召唤事件。
    const keepField = b => (b.fieldAura || b.sparkAura) && !byId[b.src]?.gone;
    const resetEnemyEffects = en => {
      en.buffs = en.buffs.filter(keepField);
      en.dots = []; en.wk = []; en.st = {}; en.frozen = false;
      delete en.gepFreeze; en.cmz = null; en.cmzUsed = false; en.yh = 0;
    };
    const endBar = (en, killer) => {''')
rep('en.buffs = []; en.dots = []; en.wk = []; en.st = {}; en.frozen = false; delete en.gepFreeze; en.cmz = null; en.cmzUsed = false; en.yh = 0;', 'resetEnemyEffects(en);',3)
rep('nd = (en.buffs || []).length + (en.dots || []).length', 'nd = (en.buffs || []).filter(b => !keepField(b)).length + (en.dots || []).length')
rep('敌人身上的减益全部清除，共 ${nd} 项','清除目标自身效果共 ${nd} 项，在场光环保留')
F.finish('第 230 批，敌人登场和转阶段保留有效全场效果',
'<li><b>2026-12-29 · tv 369</b> 按技能的在场条件，敌人被召唤、重新登场或转阶段后仍受赛飞儿、不死途、大丽花、灵砂等全场效果和有效结界影响。单体减益与持续伤害仍清空。无需重填配置，伤害和消灭时点可能变化。</li>',
'2026-12-29 tv 369（tools/fix369.py）在场减益、结界、召唤物和光锥海洋为何而歌在敌人重置时的结算。')
