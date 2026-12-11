"""tv 336（2026-12-11，用户定：姬子•启行的额外回合可以使用助战技）
- 额外回合（drainOne 的普通额外回合，不含银狼 / 阿哈时刻）开始、行动前也按 supOv["x"+第几次额外回合] ?? supAll 决定用不用助战技：
  和正常回合同一套（扣次数、supCast、rec.act = null、rec.supTurn，额外回合不回能、不施放普攻 / 战技）；【领航旗语】每回合恢复次数仍只在正常回合开始。
  界面“每次行动”里额外回合旁边也有“助”勾选。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 336
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('''        rec.act = u.sm ? undefined : actOf(u, "x" + xn, rec.ult); if (rec.act) rec.nat = actOf.nat;
        rec.wx = wxActive(); annRec(rec); actions.push(rec);''',
'''        rec.act = u.sm ? undefined : actOf(u, "x" + xn, rec.ult); if (rec.act) rec.nat = actOf.nat;
        if (SUP && u.kind === "ally" && !u.sm && !u.gone && !rec.ult) {   // 姬子•启行【助战技】：额外回合也能用（用户定，tv 336）
          const H = SUP.H, isH = u === H, k = "x" + xn, want = u.supOv && u.supOv[k] != null ? !!u.supOv[k] : !!u.supAll;
          if (want && !isH && !(num(SUP.n[u.id]) > 0)) { rec.supNo = true; addLog(`${u.name} 这个额外回合想用助战技，但没有使用次数`, false, u.color, u.id); }
          else if (want) { if (!isH) SUP.n[u.id]--; rec.sup = true; supCast(u, null); rec.act = null; rec.supTurn = true; }
        }
        rec.wx = wxActive(); annRec(rec); actions.push(rec);''')
F.rep('''        if (hasEnergy(u)) { curWhy = `额外回合${actName[rec.act] || ""}回能`; addEnergy(u, q.xkE != null ? num(q.xkE) : actE(u, rec.act), true); }''',
      '''        if (hasEnergy(u) && !rec.supTurn) { curWhy = `额外回合${actName[rec.act] || ""}回能`; addEnergy(u, q.xkE != null ? num(q.xkE) : actE(u, rec.act), true); }''')
F.rep('const sw = sup && !a.extra ? `<label class="ta-sup', 'const sw = sup && !a.ult ? `<label class="ta-sup')
log = """<li><b>2026-12-11：tv 336（tools/fix336.py）</b>。<b>按用户定的规则</b>：姬子•启行的【助战技】在额外回合里也能用（以前只在正常回合）。卡片“有次数时都用助战技”对额外回合同样生效，“每次行动”里额外回合旁边也有“助”可以单独勾；用了的额外回合消耗掉（不普攻 / 战技、不回能），和正常回合一样。<b>对已有配置</b>：勾了“有次数时都用”的角色，额外回合也会用助战技（次数用得更快）。</li>"""
record = "2026-12-11：tv 336（tools/fix336.py）。额外回合也能用助战技（用户定）。"
F.finish('姬子•启行额外回合可用助战技（用户定）', log, record)
print('done', TV)
