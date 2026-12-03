"""tv 211（2026-12-03）：差异清单第 85 批
速度 / 攻击力门槛按出手时（原文都是实时）：赛飞儿神行宝鞋、风堇 E4、昔涟三相的因果、爻光开屏有礼、银狼LV.999 假结局速通攻略、
星神★阿哈盒中蕴藏的世界、砂金•戏浪极乐派对（速度），火花甜蜜！笑点签售会（攻击力，sbt）以前按战斗开始时 / 卡片面板，现在都加 dy（出手时重算）。
引擎：dbAmt 里 dyn 增益的速度门槛 ms 以前只在“按属性算”（srcS）时检查，固定数值的（赛飞儿、阿哈）重算时不看门槛；挪到最前面统一检查。
光锥谎言在风中飘扬没动（挂敌人的减益）。

用法：python3 tools/fix211.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 211
F = Fix(sys.argv[1], TV, sys.argv[2])
CIDS = [1406, 1409, 1415, 1501, 1502, 1506, 1511, 1513]
RP = [('按战斗开始时的速度', '按出手时的速度'), ('按卡片面板攻击力', '按战斗中的攻击力，出手时重算'), ('（按昔涟的速度）', '（按昔涟出手时的速度）'), ('（按风堇的速度）', '（按风堇出手时的速度）')]
n = 0
for cid in CIDS:
    c = F.C[cid]; F.touch(cid); fx = F.FIX[str(cid)]
    for src, L in [('t', c['eff'])] + [('e', r['eff']) for r in c.get('eid', [])]:
        for e in L:
            if e['y'] == 'dbuf' and (e.get('ms') or e.get('ss') == 'spd' or (cid == 1501 and e.get('ss') == 'atk')) and not e.get('dy'):
                e['dy'] = 1
                if e.get('ss') == 'atk': e['sbt'] = 1
                OLD = e['n']; NEW = OLD
                for a, b in RP: NEW = NEW.replace(a, b)
                if NEW == OLD: NEW = OLD + '（出手时按当时的速度判断）'
                e['n'] = NEW; n += 1
                if src == 't':
                    fx['drop'].append(OLD); fx['trig'][OLD] = e['t']; fx['map'][OLD] = NEW; fx['add'].append(NEW)
    fx['keep'] = 1
assert n == 13, n
F.rep('        if (eff.dyn && eff.ms && spdOf(s0) < num(eff.ms)) return 0;   // 速度门槛按出手时\n', '')
F.rep('    const dbAmt = (eff, src, v) => {\n',
      '    const dbAmt = (eff, src, v) => {\n'
      '      if (eff.dyn && eff.ms && src) { const s1 = (eff.ssm ? U.find(z => z.sm && z.sm.owner === src.id && z.sm.key === eff.ssm) : null) || src; if (spdOf(s1) < num(eff.ms)) return 0; }   // 速度门槛按出手时（固定数值的也看，tv 211）\n')
log = """<li><b>2026-12-03（差异清单第 85 批）：tv 211（tools/fix211.py）</b>。按速度 / 攻击力门槛给的加成改成出手时按当时的属性重算（原文都是实时）：赛飞儿神行宝鞋、风堇 4 魂、昔涟三相的因果、爻光开屏有礼、银狼LV.999 假结局速通攻略、星神★阿哈盒中蕴藏的世界、砂金•戏浪极乐派对（速度），火花甜蜜！笑点签售会（战斗中的攻击力）。以前按战斗开始时的速度 / 卡片面板。<b>对已有配置</b>：只影响伤害显示；战斗中加速、加攻的队伍这些加成会跟着变。</li>"""
record = """2026-12-03（差异清单第 85 批）：tv 211（tools/fix211.py）。13 条速度 / 攻击力门槛 dbuf 加 dy；dbAmt 的 ms 检查挪到最前。"""
F.finish('差异清单第 85 批（门槛按出手时）', log, record)
print('done tv', TV)
