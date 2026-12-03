"""tv 232（2026-12-03）：差异清单第 106 批
远坂凛天赋自在远坂流“……可触发 1 次，远坂凛回合结束时重置可触发次数”：以前 ac 1 在远坂凛回合开始时清零。
新 acR 值 "end"（计数键后缀 |RE）：“每回合 N 次”在持有者自己回合结束时清零（回合开始不清）。远坂凛这条改 acR end。
“本次【回路连接】已主动施放 5 次【伪•螺旋剑】”那半个条件仍没判断。

用法：python3 tools/fix232.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 232
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1508]; e = [x for x in c['eff'] if '自在远坂流：Archer' in x['n']][0]; assert e.get('ac') == 1 and 'acR' not in e
OLD = e['n']; NEW = '天赋自在远坂流：Archer 施放【伪•螺旋剑】攻击后，若战技点 ≤3，远坂凛和 Archer 发动连携追加攻击（每回合 1 次，远坂凛回合结束时重置；“本次回路连接已主动施放 5 次”没判断）'
e['acR'] = 'end'; e['n'] = NEW
F.touch(1508); fx = F.FIX['1508']; fx['drop'].append(OLD); fx['trig'][OLD] = 'aSk'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
for a in ['const k = kind + "|" + u.id + "|" + e.id + (e.acR ? (e.acR === "ult" ? "|RU" : "|R") : ""), lim = Math.round(num(e.allyCap));',
          'const pw = Math.round(num(e.pw)), k = key + "|" + u.id + "|" + e.id + (pw > 0 ? "|" + who.id : "") + (e.acR ? (e.acR === "ult" ? "|RU" : "|R") : ""), lim = pw > 0 ? pw : Math.round(num(e.allyCap));']:
    F.rep(a, a.replace('(e.acR === "ult" ? "|RU" : "|R")', '(e.acR === "ult" ? "|RU" : e.acR === "end" ? "|RE" : "|R")'))
F.rep('if (k.split("|")[1] === actor.id && !k.endsWith("|R") && !k.endsWith("|RU")) delete teamCnt[k];',
      'if (k.split("|")[1] === actor.id && !k.endsWith("|R") && !k.endsWith("|RU") && !k.endsWith("|RE")) delete teamCnt[k];')
F.rep('      if (actor.kind === "ally") for (const e of fx(actor, "tend")) apply(e, actor, actor.color);   // 自己回合结束时',
      '      if (actor.kind === "ally") for (const e of fx(actor, "tend")) apply(e, actor, actor.color);   // 自己回合结束时\n'
      '      for (const k of Object.keys(teamCnt)) if (k.split("|")[1] === actor.id && k.endsWith("|RE")) delete teamCnt[k];   // acR end：“每回合 N 次”在自己回合结束时清零（远坂凛，tv 232）')
log = """<li><b>2026-12-03（差异清单第 106 批）：tv 232（tools/fix232.py）</b>。远坂凛天赋自在远坂流的“每回合 1 次”改成在远坂凛回合结束时重置（原文），以前在她回合开始时重置。新选项：“每回合次数”可以设成在自己回合结束时清零。<b>对已有配置</b>：远坂凛自己回合里触发过后，到回合结束前不会再触发（行动轴可能变）。</li>"""
record = """2026-12-03（差异清单第 106 批）：tv 232（tools/fix232.py）。acR end；远坂凛自在远坂流。"""
F.finish('差异清单第 106 批（远坂凛次数重置时机）', log, record)
print('done tv', TV)
