"""tv 337（2026-12-11，用户定：相邻按主目标左右两边的怪物；主目标可选，默认中间）
- 模拟新辅助 ENo()：在场敌人排成 [主目标, 左边相邻, 右边相邻, 其余按离主目标远近]，.na = 相邻个数（0～2，按卡片顺序里在场的左右邻居）；mainEn() = ENo()[0]。
  主目标 = 伤害设置“主目标：第 N 个敌人”（S.dg.mt，按敌人卡顺序，含已消灭的位置）；空 = 在场敌人的中间那个（偶数个取左中）；选中的被消灭了换成卡片顺序里离它最近的在场敌人。
- 以前一律“主目标 = 第一个敌人、相邻 = 第 2、3 个”。改用 ENo / mainEn 的地方：目标 efirst / eadj / erest、edbSnap 默认主目标、edbAll（ord 按 ENo、多存 na）、
  hitEns、toughHit、jdHit（大黑塔）、settleDmg（主目标 / 扩散相邻）、各处记录的主目标 e0、dmgCalc 扩散相邻数（rec.eAll.na）。
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 337
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('    const dlPart = src => {',
      '    const ENo = () => {   // 在场敌人：[主目标, 左右相邻, 其余按离主目标的远近]，.na = 相邻个数（tv 337，用户定）\n'
      '      const A = U.filter(z => z.kind === "enemy" && !z.gone); if (A.length <= 1) { A.na = 0; return A; }\n'
      '      const E = U.filter(z => z.kind === "enemy"), mt = Math.round(num(S.dg && S.dg.mt)), want = mt >= 1 && mt <= E.length ? E[mt - 1] : A[Math.floor((A.length - 1) / 2)];\n'
      '      let m = want; if (!m || m.gone) { const wi = E.indexOf(want); m = A.reduce((b, z) => Math.abs(E.indexOf(z) - wi) < Math.abs(E.indexOf(b) - wi) ? z : b, A[0]); }\n'
      '      const mi = A.indexOf(m), nb = [A[mi - 1], A[mi + 1]].filter(Boolean), rest = A.filter(z => z !== m && !nb.includes(z)).sort((a, b) => Math.abs(A.indexOf(a) - mi) - Math.abs(A.indexOf(b) - mi));\n'
      '      const o = [m, ...nb, ...rest]; o.na = nb.length; return o; };\n'
      '    const mainEn = () => ENo()[0];\n'
      '    const dlPart = src => {')
F.rep('if (target === "erest") return U.filter(u => u.kind === "enemy" && !u.gone).slice(1);', 'if (target === "erest") return ENo().slice(1);')
F.rep('if (target === "efirst") { const e = U.find(u => u.kind === "enemy" && !u.gone); return e ? [e] : []; }', 'if (target === "efirst") { const e = mainEn(); return e ? [e] : []; }')
F.rep('if (target === "eadj") return U.filter(u => u.kind === "enemy" && !u.gone).slice(1, 3);   // 相邻目标：第 2、3 个敌人卡',
      'if (target === "eadj") { const o = ENo(); return o.slice(1, 1 + o.na); }   // 相邻目标：主目标左右两边（tv 337）')
F.rep('const z = en && en.kind === "enemy" ? en : U.find(u => u.kind === "enemy" && !u.gone);', 'const z = en && en.kind === "enemy" ? en : mainEn();')
F.rep('      const ens = U.filter(u => u.kind === "enemy" && !u.gone); if (!ens.length) return undefined;\n', '      const ens = ENo(); if (!ens.length) return undefined;\n')
F.rep('      return { ord: ens.map(z => z.id),', '      return { na: ens.na, ord: ens.map(z => z.id),')
F.rep('      const ens = U.filter(z => z.kind === "enemy" && !z.gone); if (!ens.length || !atkCtx || !atkCtx.u) return ens;',
      '      const ens = ENo(); if (!ens.length || !atkCtx || !atkCtx.u) return ens;')
F.rep('      return ens.filter((z, i) => i === 0 ? num(tb[0]) > 0 || num(tb[1]) > 0 : num(tb[1]) > 0 || (i <= 2 && num(tb[2]) > 0));   // [主目标, 全体, 相邻]；相邻 = 第 2、3 个敌人',
      '      return ens.filter((z, i) => i === 0 ? num(tb[0]) > 0 || num(tb[1]) > 0 : num(tb[1]) > 0 || (i <= ens.na && num(tb[2]) > 0));   // [主目标, 全体, 相邻]；相邻 = 主目标左右两边（tv 337）')
F.rep('ens = U.filter(z => z.kind === "enemy" && !z.gone); if (!ens.length) return;\n      if (!key && who.sm) key = "m";',
      'ens = ENo(); if (!ens.length) return;\n      if (!key && who.sm) key = "m";')
F.rep('const e1 = ens[0], am = Math.max(0, ...ens.slice(1, 3).map(z => num(z.jd)));', 'const e1 = ens[0], am = Math.max(0, ...ens.slice(1, 1 + ens.na).map(z => num(z.jd)));')
F.rep('const hit = !tb ? [ens[0]] : ens.filter((z, i) => i === 0 ? num(tb[0]) > 0 || num(tb[1]) > 0 : num(tb[1]) > 0 || (i <= 2 && num(tb[2]) > 0));',
      'const hit = !tb ? [ens[0]] : ens.filter((z, i) => i === 0 ? num(tb[0]) > 0 || num(tb[1]) > 0 : num(tb[1]) > 0 || (i <= ens.na && num(tb[2]) > 0));')
F.rep('      U.filter(x => x.kind === "enemy" && !x.gone).forEach((en, i) => {\n        const mx = toughMax(en); if (!(mx > 0)) return;',
      '      const EO = ENo(); EO.forEach((en, i) => {\n        const mx = toughMax(en); if (!(mx > 0)) return;')
F.rep('const base = num(v[1]) + (i === 0 ? num(v[0]) * hitN + addM : i <= 2 ? num(v[2]) : 0);', 'const base = num(v[1]) + (i === 0 ? num(v[0]) * hitN + addM : i <= EO.na ? num(v[2]) : 0);')
# settleDmg
F.rep('        const ens = U.filter(z => z.kind === "enemy" && !z.gone && z.ehx > 0); if (!ens.length) return;\n        const main = en1 && !en1.gone && en1.ehx > 0 ? en1 : ens[0], others = ens.filter(z => z !== main);',
      '        const EO = ENo(), ens = EO.filter(z => z.ehx > 0); if (!ens.length) return;\n        const main = en1 && !en1.gone && en1.ehx > 0 ? en1 : ens[0], others = ens.filter(z => z !== main);')
F.rep('        const adjs = d.tg === 2 ? others.slice(0, 2) : d.tg === 4 ? others : [];', '        const adjs = d.tg === 2 ? others.slice(0, EO.na) : d.tg === 4 ? others : [];')
# dmgCalc 相邻数
F.rep('const nAdj = e.tg === 2 ? Math.min(2, Math.max(0, N - 1)) : e.tg === 4 ? N - 1 : 0;',
      'const nAdj = e.tg === 2 ? (rec && rec.eAll && rec.eAll.na != null ? rec.eAll.na : Math.min(2, Math.max(0, N - 1))) : e.tg === 4 ? N - 1 : 0;')
# 其余“第一个敌人” → 主目标（只在 simulate 里）
s = F.s; a = s.index('  function simulate() {'); b = s.index('    return { actions, marks, END, punch,', a)
seg = s[a:b]; n0 = seg.count('U.find(z => z.kind === "enemy" && !z.gone)')
seg = seg.replace('U.find(z => z.kind === "enemy" && !z.gone)', 'mainEn()')
F.s = s[:a] + seg + s[b:]
print('first-enemy → mainEn:', n0)
F.rep('<label for="dg-vuln">易伤 % <input type="number" id="dg-vuln" min="0" step="1" data-dg="vuln"></label>',
      '<label for="dg-vuln">易伤 % <input type="number" id="dg-vuln" min="0" step="1" data-dg="vuln"></label>\n'
      '                  <label for="dg-mt" title="单体 / 扩散技能打哪个敌人：按敌人卡顺序第 N 个（空 = 在场敌人的中间那个）；扩散的相邻 = 它左右两边。选中的被消灭后换成离它最近的在场敌人">主目标：第 <input type="number" id="dg-mt" min="1" step="1" data-dg="mt" placeholder="中间" style="width:4em"> 个敌人</label>')
log = """<li><b>2026-12-11：tv 337（tools/fix337.py）</b>。<b>按用户定的规则</b>：扩散的“相邻”= 主目标左右两边的敌人（按敌人卡顺序，在场的）；主目标可以在「伤害设置」里选“第 N 个敌人”，不填 = 在场敌人的中间那个（偶数个取左边那个），选中的被消灭后换成离它最近的在场敌人。以前一律是“主目标 = 第一个敌人卡、相邻 = 第 2、3 个”。单体技能、敌方单体效果（减速、缺陷、只对主目标的条件）、削韧、敌人扣血、多目标伤害加权都按新的主目标。<b>对已有配置</b>：3 个以上敌人时主目标从第一个变成中间那个——针对主目标的减益、弱点、韧性、开了扣血时谁先被打死都会变；1～2 个敌人时主目标不变（2 个时仍是第一个）。</li>"""
record = "2026-12-11：tv 337（tools/fix337.py）。ENo / mainEn：主目标可选（S.dg.mt，默认中间），相邻 = 左右两边。"
F.finish('主目标可选 / 相邻按左右两边（用户定）', log, record)
print('done', TV)
