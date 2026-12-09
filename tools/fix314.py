"""tv 314（2026-12-09）：差异清单第 184 批（只在开了“敌人伤害”时有影响）
- 敌人伤害以前没算敌人增伤和我方抗性。新卡片字段（没有就是旧行为，不用迁移）：
  敌人卡 edmg = 敌人增伤 %（开了敌人伤害时显示在攻击力旁边）；角色卡 ares = 受到伤害时的抗性 %（开了敌人伤害时显示在治疗加成旁边，算进共享面板）。
  敌人技能伤害 dmgTo × (1 + 敌人增伤) × (1 − 目标抗性)；反击（ctrHit）同样。官方数据里敌人没有增伤、角色基础抗性是 0，所以默认都是 0，要按关卡效果 / 遗器自己填。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 314
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('  const PANELF = ["hp", "atk", "def", "hb", "cr", "cd", "dmg", "el", "er", "mult"];', '  const PANELF = ["hp", "atk", "def", "hb", "cr", "cd", "dmg", "el", "er", "mult", "ares"];')
F.rep('  const NUMF = new Set(["tough", "be", "eatk", "ehp",', '  const NUMF = new Set(["tough", "be", "eatk", "edmg", "ares", "ehp",')
F.rep('data-f="hb" style="width:60px"></label></div>` : ""}',
      'data-f="hb" style="width:60px"></label>${S.dg && S.dg.eHit ? `<label for="ars-${u.id}" title="受到敌人伤害时的抗性（官方角色基础抗性 0，行迹 / 遗器 / 关卡效果给的自己填；只在开了“敌人伤害”时用）">抗性 % <input type="number" id="ars-${u.id}" step="1" value="${u.ares ?? ""}" placeholder="0" data-u="${i}" data-f="ares" style="width:56px"></label>` : ""}</div>` : ""}')
F.rep('<label for="eh-${u.id}" title="敌人生命值（官方：1 级生命值 × 等级成长；深渊等关卡另有加成，可以自己改；清空 = 用官方的）">',
      '${S.dg && S.dg.eHit ? `<label for="edm-${u.id}" title="敌人增伤 %（官方数据里敌人没有；关卡效果 / 敌人自己的增伤自己填；只在开了“敌人伤害”时用）">增伤 % <input type="number" id="edm-${u.id}" step="1" value="${u.edmg ?? ""}" placeholder="0" data-u="${i}" data-f="edmg" style="width:56px"></label>` : ""}\n          <label for="eh-${u.id}" title="敌人生命值（官方：1 级生命值 × 等级成长；深渊等关卡另有加成，可以自己改；清空 = 用官方的）">')
F.rep('(sk.sh ? Math.max(1, tgs.length) : 1) * allyDefM(tg, actor);', '(sk.sh ? Math.max(1, tgs.length) : 1) * allyDefM(tg, actor) * eDmgM(actor, tg);')
F.rep('    const allyDefM = (tg, en) => {', '    const eDmgM = (en, tg) => Math.max(0, 1 + num(en && en.edmg) / 100) * Math.max(0, 1 - num(tg && tg.ares) / 100);   // 敌人增伤 × 我方抗性（卡片手填，tv 314）\n    const allyDefM = (tg, en) => {')
F.rep('allyDefM(who, en) : 0 }, en, en.color))', 'allyDefM(who, en) * eDmgM(en, who) : 0 }, en, en.color))')
log = """<li><b>2026-12-09（差异清单第 184 批）：tv 314（tools/fix314.py）</b>。开了“敌人伤害”时，敌人卡多一个“增伤 %”、角色卡多一个“抗性 %”（官方数据里敌人没有增伤、角色基础抗性是 0，所以默认 0，关卡效果 / 遗器给的自己填），敌人技能伤害 × (1 + 增伤) × (1 − 抗性)。<b>对已有配置</b>：不填就不变。</li>"""
record = "2026-12-09（差异清单第 184 批）：tv 314（tools/fix314.py）。敌人卡 edmg、角色卡 ares。"
F.finish('差异清单第 184 批（敌人增伤 / 我方抗性）', log, record)
print('done', TV)
