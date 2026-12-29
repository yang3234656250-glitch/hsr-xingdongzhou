"""python -B tools/fix370.py index.html （从 tv 369 生成 tv 370）"""
from fixlib import Fix
from pathlib import Path
import sys,json
F=Fix(sys.argv[1],370,None)
rep=F.rep
def rank(cid,r):
    return next(g['eff'] for g in F.C[cid]['eid'] if g['r']==r)
# 由原说明和来源定位旧模板效果，仅改所需字段，保留玩家开关和数值。
patch=[]
jade=rank(1314,6)
dup,=[e for e in jade if e['y']=='count' and e['t']=='atk' and e['aw']=='self']
jade.remove(dup)
patch.append([1314,'e6',dup['n'],None])
for r,n in [(1,1),(6,2)]:
    rows=[e for e in rank(1321,r) if e['tg']=='$ally']
    assert len(rows)==n
    for e in rows:
        e['tg']='dlp'
        patch.append([1321,'e'+str(r),e['n'],dict(target='dlp')])
for r,n in [(0,3),(1,1)]:
    rows=[e for e in (rank(1412,r) if r else F.C[1412]['eff']) if e['t']=='cntUp' and e.get('tg')=='skpick']
    assert len(rows)==n
    for e in rows:
        e['tg']='st:军功'
        patch.append([1412,'e1' if r else '',e['n'],dict(target='st:军功')])
# 施放终结技时先给出军功再结算 +2，令跨门槛事件能够解析持有者。
effects=F.C[1412]['eff']
a,b=effects[3:5]
assert a['t']==b['t']=='ult' and a['y']=='count' and b['sn']=='军功'
effects[3:5]=[b,a]
rep('    const stateBuffs = {','''    const stateBuffs = {
      1315: { jm: "绝命对峙", e4: "绝命对峙", jmdr: "绝命对峙" },''')
rep('if (linked && (eff.trigger === "ult" || eff.trigger === "start"))','if (linked && (eff.trigger === "ult" || eff.trigger === "start" || (linked === "绝命对峙" && eff.trigger === "skill")))')
rep('      delete u.st[k];','''      const previous = u.st[k];
      delete u.st[k];
      if (k === "军功" && u.gone && +byId[previous.by]?.tplId === 1412) byId[previous.by].lostMerit = u.id;
      if (k === "绝命对峙" && +u.tplId === 1315) {
        for (const z of U) if (z.kind === "enemy" && z.st?.["嘲讽"]?.by === u.id) endSt(z,"嘲讽");
      }''')
rep('      const hadMv = !!(eff.mv && tg.st[k]);','''      if (k === "军功" && +src?.tplId === 1412 && src.lostMerit) {
        if (eff.trigger === "ult" && src.lostMerit !== tg.id) subCnt(src, num(src.cnt));
        delete src.lostMerit;
      }
      const hadMv = !!(eff.mv && tg.st[k]);''')
rep('if (eff.type === "summon") { if (!(eff.nr && tg.sm && !tg.gone)) summonOn(tg, src, srcColor); continue; }','''if (eff.type === "summon") {
          const mazeDragon = +src?.tplId === 1407 && eff.trigger === "start" && tg.sm?.key === "dragon" && tg.gone;
          if (!(eff.nr && tg.sm && !tg.gone)) summonOn(tg, src, srcColor);
          if (mazeDragon && !tg.gone) for (const e of fx(src,"ult"))
            if (e.eq === "e2" && e.type === "advance" && e.target === "self") apply(e,src,srcColor);
          continue;
        }''')
F.finish('第 231 批，充能、持有者与对峙结束',
'<li><b>2026-12-29 · tv 370</b> 按天赋、星魂与秘技描述，翡翠六魂不重复充能，波提欧对峙结束同步解除嘲讽和关联增益。大丽花星魂跟随共舞者，刻律德菈爵位跟随军功持有者，遐蝶二魂秘技召唤死龙时本人行动提前。旧配置自动更新，追击次数、行动顺序和伤害可能改变。</li>',
'2026-12-29 tv 370（tools/fix370.py）翡翠、波提欧、大丽花、遐蝶和刻律德菈。')
p=Path(sys.argv[1])
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX370);'
assert s.count(needle)==1
js='''const updates = '''+json.dumps(patch,ensure_ascii=False)+''';
    for (const u of s.units || []) {
      if (!Array.isArray(u.effects) || u.sm) continue;
      for (const [id, tag, note, changes] of updates) if (+u.tplId === id) {
        const match = e => (e.eq || "") === tag && e.note === note;
        if (!changes) u.effects = u.effects.filter(e => !match(e));
        else for (const e of u.effects) if (match(e)) Object.assign(e, changes);
      }
      if (+u.tplId === 1412) {
        const a = u.effects.findIndex(e => !e.eq && e.note === "终结技：获得 2 点充能");
        const b = u.effects.findIndex(e => !e.eq && e.trigger === "ult" && e.stKey === "军功");
        if (a >= 0 && b > a) u.effects.splice(a,0,u.effects.splice(b,1)[0]);
      }
    }'''
p.write_bytes(s.replace(needle,js.replace('\n','\r\n').encode()))
