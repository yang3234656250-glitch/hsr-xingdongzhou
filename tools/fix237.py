"""tv 237（2026-12-03）：差异清单第 111 批
克拉拉天赋（110704）“攻击克拉拉的敌方目标会被史瓦罗标上【反击标记】”、战技（110702）“对所有被史瓦罗标上【反击标记】的敌方目标额外造成伤害……战技施放后所有【反击标记】失效”、E1“施放战技后，不会清除【反击标记】”：
以前 XR mk 按敌人都有标记。新目标 hsrc（受到攻击时的攻击者，敌人；apply 的 hit 在 fireEv 前记 hitSrc）；
克拉拉受到攻击时给攻击者挂状态【反击标记】（d 0），施放战技后清掉（xe 1：1 魂起不清）；XR mk 的 cnt 新值 "st:状态名" = 这次行动时身上有这个状态的敌人数（rec.eAll.st）。

用法：python3 tools/fix237.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 237
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert R['110701']['desc'] == '施放战技后，不会清除敌方目标的【反击标记】。'
c = F.C[1107]; L = c['eff']
NA = '天赋：攻击克拉拉的敌人被史瓦罗标上【反击标记】'
NB = '战技：施放后所有【反击标记】失效（1 魂起不清除）'
L.insert(0, {'y': 'state', 't': 'hit', 'tg': 'hsrc', 'sn': '反击标记', 'v': 1, 'd': 0, 'n': NA})
L.append({'y': 'state', 't': 'ally', 'aw': 'self', 'aa': ['skill'], 'tg': 'enemies', 'sn': '反击标记', 'v': 0, 'xe': 1, 'n': NB})
F.touch(1107); F.FIX['1107']['add'] += [NA, NB]
mk = [r for r in F.XR['1107'] if r['k'] == 'mk'][0]; assert mk['cnt'] == 'N'
mk['cnt'] = 'st:反击标记'; mk['n'] = '战技：对每个带【反击标记】的敌人额外造成一次战技倍率的伤害（按这次施放时身上有【反击标记】的敌人数）'
F.rep('        if (eff.type === "break" || eff.type === "kill" || eff.type === "hit") { fireEv(eff.type, tg);',
      '        if (eff.type === "break" || eff.type === "kill" || eff.type === "hit") { if (eff.type === "hit") hitSrc = src; fireEv(eff.type, tg);')
F.rep('      if (target === "lowhpc") {', '      if (target === "hsrc") return hitSrc && hitSrc.kind === "enemy" && !hitSrc.gone ? [hitSrc] : [];   // 受到攻击时的攻击者（克拉拉【反击标记】，tv 237）\n      if (target === "lowhpc") {')
F.rep('    const eAtkOf = en => {', '    let hitSrc = null;   // 最近一次“受到攻击”的攻击者（目标 hsrc，tv 237）\n    const eAtkOf = en => {')
F.rep('r.cnt === "N" ? enemyCount() :', 'r.cnt === "N" ? enemyCount() : typeof r.cnt === "string" && r.cnt.startsWith("st:") ? (A9 => A9 && A9.st ? A9.ord.filter(id => (A9.st[id] || []).includes(r.cnt.slice(3))).length : 0)(rec && rec.eAll) :')
F.rep('.concat([["lowhp", "生命值百分比最低的我方目标"],', '.concat([["hsrc", "攻击我的敌人（受到攻击时）"], ["lowhp", "生命值百分比最低的我方目标"],')
log = """<li><b>2026-12-03（差异清单第 111 批）：tv 237（tools/fix237.py）</b>。克拉拉【反击标记】建模：攻击克拉拉的敌人被标上【反击标记】，战技对带标记的敌人额外造成伤害（按施放时实际带标记的敌人数，以前按所有敌人都有），施放战技后标记失效（1 魂起不清除）。新目标“攻击我的敌人”。<b>对已有配置</b>：只影响伤害显示；敌人没打过克拉拉时战技没有这段额外伤害。</li>"""
record = """2026-12-03（差异清单第 111 批）：tv 237（tools/fix237.py）。目标 hsrc；XR cnt st:；克拉拉反击标记。"""
F.finish('差异清单第 111 批（克拉拉反击标记）', log, record)
print('done tv', TV)
