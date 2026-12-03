"""tv 210（2026-12-03）：差异清单第 84 批
砂金行迹杠杆（“若砂金的防御力高于1600点……”）、刻律德菈行迹来者（“攻击力超过2000时……”）以前按卡片面板防御 / 攻击力算，没算战斗中的增益。
dbAmt 的 srcBt（DB 缩写 sbt）扩到 atk / def：战斗中的值 = 卡片面板 + 基础值 × 身上的 atkP / defP 增益 % + atkF / defF 固定值（dbSnap，同 allyDefM 的算法）；
这两条加 dy（出手时重算）+ sbt。

用法：python3 tools/fix210.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 210
F = Fix(sys.argv[1], TV, sys.argv[2])
A = []
for cid, bk, old_tail, new_tail in [(1304, 'gg', '（按卡片面板防御力）', '（按战斗中的防御力，出手时重算）'), (1412, 'lz', '（按卡片面板攻击力）', '（按战斗中的攻击力，出手时重算）')]:
    c = F.C[cid]; e = [x for x in c['eff'] if x.get('bk') == bk and x['t'] == 'start'][0]
    assert e['n'].endswith(old_tail) and 'dy' not in e
    OLD = e['n']; NEW = OLD[:-len(old_tail)] + new_tail
    e['dy'] = 1; e['sbt'] = 1; e['n'] = NEW
    F.touch(cid); fx = F.FIX[str(cid)]; fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
F.rep('    const dbAmt = (eff, src, v) => {', '    let dbAmtG = 0;   // dbAmt 按战斗中属性算时防止递归（重算里的 dy 增益按面板，tv 210）\n    const dbAmt = (eff, src, v) => {')
F.rep('        if (k === "be" && eff.srcBt) x = beOf(o) + beTeam();',
      '        if (k === "be" && eff.srcBt) x = beOf(o) + beTeam();\n'
      '        if ((k === "atk" || k === "def") && eff.srcBt && !dbAmtG) { dbAmtG = 1; try { const sn = dbSnap(o); x = num(statVal(o, k)) + num(statVal(o, k + "B")) * dsum(sn, k + "P", "") / 100 + dsum(sn, k + "F", ""); } finally { dbAmtG = 0; } }   // 战斗中的攻击力 / 防御力（砂金杠杆、刻律德菈来者，tv 210）')
log = """<li><b>2026-12-03（差异清单第 84 批）：tv 210（tools/fix210.py）</b>。砂金行迹杠杆（防御力高于 1600 时加暴击率）和刻律德菈行迹来者（攻击力超过 2000 时加暴伤）改按战斗中的防御 / 攻击力算（卡片面板 + 战斗中的百分比和固定值增益），每次出手时重算；以前只看卡片面板。<b>对已有配置</b>：只影响伤害显示；有加攻 / 加防增益时这两条加成更高。</li>"""
record = """2026-12-03（差异清单第 84 批）：tv 210（tools/fix210.py）。srcBt 扩到 atk / def；砂金杠杆、刻律德菈来者 dy + sbt。"""
F.finish('差异清单第 84 批（杠杆 / 来者按战斗属性）', log, record)
print('done tv', TV)
