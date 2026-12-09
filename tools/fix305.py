"""tv 305（2026-12-09）：差异清单第 175 批
- 黑天鹅 E1 四条抗性降低：t start + enemies → t eIn + evt（每个敌人进场 / 重新登场时各挂一次，以前只给开局在场的敌人）。
- 只对某一种属性生效的抗性穿透 / 抗性降低补 tel（按攻击者属性过滤）：Archer E2（挂在敌人身上的量子抗性降低，以前队友的其他属性攻击也吃到）、
  Saber E4 / E6、希儿行迹割裂、彦卿 E4、云璃 E6、流萤 E6、翡翠 E6、大黑塔 E6、阿格莱雅 E6、遐蝶 E6、昔涟行迹、远坂凛行迹、姬子•启行 E6。
- 手动敌人卡（没选模板）弱点栏空着时，触发条件 ewl / ewn 按“全部是弱点”算（和削韧一致；以前按“没资料”不成立）。
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 305
F = Fix(sys.argv[1], TV, sys.argv[2])
# 黑天鹅 E1
E1 = F.eid(1307, 1)['eff']; n = 0
for e in E1:
    if e['y'] == 'dbuf' and e['m'] == 'resRed' and e['t'] == 'start': e['t'] = 'eIn'; e['tg'] = 'evt'; n += 1
assert n == 4
F.touch(1307)
EL = {'风': '风', '量子': '量', '物理': '物', '冰': '冰', '火': '火', '雷': '雷', '虚数': '虚'}
WANT = {('Saber', 4), ('Saber', 6), ('Archer', 2), ('希儿', 0), ('彦卿', 4), ('云璃', 6), ('流萤', 6), ('翡翠', 6), ('大黑塔', 6), ('阿格莱雅', 6), ('遐蝶', 6), ('昔涟', 0), ('远坂凛', 0), ('姬子•启行', 6)}
done = set(); base = {}
for c in F.DB['chars']:
    groups = [(0, c['eff'])] + [(r['r'], r['eff']) for r in c['eid']]
    for rr, L in groups:
        if (c['name'], rr) not in WANT: continue
        for e in L:
            if e.get('y') == 'dbuf' and e.get('m') in ('resRed', 'resPen') and not e.get('tel') and '全属性' not in e['n']:
                m = re.search('(风|量子|物理|冰|火|雷|虚数)属性抗性', e['n'])
                if not m:
                    if c['name'] == '希儿' and '割裂' in e['n']: e['tel'] = '量'
                    else: print('skip', c['name'], e['n'][:40], e.get('v')); continue
                else: e['tel'] = EL[m.group(1)]; done.add((c['name'], rr))
                if rr == 0: base.setdefault(c['id'], []).append(e['n'])
assert done == WANT, WANT - done
for c in F.DB['chars']:
    if any(nm == c['name'] for nm, _ in WANT):
        if c['id'] in base:
            new = [dict(e) for e in c['eff']]; F.rebuild(c['id'], new, x=None)
        else: F.touch(c['id'])
F.rep('ok = z => { const m = monOf(z); return !!el && ((m && m.w && m.w.includes(el)) || hasWk(z, el)); };',
      'ok = z => { const m = monOf(z), all = z.kind === "enemy" && !z.mon && !String(z.wks || "").trim(); return !!el && (all || (m && m.w && m.w.includes(el)) || hasWk(z, el)); };   // 手动敌人卡没填弱点 = 全部是弱点（和削韧一致，tv 305）')
log = """<li><b>2026-12-09（差异清单第 175 批）：tv 305（tools/fix305.py）</b>。① <b>黑天鹅 E1</b> 四条抗性降低改成每个敌人进场 / 重新登场时各挂一次（以前只给开局在场的敌人）。② 只对某一种属性生效的抗性穿透 / 抗性降低补上“只对该属性的攻击”：Archer E2 挂在敌人身上的量子抗性降低（以前队友其他属性的攻击也吃到），以及 Saber、希儿、彦卿、云璃、流萤、翡翠、大黑塔、阿格莱雅、遐蝶、昔涟、远坂凛、姬子•启行自己的同类条目。③ 手动敌人卡（没选模板）弱点栏空着时，“击中拥有某属性弱点的敌人”这类触发条件按全部是弱点算（和削韧一致；以前不触发）。<b>对已有配置</b>：带 Archer 2 魂的队伍里其他属性角色伤害会变低；用空白手动敌人卡的方案里开拓者•毁灭 E2、卢卡 E2、布洛妮娅 E4 等会开始触发。</li>"""
record = "2026-12-09（差异清单第 175 批）：tv 305（tools/fix305.py）。黑天鹅 E1 eIn；单属性抗性 tel；手动敌人空弱点 ewl 全算。"
F.finish('差异清单第 175 批（黑天鹅 E1 / 单属性抗性 / 手动敌人弱点）', log, record)
print('done', TV)
