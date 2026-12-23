"""tv 362。python -B tools/fix362.py index.html ../data"""
import sys,json
from pathlib import Path
from fixlib import Fix
F=Fix(sys.argv[1],362,sys.argv[2])
# ConfigAbility/Avatar 下对应的 AddModifier 有 LifeTime，目标为全队成员或事件对象。
# Bronya Ultra_PowerUp 有 LifeStepImmediately，其余本批效果在获得当回合不扣。
groups={1101:'ulta ultc zd tech',1210:'th',1217:'e6',1222:'e2',1307:'fd',
        1317:'ky',1502:'ultpen',1512:'plA plC tech',1513:'tmt e4',
        8005:'mj',8006:'mj',8009:'tech',8010:'tech'}
timers={}
for cid,keys in groups.items():
    c=F.C[cid]; rows=[]
    for e in c['eff']+[z for r in c['eid'] for z in r['eff']]:
        if e['y']!='dbuf' or e.get('cnt') or e.get('bk') not in keys.split() or not e.get('d'):continue
        assert e['tg'] in ('evt','team') and not e.get('lse') and not e.get('cnt'),e
        e['cnt']='own'
        if cid!=1101 or e['bk'] not in ('ulta','ultc'):e['skipBorn']=1
        rows.append([e['n'],e['bk'],e['d'],e['tg'],e.get('skipBorn',0)])
    assert set(keys.split())==set(r[1] for r in rows)
    timers[str(cid)]=rows
print(sum(map(len,timers.values())))
F.rep('if (x.cnt) e.count = x.cnt;', '''if (x.cnt) e.count = x.cnt;
      if (x.skipBorn) e.skipBorn = 1;''')
F.rep('const teamT = eff.target === "team" || eff.target === "teamMem";','''// 有独立回合数的全队效果只在施加时分发。普通召唤物由 snapOf 继承主人。
      const perMember = eff.target === "team" && eff.count === "own" && num(eff.duration) > 0;
      const teamT = !perMember && (eff.target === "team" || eff.target === "teamMem");''')
F.rep('let tgs = teamT ? [TEAM0] : onEnemy ?', '''let tgs = perMember ? resolve("allies",src).filter(z => !z.gone && (!z.sm || z.sm.mem)) :
        teamT ? [TEAM0] : onEnemy ?''')
F.rep('if (b.own && ((+src?.tplId === 1306','if (b.own && (eff.skipBorn || (+src?.tplId === 1306')
F.finish('第 224 批，按持有者倒计时',
 '<li><b>2026-12-23 · tv 362</b> 布洛妮娅终结技、阵地和秘技，灵砂二魂、爻光终结技、晴歌、戏浪、同谐与欢愉开拓者的部分限时全队增益分别按持有者回合到期。桂乃芬吞火、藿藿六魂、黑天鹅入场减防、乱破击破易伤等改按实际目标计时。保留全局结界、开关和自定义时长。快慢队友伤害可能变化。</li>',
 '2026-12-23 tv 362（tools/fix362.py）按 AddModifier 目标、LifeTime 与 LifeStepImmediately 区分每名持有者的倒计时。未改共享结界与随机规则。')
p=Path(F.P)
raw=p.read_bytes()
needle=b'fixTpl(s, TPLFIX362);'
code='''for (const u of s.units || []) {
      if (u.kind !== "ally" || u.sm) continue;
      const defs = TPLFIX362[tidOf(u)];
      if (!defs) continue;
      for (const e of u.effects || []) {
        if (e.type !== "dbuf" || (e.eq && !/^e[1-6]$/.test(e.eq)) || e.lsEnd || (e.count && e.count !== "src")) continue;
        const row = defs.find(([n,k,d,t]) => e.note === n && e.bk === k && +e.duration === d && e.target === t);
        if (!row) continue;
        e.count = "own";
        if (row[4]) e.skipBorn = 1;
      }
    }'''
assert raw.count(needle)==raw.count(b'const TPLFIX362 = {};')==1
p.write_bytes(raw.replace(b'const TPLFIX362 = {};',('const TPLFIX362 = '+json.dumps(timers,ensure_ascii=False,separators=(',',':'))+';').encode()).replace(needle,code.replace('\n','\r\n' if b'\r\n' in raw else '\n').encode()))
