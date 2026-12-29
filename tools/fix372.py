"""python -B tools/fix372.py index.html （从 tv 371 生成 tv 372）"""
from fixlib import Fix
from pathlib import Path
import sys,json
F=Fix(sys.argv[1],372,None)
rep=F.rep
def add(cid,e,pos=None):
    F.touch(cid)
    rows=F.C[cid]['eff']
    assert all(x.get('n')!=e['n'] for x in rows)
    rows.insert(len(rows) if pos is None else pos,e)
    F.FIX[str(cid)]['add'].append(e['n'])
a=F.C[1410]
note=a['notes'][0]
assert note.startswith('结界的攻击力降低不影响我方；')
a['notes'][0]=note.split('；',1)[1]
sk,=[e for e in a['eff'] if e.get('bk')=='skv']
sk['cnt']='own'
idx=next(i for i,e in enumerate(a['eff']) if e.get('sn')=='结界')
add(1410,dict(y='dbuf',t='ult',o='start',tg='enemies',m='eatk',v=15,d=3,bk='haloAtk',ns='结界',n='终结技 / 行迹征服的剑旗：结界期间敌方全体攻击力降低 15%'),idx+1)
rep('1410: { ultd: "结界", e2:', '1410: { haloAtk: "结界", ultd: "结界", e2:')
add(1405,dict(y='weak',t='start',tg='enemies',wel='opener',d=3,bk='fearOpen',off=1,n='秘技：主动攻击恐惧目标进战时，视为弱点开战并为敌方全体添加开怪角色属性弱点，持续 3 回合（需主动攻击或开怪秘技）'))
rep('          const wl = eff.wel === "self" ?', '''          const opener = eff.wel === "opener" ? openerId(U) : null;
          if (eff.wel === "opener" && !opener && !S.dg?.oAtk) continue;
          const wl = eff.wel === "opener" ? ELW[tplOf(byId[opener] || U.find(z => z.kind === "ally" && !z.sm && !z.gone))?.elem] : eff.wel === "self" ?''')
rep('const silverTech = !!OPN && tidOf(oa) === "1006", pts =','''const fearOpen = U.some(u => !u.gone && +u.tplId === 1405 && fx(u,"start").some(e => e.type === "weak" && e.wel === "opener"));
        const silverTech = !!OPN && tidOf(oa) === "1006", pts =''')
rep('if (!silverTech && m && m.w && !m.w.includes(wl)', 'if (!silverTech && !fearOpen && m && m.w && !m.w.includes(wl)')
m,=[e for e in F.eid(1312,4)['eff'] if e.get('bk')=='e4x']
assert m['m']=='xtra' and m['v']==10
old=m['n']
m.update(m='mltHit',v=6,n='E4：终结技每段攻击倍率额外提高 6 个百分点')
c=F.C[1312]
assert '按初始 3 段显示' in c['notes'][0]
c['notes'][0]='终结技按本次实际段数结算，基础 3 段，战技和我方消耗战技点可增加段数，E1 额外计入敌方目标数（最多 5 段）。'
rep('mlt: "技能倍率", lm:', 'mlt: "技能倍率", mltHit: "每段技能倍率", lm:',2)
rep('0 : D("mlt"); if (ml)', '0 : D("mlt") + (e.hitCount ? e.hitCount * D("mltHit") : 0); if (ml)')
rep('v: num(e.v) / 4.5 * n','v: num(e.v) / 4.5 * n, hitCount: n')
F.finish('第 233 批，开怪弱点、结界减攻和多段倍率',
'<li><b>2026-12-29 · tv 372</b> 按技能和星魂说明，海瑟音结界降低敌人攻击力 15%，战技易伤跟随各敌人的回合。那刻夏秘技按攻击者属性添加弱点（默认关，主动攻击恐惧目标时启用）。米沙四魂每段终结技倍率加 6 个百分点。原配置自动更新，削韧、伤害和生存可能改变。</li>',
'2026-12-29 tv 372（tools/fix372.py）那刻夏弱点、海瑟音结界与战技、米沙 E4。')
p=Path(sys.argv[1])
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX372);'
assert s.count(needle)==1
js='''for (const u of s.units || []) for (const e of u.effects || []) {
      if (+u.tplId === 1410 && e.bk === "skv" && !e.eq) e.count = "own";
      if (+u.tplId === 1312 && e.eq === "e4" && e.note === OLD) { e.note = NEW; e.mode = "mltHit"; e.value = 6; }
    }
    fixTpl(s, TPLFIX372);'''.replace('OLD',json.dumps(old,ensure_ascii=False)).replace('NEW',json.dumps(m['n'],ensure_ascii=False))
p.write_bytes(s.replace(needle,js.replace('\n','\r\n').encode()))
