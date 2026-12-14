"""tv 345（2026-12-14，差异清单第 207 批，用户定：弹射打到几个不同敌人按敌人数算）
- 艾丝妲天赋“每击中 1 名不同的敌方目标获得 1 层蓄能”（含火弱点额外 1 层）：战技是弹射（主目标 1 次 + 4 次随机单体，E1 再 1 次），以前按 TGH 只算主目标 = 每次战技 +1 层。
  新 perHit 字段 phb（DB phb = [动作键, 段数, 魂数, 该魂起段数]）：这次是这个动作时，击中的不同敌人数 = min(在场敌人数, 段数)；
  火弱点那条按 ENo() 前这么多个（主目标、相邻、其余）里有火弱点的数。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 345
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1009]
E = [e for e in c['eff'] if e.get('ph') and e.get('bk') == 'xn']; assert len(E) == 2
for e in E: e['phb'] = ['s', 5, 1, 6]
E[0]['n'] = '天赋：每击中 1 名不同的敌人获得 1 层蓄能，每层我方全体攻击力 +14%，最多 5 层（战技弹射 5 段、1 魂 6 段，按打到 min(在场敌人数, 段数) 个不同敌人算）'
E[1]['n'] = '天赋：每个受到攻击的敌人有火属性弱点时额外获得 1 层蓄能（战技弹射按打到 min(在场敌人数, 段数) 个敌人算）'
F.touch(1009)
F.rep('if (x.ph) e.perHit = true; if (x.phw) e.phW = x.phw;', 'if (x.ph) e.perHit = true; if (x.phw) e.phW = x.phw; if (x.phb) e.phB = x.phb;')
F.rep('''        let n = hitN(evTarget && evTarget.kind === "ally" ? evTarget : src);
        if (eff.phW) { n = hitEns().filter(''',
'''        let n = hitN(evTarget && evTarget.kind === "ally" ? evTarget : src), phE = null;
        if (Array.isArray(eff.phB)) { const a = evTarget && evTarget.kind === "ally" ? evTarget : src, o = a ? ownerOf(a) || a : null, k = { basic: "b", ebasic: "b2", skill: "s", fskill: "s", ult: "u", fua: "f" }[a && a.lastAct];   // 弹射打到几个不同敌人：按 min(在场敌人数, 段数) 算（用户定，tv 345）
          if (k && k === eff.phB[0] && o) { const hN = num(o.eid) >= num(eff.phB[2]) && num(eff.phB[2]) > 0 ? num(eff.phB[3]) : num(eff.phB[1]); phE = ENo().slice(0, Math.max(1, hN)); n = phE.length || 1; } }
        if (eff.phW) { n = (phE || hitEns()).filter(''')
log = """<li><b>2026-12-14（差异清单第 207 批）：tv 345（tools/fix345.py）</b>。<b>艾丝妲天赋</b>“每击中 1 名不同的敌人获得 1 层蓄能”：战技是弹射（主目标 1 次 + 4 次随机单体，1 魂再 1 次），以前只算主目标、每次战技 +1 层。按用户定的规则，弹射打到的不同敌人数 = min(在场敌人数, 段数)（5 段，1 魂 6 段；实际随机可能打重复，这是按都打到算）；火属性弱点的额外层数也按这几个敌人里有火弱点的算。<b>对已有配置</b>：多个敌人时艾丝妲蓄能涨得更快，全队攻击力增益更高，4 魂的回能效率也更容易拿到；艾丝妲卡重建天赋效果。</li>"""
record = "2026-12-14（差异清单第 207 批）：tv 345（tools/fix345.py）。perHit phb。"
F.finish('差异清单第 207 批（艾丝妲弹射蓄能）', log, record)
print('done', TV)
