"""tv 313（2026-12-09）：差异清单第 183 批（另修 tv 312：condX 的 settleDmg 在进战时还没定义会报错，加 try）
- 希儿【强化版】E6【乱蝶】“处于【乱蝶】状态下的敌人被任意单位消灭时也会触发希儿的天赋”：E6 加敌方状态【乱蝶】（终结技 tg ehit，持续 3 回合），
  并把天赋的 3 条 kill 效果（额外回合、增幅、割裂）复制一份：ew others（别人消灭的）+ 新条件 kls → e.killSt（被消灭的敌人身上有这个状态）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 313
F = Fix(sys.argv[1], TV, sys.argv[2])
E6 = F.eid(1102, 6)['eff']
E6.append({"y": "state", "t": "ult", "tg": "ehit", "sn": "乱蝶", "v": 1, "d": 3, "n": "E6：终结技使目标陷入【乱蝶】，持续 3 回合"})
for e in F.C[1102]['eff']:
    if e['t'] == 'kill' and e.get('kac'):
        c = dict(e); c.pop('kac', None); c['ew'] = 'others'; c['kls'] = '乱蝶'; c['n'] = 'E6：处于【乱蝶】的敌人被其他人消灭时同样触发 — ' + e['n']
        E6.append(c)
assert len(E6) == 4, len(E6)
F.touch(1102)
F.rep('if (!eHpOn) return false; settleDmg(); if', 'if (!eHpOn) return false; try { settleDmg(); } catch (er) { /* 开局还没到 settleDmg 定义处（进战时的效果），tv 313 修 */ } if')
F.rep('      if (x.kd) e.killDot = x.kd;', '      if (x.kd) e.killDot = x.kd;\n      if (x.kls) e.killSt = x.kls;   // 只算身上有这个状态的敌人被消灭（希儿 E6【乱蝶】，tv 313）')
F.rep('          if (kind === "kill" && e.killDot && ', '          if (kind === "kill" && e.killSt && !(killEn && hasSt(killEn, String(e.killSt)))) continue;\n          if (kind === "kill" && e.killDot && ')
log = """<li><b>2026-12-09（差异清单第 183 批）：tv 313（tools/fix313.py）</b>。希儿 E6【乱蝶】：终结技给目标挂【乱蝶】（3 回合），处于【乱蝶】的敌人被其他人消灭时也触发希儿的天赋（额外回合、增幅、割裂）。只在开了“我方伤害扣敌人生命值”时有敌人被消灭。<b>对已有配置</b>：希儿 6 魂、开了敌人掉血的方案可能多出额外回合。</li>"""
record = "2026-12-09（差异清单第 183 批）：tv 313（tools/fix313.py）。希儿 E6 乱蝶状态 + kls 天赋。"
F.finish('差异清单第 183 批（希儿 E6 乱蝶）', log, record)
print('done', TV)
