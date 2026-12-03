"""tv 254（2026-12-03）：差异清单第 128 批
开拓者•毁灭（8001 / 8002）终结技“在两种攻击模式中选择其一”：以前只有【全胜•再见安打】（u2 也是它）。
DMG u2 改成【全胜•安息全垒打】（官方 800109：主目标 #1、相邻 #2，15 级）；U2ST 8001 / 8002 = 开大时有状态【全胜•安息全垒打】。
模板加一条默认关的“战斗开始获得状态【全胜•安息全垒打】”（想用这种终结技再启用），行迹斗志的终结技 +25% 改成有这个状态才生效（以前加在再见安打上）。

用法：python3 tools/fix254.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 254
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
for cid in ('8001', '8002'):
    sk = S[cid + '09']; assert sk['name'] == '全胜•安息全垒打' and '相邻目标' in sk['desc'], cid
    P = sk['params']; assert len(P) == 15
    u2 = F.DMG[cid]['u2']
    u2.update({'v': [round(p[0], 4) for p in P], 'adj': [round(p[1], 4) for p in P], 'tg': 2, 'n': '全胜•安息全垒打'})
SN = '全胜•安息全垒打'
NS = '终结技选【全胜•安息全垒打】：主目标 180% + 相邻 108%（想用这种终结技再启用；不启用 = 全胜•再见安打）'
for cid in (8001, 8002):
    c = F.C[cid]; L = c['eff']
    d = [e for e in L if e['y'] == 'dbuf' and e.get('bk') == 'dzu']
    assert len(d) == 1, cid
    OLD = d[0]['n']; NEW = '行迹斗志：终结技全胜•安息全垒打对指定敌方目标的伤害 +25%（选了这种终结技时）'
    d[0]['ns'] = SN; d[0]['n'] = NEW
    i = L.index(d[0])
    L.insert(i, {'y': 'state', 't': 'start', 'tg': 'self', 'sn': SN, 'v': 1, 'd': 0, 'off': 1, 'pri': 1, 'n': NS})
    F.touch(cid); fx = F.FIX[str(cid)]
    fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'] += [NS, NEW]
F.rep('const U2ST = { "1507": m => (m.sts || []).includes("无量忿怒"),',
      'const U2ST = { "1507": m => (m.sts || []).includes("无量忿怒"), "8001": m => (m.sts || []).includes("全胜•安息全垒打"), "8002": m => (m.sts || []).includes("全胜•安息全垒打"),')
log = """<li><b>2026-12-03（差异清单第 128 批）：tv 254（tools/fix254.py）</b>。开拓者•毁灭终结技可以选【全胜•安息全垒打】（主目标 180% + 相邻 108%，15 级）：模板里“终结技选【全胜•安息全垒打】”默认关，启用后终结技按这种算，行迹斗志的终结技 +25% 也只在这种下生效（以前加在再见安打上）。<b>对已有配置</b>：不启用时毁灭主终结技伤害少了斗志的 25%（按原文）。</li>"""
record = """2026-12-03（差异清单第 128 批）：tv 254（tools/fix254.py）。毁灭主终结技两种模式（U2ST 8001 / 8002）。"""
F.finish('差异清单第 128 批（开拓者•毁灭终结技模式）', log, record)
print('done tv', TV)
