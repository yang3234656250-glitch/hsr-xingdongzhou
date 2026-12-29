"""Monster_W2_Xuanlu_02_Ability Skill03 和 SkillP03 均用 Skill03 参数1。
MonsterSkillConfig 202208003 为 2.5，202208103 / 203 为 1.5。"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],389,None)
rep=F.rep
for who,key in [('actor','skI'),('en','c.k')]:
    rep(f'eHitOn ? ((monOf({who}) || {{}}).x || {{}})[{key}] : null',f'enemyHitRatio({who},{key})')
rep('    const bloomActive = boss =>', '''    const enemyHitRatio = (en,key) => {
      if (!eHitOn) return null;
      // 普通、完整玄鹿共用枝梢卡。仅明确归属时覆盖折叶，不改共享倍率表。
      if (+key===1139 && en.mon==="缃叶之杪" && leafOwner(en)?.mon==="丰饶玄鹿") return [2.5,2.5,1];
      return ((monOf(en) || {}).x || {})[key];
    };
    const bloomActive = boss =>''')
F.finish('第 250 批，折叶主动与反击倍率。','<li><b>2026-12-29 · tv 389</b> 开启我方掉血时，普通丰饶玄鹿的缃叶之杪主动折叶与复还反击均按攻击力 250% 计算。完整、幻象、不老仙和归属不明的枝梢保留 150%。无需修改存档。</li>','2026-12-29 tv 389（tools/fix389.py）对照 202208003 / 103 / 203，区分普通玄鹿折叶倍率。')
