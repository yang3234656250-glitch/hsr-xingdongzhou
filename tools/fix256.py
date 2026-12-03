"""tv 256（2026-12-03）：差异清单第 130 批
知更鸟•晴歌战技原文“召唤忆灵「晴空乐手」贝茜。若任意「晴空乐手」已在场，为其回复……并获得6点气氛值”，天赋“贝茜在场时，气氛值 ≥6 召唤啾米，≥12 召唤派丁”：
以前每次战技都 +6 气氛值，没放过战技、只靠攻击攒到 12 也会进 Fever。
改：状态【贝茜在场】（施放战技时获得，退出 Fever 时移除）；战技 +6 气氛值要已有【贝茜在场】；气氛值到 12 登场要有【贝茜在场】；
施放战技召唤贝茜时气氛值已 ≥12 也登场（计数满只在跨过 12 时触发一次）。

用法：python3 tools/fix256.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 256
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '若任意「晴空乐手」已在场' in S['151202']['desc'], S['151202']['desc']
c = F.C[1512]; L = c['eff']; SN = '贝茜在场'
F.touch(1512); fx = F.FIX['1512']
def redo(e, **kw):
    OLD = e['n']; e.update(kw); NEW = e['n']
    fx['drop'].append(OLD); fx['trig'][OLD] = e['t']; fx['map'][OLD] = NEW; fx['add'].append(NEW)
cs = [e for e in L if e['y'] == 'count' and e['t'] == 'skill'][0]
redo(cs, ns=SN, n='战技：「晴空乐手」已在场（贝茜在场）时 +6 气氛值')
sb = [e for e in L if e['y'] == 'summon' and e['t'] == 'cnt' and e['tg'] == 'sm:band'][0]
redo(sb, ns=SN, n='天赋：贝茜在场时气氛值达到 12 点，晴空乐手全员登台，进入 Fever（速度 = 晴歌 × 180%）')
sf = [e for e in L if e['y'] == 'summon' and e['t'] == 'cnt' and e['tg'] == 'sm:fever'][0]
redo(sf, ns=SN)
N1 = '战技：召唤忆灵「晴空乐手」贝茜（获得【贝茜在场】）'
N2 = '天赋：召唤贝茜时气氛值已 ≥12，晴空乐手全员登台，进入 Fever'
N3 = '天赋：召唤贝茜时气氛值已 ≥12，Fever 倒计时出现'
N4 = '忆灵天赋：晴空乐手消失时移除【贝茜在场】'
i = L.index(cs) + 1
L[i:i] = [{'y': 'state', 't': 'skill', 'tg': 'self', 'sn': SN, 'v': 1, 'd': 0, 'n': N1},
          {'y': 'summon', 't': 'skill', 'tg': 'sm:band', 'v': 0, 'nc': 12, 'nr': 1, 'n': N2},
          {'y': 'summon', 't': 'skill', 'tg': 'sm:fever', 'v': 0, 'nc': 12, 'nr': 1, 'n': N3}]
dm = [e for e in L if e['y'] == 'dismiss' and e['tg'] == 'sm:band'][0]
L.insert(L.index(dm) + 1, {'y': 'state', 't': 'cnt0', 'tg': 'self', 'sn': SN, 'v': 0, 'd': 0, 'n': N4})
fx['add'] += [N1, N2, N3, N4]
log = """<li><b>2026-12-03（差异清单第 130 批）：tv 256（tools/fix256.py）</b>。知更鸟•晴歌：施放战技召唤贝茜（状态【贝茜在场】）；“已在场时 +6 气氛值”要贝茜已经在场；气氛值到 12 进 Fever 也要贝茜在场（召唤贝茜时已经 ≥12 就马上进）；退出 Fever 时贝茜一起离开。以前每次战技都 +6，没放过战技也会进 Fever。<b>对已有配置</b>：晴歌开局第一次战技不再 +6 气氛值，进 Fever 可能晚一些。</li>"""
record = """2026-12-03（差异清单第 130 批）：tv 256（tools/fix256.py）。知更鸟•晴歌【贝茜在场】。"""
F.finish('差异清单第 130 批（知更鸟•晴歌贝茜）', log, record)
print('done tv', TV)
