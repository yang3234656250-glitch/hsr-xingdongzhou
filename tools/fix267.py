"""tv 267（2026-12-03）：差异清单第 141 批
知更鸟•晴歌行迹偏离和弦“我方目标使知更鸟•晴歌获得气氛值时，若攻击力大于知更鸟•晴歌，则攻击力提高……否则暴击伤害提高……”：
以前只挂在队友攻击上，两条手动选（暴伤那条默认关）。
新条件 agt（e.atkGt）：1 = 事件对象攻击力 > 持有者攻击力，-1 = 不大于（按卡片面板攻击力，没填按基础攻击力）。两条都默认开、自动选；
再加两条挂在“任意目标回合内第一次提供治疗或护盾”（aGive ptn 1，同天赋给气氛值那条）。

用法：python3 tools/fix267.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 267
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1512]; L = c['eff']; F.touch(1512); fx = F.FIX['1512']
A = [e for e in L if e.get('bk') == 'plA'][0]; C = [e for e in L if e.get('bk') == 'plC'][0]
def redo(e, **kw):
    OLD = e['n']; e.pop('off', None); e.update(kw); NEW = e['n']
    fx['drop'].append(OLD); fx['trig'][OLD] = e['t']; fx['map'][OLD] = NEW; fx['add'].append(NEW)
    if C is e: fx.setdefault('off0', []).append(OLD)
redo(A, agt=1, n='行迹偏离和弦：队友攻击使晴歌获得气氛值时，攻击力比晴歌高的：攻击力 +晴歌生命上限的（16% + 气氛值 × 0.4%），持续 2 回合（按卡片面板攻击力自动判断）')
redo(C, agt=-1, n='行迹偏离和弦：攻击力不比晴歌高的：暴击伤害 +（40% + 气氛值 × 1.5%），持续 2 回合（按卡片面板攻击力自动判断）')
NA = '行迹偏离和弦：任意目标回合内第一次提供治疗或护盾使晴歌获得气氛值时，同上（攻击力比晴歌高的加攻击力）'
NC = '行迹偏离和弦：任意目标回合内第一次提供治疗或护盾使晴歌获得气氛值时，同上（不比晴歌高的加暴击伤害）'
xa = dict(A, t='aGive', ptn=1, n=NA); xc = dict(C, t='aGive', ptn=1, n=NC)
i = L.index(C) + 1; L[i:i] = [xa, xc]; fx['add'] += [NA, NC]
F.rep('if (x.sn1) e.stNeg = 1;', 'if (x.sn1) e.stNeg = 1; if (x.agt) e.atkGt = x.agt;')
F.rep('      if (eff.mAtk != null && num(H.atk', '      if (eff.atkGt && evTarget) { const aOf = z => num(z.atk != null && z.atk !== "" ? z.atk : z.atkB), gt = aOf(ownerOf(evTarget) || evTarget) > aOf(H); if ((num(eff.atkGt) > 0) !== gt) return false; }   // 事件对象攻击力是否大于持有者（偏离和弦，tv 267）\n      if (eff.mAtk != null && num(H.atk')
F.rep('if (eff.mBe != null || eff.mAtk != null || eff.eWl || eff.eDk || eff.eBr || eff.eBrA || eff.uPk || eff.negMin || eff.slowMin) {', 'if (eff.mBe != null || eff.mAtk != null || eff.eWl || eff.eDk || eff.eBr || eff.eBrA || eff.uPk || eff.negMin || eff.slowMin || eff.eDef || eff.hitMin || eff.atkGt) {')   # tv 250 / 253 的 edf / hmn 以前没进这个判断（一直生效），一起修
log = """<li><b>2026-12-03（差异清单第 141 批）：tv 267（tools/fix267.py）</b>。知更鸟•晴歌行迹偏离和弦：按队友卡片的攻击力自动选加攻击力还是暴击伤害（以前两条手动选，暴伤那条默认关）；提供治疗 / 护盾使晴歌获得气氛值时也触发。另修：tv 250 / 253 新加的条件（新手任务开始前“击中的敌人防御力被降低”、不息的演算“击中 3 名以上”）之前没有真正判断、一直生效，现在按条件判断。<b>对已有配置</b>：攻击力不比晴歌高的队友会拿到暴伤加成。</li>"""
record = """2026-12-03（差异清单第 141 批）：tv 267（tools/fix267.py）。条件 agt；偏离和弦自动选 + aGive。"""
F.finish('差异清单第 141 批（偏离和弦）', log, record)
print('done tv', TV)
