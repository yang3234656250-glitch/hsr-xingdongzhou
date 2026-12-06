"""敌人第 17 批（2026-12-05 晚，每日敌人任务，tv 285：B1 要迁移已放上去的敌人卡的出招表）。
用法：python3 -I tools/enemy17.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup HardLevelGroup TextMapCHS）

A. 新敌人 1 个：官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条。
   按 MonsterID 签名（速度 / 弱点 / 韧性 / 开局延迟 / 技能）扫历战余响（StageType Cocoon）和深渊（Challenge）用到的配置，
   只有 不死神实•幻胧 的历战余响版 8015021 和 MON 模板（主线 8015020）不同：开局延迟 InitialDelayRatio 1（主线 0.5 = 开局行动延后 50%）、
   攻击 18（主线 15）；技能（12 个主动 + 2 个无名）名字 / 标签 / 被打回能 / 参数 / 阶段逐个相同。
   按“同名不同形态要分开”加「不死神实•幻胧（历战余响）」（后缀和 可可利亚，虚妄之母（历战余响）等一样），复制主线模板（技能下标、出招表、阶段 ph、倍率 x 不变），
   改 a 18、去掉 d。追加在 MON.m 末尾（STG 按下标引用 MON.m，不能插在中间）。
B1. 模板默认出招里混进了被动天赋：官方 SkillTypeDesc 是“天赋”、SkillTag 是「强化」/「召唤」的技能（tv 191 只处理了 SkillTag「天赋」的）以前在 k / q 里，
   敌人轮到它时什么也不做（不打人、白白空过一回合）。9 个（5 个模板）：
     可可利亚（完整）【愈寒愈烈】、托帕幻象【愈寒愈烈】、可可利亚（幻象）【愈寒愈烈】【雪国后盾】、无望冽风的幻灭者【愈寒愈烈】【雪国后盾】、
     杰帕德（完整）【支援】×3（“阶段开始时，立即召唤……”）——挪到 p（天赋），从 k / q 去掉。tools/monlib.py 的 build 已按“类型或标签是天赋”判断，新加的敌人不会再有。
   迁移 fixTpl285：已经放上去的这 5 种敌人卡，u.seq 去掉这几个下标（去掉后为空就不动）。
B2. 敌人等级 r：云骑幻象、隐秘的行刺者 E → M。模板的技能 / 速度 / 弱点取自官方 800201018（模板 8002010）/ 202201003、202201005（模板 2022010），
   这两个官方模板 Rank 都是 MinionLv2（monlib.RK 记成 M）；以前的 E 取自同名但技能不同的配置（800304014 蚕食者之影那套、202301007 震击那套）。
   等级只影响“精英级别及以上”的判断（乱破行迹忍法帖•魔天 eltOnly、大黑塔【解读】转移优先精英 / 首领）。
B3. 核对无误（不改）：按“名字相同 + 主动技能列表一致”的官方配置核对全部模板的被打回能 sp / 标签 t，只有 可可利亚，虚妄之母 的【裂魂寒流】
   和 1005011（sp 15）不同；MON 模板整套（倍率 3.5 / 9.5 / 2.5、sp 20）都是 1005010 的，和它一致，不改。
（2026-12-05 晚推不上仓库，2026-12-06 每日校对按项目文档转录合回。）
"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, num

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
TV = 285
s, crlf = page(P)
assert '敌人第 17 批' not in s, '已经跑过'
assert f'if (s.tv >= {TV - 1}) return;' in s and f'if (s.tv >= {TV}) return;' not in s, f'页面 tv 不是 {TV - 1}'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
M = Mon(D)


def tpl(name):
    r = [m for m in MON['m'] if m['n'] == name]; assert len(r) == 1, name; return r[0]


def T(h): return M.T(h)


# ---------- A. 不死神实•幻胧（历战余响） ----------
assert not any(m['n'] == '不死神实•幻胧（历战余响）' for m in MON['m'])
base = tpl('不死神实•幻胧')
a, b = M.MC[8015020], M.MC[8015021]
assert M.name(8015020) == M.name(8015021) == '不死神实•幻胧'
ta, tb = M.MT[a['MonsterTemplateID']], M.MT[b['MonsterTemplateID']]
assert (M.V(ta, 'InitialDelayRatio', 1), M.V(tb, 'InitialDelayRatio', 1)) == (0.5, 1)
assert ta['Rank'] == tb['Rank'] == 'BigBoss'
sa, sb = M.stats(8015020), M.stats(8015021)
assert (base['a'], base['h'], base['tn'], base['d'], base['s'], base['w'], base['r']) == (sa['a'], sa['h'], sa['tn'], 0.5, num(M.rawspd(a)), '雷风虚', 'B'), base
assert num(M.rawspd(b)) == base['s'] and b.get('StanceWeakList') == a.get('StanceWeakList') and sb['tn'] == sa['tn'] and sb['h'] == sa['h'] and sb['a'] == 18 and sa['a'] == 15, (sa, sb)
la, lb = a['SkillList'], b['SkillList']
assert len(la) == len(lb) == 14
for x, y in zip(la, lb):
    ka, kb = M.MS[x], M.MS[y]
    assert y - x == 100, (x, y)
    for f in ('SkillTypeDesc', 'SkillTag', 'SkillName'):
        assert T(ka.get(f)) == T(kb.get(f)), (x, f)
    assert M.desc(ka) == M.desc(kb) and M.V(ka, 'SPHitBase', 0) == M.V(kb, 'SPHitBase', 0) and ka.get('PhaseList') == kb.get('PhaseList'), x
    pa = [p['Value'] for p in ka.get('ParamList') or []]; pb = [p['Value'] for p in kb.get('ParamList') or []]
    assert pa == pb or (T(ka.get('SkillName')) is None and pa[:1] == pb[:1]), (x, pa, pb)   # 最后一个无名技能参数 [1.35, 2] / [1.35]，不在模板里
assert [SK[i]['n'] for i in base['k']] == [T(M.MS[x]['SkillName']) for x in la if T(M.MS[x].get('SkillName'))]
new = json.loads(json.dumps(base))
new['n'] = '不死神实•幻胧（历战余响）'; new['a'] = sb['a']; del new['d']
MON['m'].append(new)

# ---------- B1. 被动天赋（SkillTypeDesc 天赋）从出招表去掉 ----------
B1 = {'可可利亚（完整）': ['愈寒愈烈'], '托帕幻象': ['愈寒愈烈'], '可可利亚（幻象）': ['愈寒愈烈', '雪国后盾'],
      '无望冽风的幻灭者': ['愈寒愈烈', '雪国后盾'], '杰帕德（完整）': ['支援', '支援', '支援']}
byname = {}
for mid in M.MC: byname.setdefault(M.name(mid), []).append(mid)
MF = {}
for nm, want in B1.items():
    m = tpl(nm)
    idx = [i for i in m['k'] if SK[i]['n'] in want]
    assert sorted(SK[i]['n'] for i in idx) == sorted(want), (nm, idx)
    kinds = set()
    for mid in byname[nm]:
        for sid in M.MC[mid].get('SkillList', []):
            sk = M.MS.get(sid)
            if sk and T(sk.get('SkillName')) in want: kinds.add((T(sk.get('SkillTypeDesc')), T(sk.get('SkillTag'))))
    assert kinds and all(t == '天赋' for t, _ in kinds), (nm, kinds)
    m['k'] = [i for i in m['k'] if i not in idx]
    m['q'] = [i for i in m['q'] if i not in idx]
    assert m['k'] and m['q'] and 'ph' not in m
    m['p'] = (m.get('p') or []) + [i for i in idx if i not in (m.get('p') or [])]
    MF[nm] = idx
# 全部模板复查：主动技能里不再有官方类型 / 标签是天赋的（按同名配置判断，同名配置里有主动版本的不算）
for m in MON['m']:
    mids = byname.get(m['n'], [])
    for i in m.get('k', []):
        ks = {(T(M.MS[sid].get('SkillTypeDesc')), T(M.MS[sid].get('SkillTag'))) for mid in mids for sid in M.MC[mid].get('SkillList', []) if M.MS.get(sid) and T(M.MS[sid].get('SkillName')) == SK[i]['n']}
        assert not ks or not all(a == '天赋' or b == '天赋' for a, b in ks), (m['n'], SK[i]['n'])

# ---------- B2. 等级 ----------
for nm, mids, tid in (('云骑幻象', [800201018], 8002010), ('隐秘的行刺者', [202201003, 202201005], 2022010)):
    m = tpl(nm); assert m['r'] == 'E', m
    for mid in mids:
        mc = M.MC[mid]
        assert M.name(mid) == nm and mc['MonsterTemplateID'] == tid and M.MT[tid]['Rank'] in ('Minion', 'MinionLv2')   # monlib.RK：两种都是 M
        assert [T(M.MS[x]['SkillName']) for x in mc['SkillList'] if M.MS.get(x) and T(M.MS[x].get('SkillName')) and '天赋' not in (T(M.MS[x].get('SkillTypeDesc')), T(M.MS[x].get('SkillTag')))] == [SK[i]['n'] for i in m['k']]
        assert num(M.rawspd(mc)) == m['s']
    m['r'] = 'M'

# ---------- B3. 核对（不改） ----------
m = tpl('可可利亚，虚妄之母'); assert SK[106]['n'] == '裂魂寒流' and SK[106]['sp'] == 20 and m['x']['105'] == [3.5, 3.5, 1]
assert M.V(M.MS[100501002], 'SPHitBase', 0) == 20 and M.V(M.MS[100501102], 'SPHitBase', 0) == 15 and M.ratios(M.MS[100501001], '单攻')[0] == 3.5

print('A 幻胧（历战余响） / B1', MF, '/ B2 ok')
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


import re
a = re.search(rf'  // tv {TV - 1}：', s); assert a
s = s[:a.start()] + (f'  // tv {TV}：敌人第 17 批：模板默认出招里混进的被动天赋（官方类型“天赋”、标签强化 / 召唤）去掉（tools/enemy17.py）。只改已经放上去的这几种敌人卡的出招表 u.seq\n'
    f'  const MONFIX{TV} = ' + json.dumps(MF, ensure_ascii=False) + ';\n'
    f'  function fixTpl{TV}(s) {{ for (const u of s.units || []) {{ const d = u.kind === "enemy" && u.mon ? MONFIX{TV}[u.mon] : null; if (!d || !Array.isArray(u.seq)) continue; '
    'const q = u.seq.filter(i => !d.includes(num(i))); if (q.length && q.length !== u.seq.length) u.seq = q; } }\n') + s[a.start():]
rep(f'if (s.tv >= {TV - 1}) return;', f'if (s.tv >= {TV}) return;')
rep(f'fixTpl{TV - 1}(s); }} finally {{ S = keep; }} s.tv = {TV - 1}; return; }}', f'fixTpl{TV - 1}(s); if (!(s.tv >= {TV})) fixTpl{TV}(s); }} finally {{ S = keep; }} s.tv = {TV}; return; }}')
rep(f'    fixTpl{TV - 1}(s);\n    s.tv = {TV - 1};', f'    fixTpl{TV - 1}(s);\n    fixTpl{TV}(s);\n    s.tv = {TV};')
rep(f'if (!(S.tv >= {TV - 1})) {{ migrateTpl(S);', f'if (!(S.tv >= {TV})) {{ migrateTpl(S);')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok tv', TV)
