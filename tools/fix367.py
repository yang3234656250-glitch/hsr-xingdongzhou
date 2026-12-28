"""从 tv 366 生成 tv 367。"""
import sys
from fixlib import Fix
F=Fix(sys.argv[1],367,sys.argv[2])
rep=F.rep
def block(a,b,v):
    assert F.s.count(a)==F.s.count(b)==1
    rep(F.s[F.s.index(a):F.s.index(b,F.s.index(a))],v)
block('    const ENo = () => {','    const mainEn = () => ENo()[0];','''    const enemySlots = U.filter(z => z.kind === "enemy");
    const attackable = () => enemySlots.filter(z => !z.gone && !utgOn(z));
    const ENo = () => {   // 选不到指定目标时按原卡位就近，扩散按当前可攻击队列相邻（tv 367）
      const A = attackable();
      if (A.length <= 1) { A.na = 0; return A; }
      const slot = Math.round(num(S.dg && S.dg.mt)) - 1;
      const aim = marchAim && atkCtx?.u === marchAim.owner && atkCtx.k === "f" ? marchAim.enemy : null;
      const nearest = (pos, visible) => {
        for (let d = 0; d < enemySlots.length; d++) {
          for (const z of [enemySlots[pos - d], enemySlots[pos + d]])
            if (z && (!visible || !z.hid) && A.includes(z)) return z;
        }
      };
      let main = A.includes(aim) ? aim : enemySlots[slot];
      if (!main) main = A[Math.floor((A.length - 1) / 2)];
      else if (!A.includes(main)) main = nearest(slot, false);
      // 潜伏仍能被扩散或群攻击中，只有其他可见目标存在时才改选。
      if (main.hid) main = nearest(enemySlots.indexOf(main), true) || main;
      const i = A.indexOf(main);
      const out = [A[i]];
      for (let d = 1; out.length < A.length; d++) {
        if (i >= d) out.push(A[i - d]);
        if (i + d < A.length) out.push(A[i + d]);
        if (d === 1) out.na = out.length - 1;
      }
      return out;
    };
''')
block('    const hitN = a => {','    const condX =','''    const attackVariant = (a, key) => {
      if (!a || a.sm || !curRec || curRec.uid !== a.id) return key;
      if (curRec.xk && TGH[a.tplId]?.[curRec.xk]) return curRec.xk;
      return key === "b2" && curRec.dh > 1 ? "dh" + curRec.dh : key;
    };
    const hitN = a => {
      const who = a && a.sm ? byId[a.sm.owner] || a : a, ens = ENo();
      const k = atkCtx && atkCtx.u === a && ["u", "f"].includes(atkCtx.k) ? atkCtx.k : { basic: "b", ebasic: "b2", skill: "s", fskill: "s", ult: "u", fua: "f" }[a && a.lastAct];
      const e = who && k ? dmgEntry(who, attackVariant(a, k)) || dmgEntry(who, k) : null, tg = e ? e.tg : 1;
      return tg === 3 || tg === 4 ? ens.length || 1 : tg === 2 ? 1 + ens.na : 1;
    };
''')
block('      if (curRec && curRec.xk && curRec.uid === o.id && !who.sm && (TGH[T0.id]', '      const tb = T0 && key ?', '      key = attackVariant(who, key);\n')
rep('      if (o === HT && key === "s2"', '      key = attackVariant(who, key);\n      if (o === HT && key === "s2"')
block('      if (curRec && curRec.xk && curRec.uid === o.id && !who.sm && tb[curRec.xk]', '      const yun = key==="f"', '      const dh = attackVariant(who, key);\n')
rep('const jdSort = () => { const ens = U.filter(z => z.kind === "enemy" && !z.gone)', 'const jdSort = () => { const ens = attackable()')
rep('supCharge(U.filter(z => z.kind === "enemy" && !z.gone).length || 1);','supCharge(attackable().length);')
rep('if (wl && pts > 0) for (const en of U.filter(z => z.kind === "enemy" && !z.gone))','if (wl && pts > 0) for (const en of attackable())')
rep('if (!en || en.gone || !(en.ehx > 0) || !(a > 0)) return;', 'if (!en || en.gone || !(en.ehx > 0) || !(a > 0) || utgOn(en)) return;')
rep('const main = en1 && !en1.gone && en1.ehx > 0 ? en1 : ens[0]', 'if (en1 && utgOn(en1) && (d.dot || d.brk)) return;\n        const main = ens.includes(en1) ? en1 : ens[0]')
rep('let R = U.filter(z => z.kind === "enemy" && !z.gone && z.ehx > 0 && z !== z0', 'let R = attackable().filter(z => z.ehx > 0 && z !== z0')
rep('filter(([z, sh]) => z && !z.gone && z.ehx > 0 && sh > 0)', 'filter(([z, sh]) => z && !z.gone && !utgOn(z) && z.ehx > 0 && sh > 0)')
rep('filter(([z]) => z && !z.gone && z.ehx > 0)', 'filter(([z]) => ens.includes(z))')
F.finish('第 228 批，攻击选敌和扩散计数',
'<li><b>2026-12-28 · tv 367</b> 末日兽【余威】生效时手选本体会就近改选，部件全灭后恢复。扩散按实际相邻数计算回能与叠层，饮月二、三段强化普攻的【解读】同步覆盖相邻目标。依据为敌方天赋与技能范围。已有配置无需重填，多目标结果可能改变。</li>',
'2026-12-28 tv 367（tools/fix367.py）末日兽【余威】、边位扩散计数、饮月强化普攻目标与大黑塔【解读】。')
