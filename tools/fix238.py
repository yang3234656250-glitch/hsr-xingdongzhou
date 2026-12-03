"""tv 238（2026-12-03）：差异清单第 112 批
开拓者•欢愉固有行迹【欢愉万相★主角光环】（800929，[[0.2, 2, 0.2], [0.3, 3, 0.2]]）前半：
“当「欢愉」命途升格时，终结技的暴击伤害提高效果额外提高 20%（第 2 档 30%），并对我方全体生效”。
新条件 wxa（字段 wxA）：1 = 只在升格（欢愉万相）期间、星神★阿哈不到 2 魂时；2 = 升格期间且阿哈 ≥2 魂；-1 = 只在没升格时。
终结技暴伤那条加 wxa -1；另加两条 tg team：50% + 20%（5 魂 54% + 20%）wxa 1、50% + 30% wxa 2，同 bk ultcd。
后半（额外触发一次开拓者的欢愉技、阿哈欢愉技真实伤害改算）没做。

用法：python3 tools/fix238.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 238
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert S['800929']['params'] == [[0.2, 2, 0.2], [0.3, 3, 0.2]]
c = F.C[8009]; L = c['eff']
i = [k for k, e in enumerate(L) if e.get('bk') == 'ultcd'][0]; e = L[i]; OLD = e['n']
NEW = OLD + '（升格期间见下两条）'
e['wxa'] = -1; e['n'] = NEW
NA = '固有行迹主角光环：升格期间终结技的暴伤提高额外 +20% 并对我方全体生效（70%，5 魂 74%）'
NB = '固有行迹主角光环：同上，星神★阿哈 2 魂时第 2 档额外 +30%（80%，5 魂 84%）'
L[i + 1:i + 1] = [dict(e, tg='team', v=70, lv=[5, 74], wxa=1, n=NA), dict(e, tg='team', v=80, lv=[5, 84], wxa=2, n=NB)]
F.touch(8009); fx = F.FIX['8009']; fx['drop'].append(OLD); fx['trig'][OLD] = 'ult'; fx['map'][OLD] = NEW; fx['add'] += [NEW, NA, NB]; fx['keep'] = 1
F.rep('if (x.sbt) e.srcBt = 1;', 'if (x.sbt) e.srcBt = 1;\n      if (x.wxa != null) e.wxA = x.wxa;')
F.rep('      if (eff.evTpl != null', '      if (eff.wxA != null) { const on = wxActive(), A2 = on && U.some(z => z.kind === "ally" && !z.sm && tidOf(z) === "1511" && num(z.eid) >= 2); if (eff.wxA === -1 ? on : !on || (eff.wxA === 2) !== A2) return; }   // 欢愉万相（升格）期间 / 档位（tv 238）\n      if (eff.evTpl != null')
log = """<li><b>2026-12-03（差异清单第 112 批）：tv 238（tools/fix238.py）</b>。开拓者•欢愉固有行迹【欢愉万相★主角光环】前半：升格期间终结技的暴伤提高额外 +20%（星神★阿哈 2 魂时 +30%），并对我方全体生效；没升格时照旧只给目标。新条件“只在升格期间 / 档位”。后半（额外触发一次开拓者的欢愉技）没做。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 112 批）：tv 238（tools/fix238.py）。条件 wxa；开拓者•欢愉主角光环前半。"""
F.finish('差异清单第 112 批（主角光环前半）', log, record)
print('done tv', TV)
