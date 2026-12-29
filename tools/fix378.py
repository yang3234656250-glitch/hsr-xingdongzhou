from fixlib import Fix
from pathlib import Path
import sys,json
F=Fix(sys.argv[1],378,None)
rep=F.rep
patch=[]
for cid in (8007,8008):
    c=F.C[cid]
    for e in c['eff']+[e for g in c['eid'] for e in g['eff']]:
        if e['t']=='cnt' and e['y']=='dbuf' and '迷迷的声援' in e['n']:
            e.update(t='ally',aw='sm',ns='迷迷充能满',cnt='own')
            patch.append([cid,e['n']])
assert len(patch)==6
rep('        const has = eff.stOn === "enemy"', """        // 普攻期间充满不切换本次技能；辅助清状态后仍按本次施放快照触发 E1。
        const has = k==="迷迷充能满" && eff.trigger==="ally" && evTarget?.mimiSupport!=null && evTarget.sm?.owner===src?.id
          ? evTarget.mimiSupport : eff.stOn === "enemy" """.rstrip())
line,=[l for l in F.s.splitlines() if l.startswith('      const rec = { uid: actor.id, t, turn: actor.turns, spd,')]
rep(line,line+'\n      if (actor.sm?.key==="mimi") rec.mimiSupport=hasSt(byId[actor.sm.owner],"迷迷充能满");')
rep('    const allyAct = (who, isUlt) =>', '''    const mimiAct = (who,rec) => {
      who.mimiSupport=rec.mimiSupport ??= hasSt(byId[who.sm.owner],"迷迷充能满");
      try {
        if (!rec.mimiSupport) atkAct(who);
        else marks.push({t,uid:who.id,label:"我会！帮你！",color:who.color,from:who.name});
        allyAct(who,false);
      } finally { delete who.mimiSupport; }
    };
    const allyAct = (who, isUlt) =>''')
rep('      else if (actor.sm && !(smDef(actor) || {}).na) atkAct(actor);','''      else if (actor.sm?.key==="mimi") mimiAct(actor,rec);
      else if (actor.sm && !(smDef(actor) || {}).na) atkAct(actor);''')
rep('      allyAct(actor, false); skW = null;', '      if (rec.mimiSupport==null) allyAct(actor, false); skW = null;')
rep('    const r = memDmgOf0(a, u);','    if (a.mimiSupport) return null;\n    const r = memDmgOf0(a, u);')
F.finish('第 239 批，迷迷声援与攻击分开结算。','<li><b>2026-12-29 · tv 378</b> 按迷迷两种忆灵技说明，充满只安排迷迷行动，实际施放【我会！帮你！】才给声援和 E1 暴击，按持有者 3 回合计时。辅助行动不再造成攻击伤害、触发攻击联动。普通攻击充满保留下一次声援。旧版声援模板同步更新，保留原目标和开关。</li>','2026-12-29 tv 378（tools/fix378.py）迷迷充满后实际辅助时结算声援及 E1，区分攻击和辅助。')
p=Path(sys.argv[1])
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX378);'
assert s.count(needle)==1
p.write_bytes(s.replace(needle,('const rows = '+json.dumps(patch,ensure_ascii=False)+'; for (const u of s.units || []) for (const [cid,note] of rows) if (+u.tplId===cid) for (const e of u.effects || []) if (e.note===note && e.trigger==="cnt") Object.assign(e,{trigger:"ally",allyWho:"sm",needSt:"迷迷充能满",count:"own"});').encode()))
