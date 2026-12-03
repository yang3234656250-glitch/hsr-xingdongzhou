"""tv 263（2026-12-03）：差异清单第 137 批
千冶•刃行迹千锻魂“结界持续期间……受到攻击后使对应目标陷入【煞火缠身】状态”：以前没做（hit 触发拿不到攻击者）。
tv 237 起有目标 hsrc（受到攻击时的攻击者）：加两条 t hit ns 无量忿怒 tg hsrc 的【煞火缠身】（防御 −30% / 受到伤害 +50%，3 魂 32% / 54%，2 回合，和天赋同组刷新）。
doDBuf 的敌方目标列表加 hsrc（以前会当成敌方全体）。

用法：python3 tools/fix263.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 263
F = Fix(sys.argv[1], TV, sys.argv[2])
assert any(t[0] == '千锻魂' and '受到攻击后使对应目标陷入【煞火缠身】状态' in t[1] for t in json.loads(F._m('TRACE').group(1))['1507']['m'])
c = F.C[1507]; L = c['eff']
src = [e for e in L if e['y'] == 'dbuf' and e['t'] == 'atk' and e.get('bk') in ('shd', 'shv')]
assert len(src) == 2
cnt = [e for e in L if e['y'] == 'count' and e['t'] == 'hit'][0]
N = {'shd': '行迹千锻魂：结界持续期间受到攻击后，攻击她的敌人陷入【煞火缠身】（防御力 −30%，3 魂 32%，持续 2 回合）',
     'shv': '行迹千锻魂：结界持续期间受到攻击后，攻击她的敌人陷入【煞火缠身】（受到的伤害 +50%，3 魂 54%，持续 2 回合）'}
new = []
for e in src:
    x = dict(e); x.pop('aw', None); x['t'] = 'hit'; x['tg'] = 'hsrc'; x['n'] = N[e['bk']]; new.append(x)
i = L.index(cnt) + 1; L[i:i] = new
F.touch(1507); F.FIX['1507']['add'] += [N['shd'], N['shv']]
F.rep('(eff.target === "enemies" || !["efirst", "eadj", "ehit", "evt", "erest"].includes(eff.target)', '(eff.target === "enemies" || !["efirst", "eadj", "ehit", "evt", "erest", "hsrc"].includes(eff.target)')
log = """<li><b>2026-12-03（差异清单第 137 批）：tv 263（tools/fix263.py）</b>。千冶•刃行迹千锻魂“受到攻击后使对应目标陷入【煞火缠身】”：结界中被敌人攻击后，给攻击她的敌人刷新【煞火缠身】（防御 −30% / 受到伤害 +50%，2 回合）。<b>对已有配置</b>：开了敌人攻击时【煞火缠身】覆盖更久。</li>"""
record = """2026-12-03（差异清单第 137 批）：tv 263（tools/fix263.py）。千冶•刃千锻魂煞火缠身（hit + hsrc）。"""
F.finish('差异清单第 137 批（千冶•刃千锻魂）', log, record)
print('done tv', TV)
