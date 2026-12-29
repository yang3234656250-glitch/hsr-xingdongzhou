"""python -B tools/fix373.py index.html （从 tv 372 生成 tv 373）"""
from fixlib import Fix
from pathlib import Path
import sys,json
F=Fix(sys.argv[1],373,None)
rep=F.rep
patch=[]
for cid,key in [(1006,'qx'),(1225,'zz')]:
    c=F.C[cid]
    for e in c['eff']+[e for g in c['eid'] for e in g['eff']]:
        if e.get('bk')==key and not e.get('cnt'):
            assert e['m']=='defRed' and e['tg'] in ('evt','ehit')
            e['cnt']='own'
            patch.append([cid,e['n'],{'count':'own'}])
assert len(patch)==3
for e in F.C[1314]['eff']:
    if e['y']=='hpcost' and e.get('ns')=='收债人':
        e['aw']='others'
    elif e['t']=='aTurn' and e.get('as')=='收债人':
        e['aw']='all'
    else:continue
    patch.append([1314,e['n'],{'allyWho':e['aw']}])
assert len(patch)==6
rep('      if (k === "军功" && u.gone', '''      if (k === "收债人" && +byId[previous.by]?.tplId === 1314) {
        const jade = byId[previous.by];
        u.buffs = u.buffs.filter(b => b.key !== jade.id+":szr" && b.key !== jade.id+":rx:drx");
        if (jade.force?.collector === u.id) jade.force = null;
      }
      if (k === "军功" && u.gone''')
rep('n: Math.round(v) } : null; continue; }','''n: Math.round(v) } : null;
          if (tg.force && +tg.tplId === 1314 && eff.trigger === "skill" && eff.mode === "basic") {
            const holder = U.find(z => !z.gone && z.st?.["收债人"]?.by === tg.id);
            if (holder) tg.force.collector = holder.id;
          }
          continue;
        }''')
rep('          const kSrc = eff.ownK', '''          if (+src?.tplId === 1314 && tg === src && eff.bk === "szr") continue;
          const kSrc = eff.ownK''')
rep('    const applyIn = (eff, src, srcColor) => {','''    const applyIn = (eff, src, srcColor) => {
      // 本人直接持有收债人时由 aTurn 计层，E6 只补另一位持有者的情形。
      if (+src?.tplId === 1314 && eff.eq === "e6" && eff.trigger === "turn" &&
          (eff.bk === "dp" || eff.bk === "dpa") && hasSt(src,"收债人")) return;''')
rep('      const f = u.force && u.force.n > 0 ? u.force : null;\n      if (f) f.n--;',
    '      const f = u.force && (u.force.n > 0 || (u.force.collector && byId[u.force.collector]?.st?.["收债人"]?.by === u.id)) ? u.force : null;\n      if (f && f.n > 0) f.n--;')
F.finish('第 234 批，减防刷新与收债人自身结算',
'<li><b>2026-12-29 · tv 373</b> 银狼缺陷、忘归人减防在不同触发方式之间刷新时保持按目标回合计数。按战技说明，翡翠选自己为收债人时不加速、不扣血，当品每次只结算一份。提前解除收债人时同步取消关联效果。旧配置自动更新。</li>',
'2026-12-29 tv 373（tools/fix373.py）缺陷、忘归人减防的刷新，翡翠自选与提前解除。')
p=Path(sys.argv[1])
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX373);'
assert s.count(needle)==1
p.write_bytes(s.replace(needle,('const rows = '+json.dumps(patch,ensure_ascii=False)+'; for (const u of s.units || []) for (const [cid,note,changes] of rows) if (+u.tplId === cid) for (const e of u.effects || []) if (e.note === note) Object.assign(e,changes);').encode()))
