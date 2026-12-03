"""tv 257（2026-12-03）：差异清单第 131 批
知更鸟•晴歌“根据「晴空乐手」成员数量使敌方全体受到的伤害提高 8% / 12% / 16%”：以前只有全员（3 人）的 16%。
贝茜在场、乐手还没全员登台（si out）时：施放战技召唤贝茜后 8%，气氛值 ≥6（啾米登场）12%；全员登台 16%（原有）；退出 Fever 清掉（原有）。
数值按原有 16%（3 魂 17.6%）的比例：8%（8.8%）、12%（13.2%）。

用法：python3 tools/fix257.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 257
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1512]; L = c['eff']
v16 = [e for e in L if e['y'] == 'dbuf' and e.get('bk') == 'bandv' and e['t'] == 'smOn'][0]
assert v16['v'] == 16 and v16['lv'] == [3, 17.6]
N1 = '忆灵天赋：贝茜在场（1 人）时敌方全体受到的伤害 +8%（3 魂 8.8%）'
N2 = '忆灵天赋：气氛值 ≥6、啾米登场（2 人）时敌方全体受到的伤害 +12%（3 魂 13.2%）'
N3 = '忆灵天赋：召唤贝茜时气氛值已 ≥6（2 人），受到的伤害 +12%'
base = {'y': 'dbuf', 'tg': 'enemies', 'm': 'vuln', 'd': 0, 'bk': 'bandv', 'si': 'out'}
i = L.index(v16)
L[i:i] = [dict(base, t='skill', v=8, lv=[3, 8.8], n=N1),
          dict(base, t='skill', v=12, lv=[3, 13.2], nc=6, n=N3),
          dict(base, t='cntUp', v=12, lv=[3, 13.2], nc=6, ns='贝茜在场', n=N2)]
F.touch(1512); F.FIX['1512']['add'] += [N1, N3, N2]
log = """<li><b>2026-12-03（差异清单第 131 批）：tv 257（tools/fix257.py）</b>。知更鸟•晴歌“按晴空乐手成员数量使敌方全体受到的伤害提高”：贝茜在场 8%、气氛值 ≥6（啾米）12%、全员登台 16%（以前只有 16%）。<b>对已有配置</b>：进 Fever 之前也有易伤，伤害变高。</li>"""
record = """2026-12-03（差异清单第 131 批）：tv 257（tools/fix257.py）。知更鸟•晴歌成员数易伤。"""
F.finish('差异清单第 131 批（知更鸟•晴歌成员数易伤）', log, record)
print('done tv', TV)
