"""攻击分段表（tv 340）：从官方技能动作配置（ConfigAbility/Avatar/*_Ability.json）里每次攻击的 HitSplitRatio（没有就用 SPHitRatio）读出每个技能打主目标的各段比例。
按 DMG 条目的技能名对到 AvatarSkillConfig 的 SkillTriggerKey（Skill01 / Skill02 / Skill11…），再找动作名里带这个键的 ability；天赋（SkillP01）找名字带 Insert / PassiveAtk 的。
"""
import json, re, sys, os, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import hitlib as H
PAGE, OUT, OFF, ABIL = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]   # 页面、输出 json、官方 ExcelOutput（AvatarSkillConfig / AvatarConfig / TextMapCHS）目录、ConfigAbility/Avatar 目录（DimbreathBot/TurnBasedGameData 的 Config/ConfigAbility/Avatar）
L = open(PAGE, encoding='utf-8').read().split('\n')
s = [l for l in L if re.match(r'\s*const DMG ?=', l)][0]
DMG = json.loads(s[s.index('{'):s.rstrip().rstrip(';').rindex('}') + 1])
T = json.load(open(os.path.join(OFF, 'TextMapCHS.json'), encoding='utf-8'))
asc = [x for x in json.load(open(os.path.join(OFF, 'AvatarSkillConfig.json'), encoding='utf-8')) if x.get('Level') == 1]
ac = {x['AvatarID']: x for x in json.load(open(os.path.join(OFF, 'AvatarConfig.json'), encoding='utf-8'))}
nm = lambda h: T.get(str(h.get('Hash'))) if isinstance(h, dict) else None
cl = lambda x: re.sub(r'（.*?）|\(.*?\)|<[^>]+>', '', x or '').strip()
cache = {}
def abil(f):
    if f not in cache: cache[f] = H.abil(f) if os.path.exists(f) else {}
    return cache[f]
res, miss = {}, []
for tid, ks in DMG.items():
    if not tid.isdigit() or int(tid) not in ac: continue
    base = os.path.basename(ac[int(tid)]['JsonPath']).replace('_Config.json', '')
    for key, e in ks.items():
        if not isinstance(e, dict) or not e.get('n'): continue
        n = cl(e['n']); hit = None; hits7 = []
        for x in asc:
            sid = str(x['SkillID'])
            if not (sid.startswith(tid) and len(sid) == 6 or sid.startswith('11' + tid[1:]) and len(sid) == 7 or sid.startswith('1' + tid) and len(sid) == 7): continue
            if cl(nm(x.get('SkillName'))) == n:
                if len(str(x['SkillID'])) == 7: hits7.append(x)
                elif hit is None: hit = x
        if hits7: hit = hits7[0]   # 强化版（11 开头的 7 位技能 id）优先：页面模板一律按强化版
        if not hit: miss.append((tid, key, n, 'name')); continue
        trig = hit['SkillTriggerKey']; adv = len(str(hit['SkillID'])) == 7
        f = os.path.join(ABIL, '') + (base.replace('Avatar_', 'Avatar_Advanced_') if adv else base) + '_Ability.json'
        A = abil(f)
        if trig and trig.startswith('Skill') and trig != 'SkillP01':
            grp = [L2 for an, L2 in A.items() if ('_' + trig + '_') in an or an.endswith('_' + trig)]
        else:
            grp = [L2 for an, L2 in A.items() if re.search(r'Insert|PassiveAtk|Passive\d*Atk|PassiveSkill', an)]
        if not grp: miss.append((tid, key, n, trig or '?')); continue
        Lh = [z for g in grp for z in g]
        def sp(v): return round(v, 4) if isinstance(v, (int, float)) else None
        main = [sp(v) for a, v, t in Lh if a in ('AbilityTargetEntity',)]
        adj = [sp(v) for a, v, t in Lh if 'Adjoin' in a]
        oth = collections.Counter(a for a, v, t in Lh if a not in ('AbilityTargetEntity',) and 'Adjoin' not in a)
        res.setdefault(tid, {})[key] = {'m': main, 'a': adj, 'o': dict(oth), 'trig': trig, 'g': len(grp)}
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', sum(len(v) for v in res.values()), 'miss', len(miss))
for m in miss[:60]: print('  miss', m)
