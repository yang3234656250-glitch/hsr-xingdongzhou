from fixlib import Fix
import sys
F=Fix(sys.argv[1],376,None)
rep=F.rep
rep('    const attackVariant = (a, key) => {','''    // 与伤害回放共用施放时的状态、忆灵在场标记和实际扣能，避免出手后状态变化影响判定。
    const skillVariant = (a,key) => {
      if (!a || a.sm || (key!=="s" && key!=="u")) return key;
      const ult=key==="u", test=(ult ? U2ST : S2ST)[a.tplId];
      const rec=ult ? (test && ultMarks.findLast(m=>m.uid===a.id && m.t===t)) :
        curRec?.uid===a.id ? curRec : null;
      if (!ult && rec?.act==="fskill" && dmgTpl(a)?.s2) return "s2";
      if (!test) return key;
      const data={sts:rec?.sts ?? Object.keys(a.st||{}).filter(k=>a.st[k]),ec:rec?.ec,
        mIn:rec?.mIn ?? U.some(x=>x.sm && x.sm.owner===a.id && x.sm.mem && !x.gone)};
      return test(data) ? key+"2" : key;
    };
    const attackVariant = (a, key) => {''')
rep('if (curRec.xk && TGH[a.tplId]?.[curRec.xk])','if (!["f","u","u2"].includes(key) && curRec.xk && TGH[a.tplId]?.[curRec.xk])')
rep('dmgEntry(who, attackVariant(a, k))','dmgEntry(who, attackVariant(a, skillVariant(a,k)))')
ls=[l for l in F.s.splitlines() if 'S2ST : U2ST' in l]
assert len(ls)==3
for l in ls[:2]:rep(l,'      key = skillVariant(who,key);')
rep(ls[2],'      if (tb[key+"2"]) key = skillVariant(who,key);')
F.finish('第 237 批，强化版技能选取。','<li><b>2026-12-29 · tv 376</b> 按施放记录识别强化技能，按命中人数触发的效果和削韧、解读共用判定。银枝按实际扣能区分两档终结技，沿用已有削韧表与手填段数。旧配置自动生效。</li>','2026-12-29 tv 376（tools/fix376.py）统一强化版技能判定，银枝按实扣能量选择削韧。')
