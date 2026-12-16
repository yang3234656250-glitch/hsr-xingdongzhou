"""敌人第 27 批（2026-12-15 晚，每日敌人任务，没改 tv：只改 MON 数据，没有新字段、没有存档字段，不用迁移）。
用法：python3 -I tools/enemy27.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup StageConfig TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig）

A. 官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条。
   这次新扫的范围：官方关卡里用到的敌人的 SummonIDList（被召唤的敌人，以前按“官方关卡用到”的规则没扫到），
   名字相同、技能名集合和同名模板都不同的。先做当期深渊首领召唤的 6 个（同名不同形态，新名字带召唤者）：
   - 至黑之剑，盗火行者（当期混沌回忆「物竞天择」「漆黑残响」/ 虚构叙事「取象为文」）召唤的【残破容器】：
     4032020（混沌回忆 4034010 等召唤：速度 0、韧性 180、弱点冰雷量；天赋 为我祷咏 / 为我设奠）→「残破容器（至黑之剑）」；
     4032024（虚构叙事 4034014 召唤：速度 140，倍率 1.6 / 1，天赋原文较短）→「残破容器（至黑之剑·虚构叙事）」。
     MON 原来的「残破容器」是 末日歧途的盗火者 / ？？？ 那套（堕击 / 归于死火 / 听吾咏唱 / 赴吾祭奠）。
   - 勾魂摄魄的支配者（当期末日幻影「支配遗忘」）【唤声灵形】的召唤列表 800302201 / 800301201 / 300301401 / 301301201：
     外宇宙之冰 / 外宇宙之炎 / 惊梦剧团的十七分熟 / 忆域迷因「狂怒褪去之壳」，名字后加“（勾魂摄魄的支配者）”。
     官方 StanceWeakList 是空的（游戏里弱点可能由关卡另给，看不出），按“没有弱点资料”不写 w；
     DamageTypeResistance 只列了 5 种属性，按第 23 批的规则不写 rs（存疑，记进清单）。
   字段照 monlib.build（同第 21 / 22 批），蓄力点名招紧跟（爆发炉灶 → 烈焰爆炒、哀哭如风悲鸣 → 痛恶如刺剔骨），
   和已有同名同原文技能的附加字段一致时照抄。
B1. 「所有或一无所有」：模板的技能只有【运数莫测】“不会受到伤害……”，官方只有 8032030（诡弈砂金 / 金色通行魔召唤）是这套技能：
   韧性 0、生命 46.5；MON 原来的韧性 90 / 生命 232.5 取自技能不同的 8032033（孤注一掷的掷骰者召唤的【投注】那种）。改成 8032030 的。
B2. 「残破容器」的关卡速度版本 v [100, 135, 140] 里的 140 只来自 4032024（技能不同，见 A），去掉。
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 27 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
assert len(MON['m']) == 505 and len(SK) == 1438, (len(MON['m']), len(SK))
M = Mon(D); T = M.T; L = M.L
NM0 = len(MON['m'])

# ---- A0：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    assert max(x[k] for x in L(f)) == v, f

USED = collections.defaultdict(set)
for st in L('StageConfig'):
    for w in st.get('MonsterList', []):
        for v in w.values():
            if isinstance(v, int): USED[v].add((st['StageID'], st.get('StageType')))
clean = lambda x: re.sub(r'<[^>]+>', '', x or '')
EXTRA = ('n', 't', 'sp', 'd')


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def names(m): return {SK[i]['n'] for i in m.get('k', []) + m.get('p', []) if SK[i]['n']}


def offn(mid): return {clean(T(M.MS[x]['SkillName'])) for x in M.MC[mid]['SkillList'] if M.MS.get(x) and T(M.MS[x].get('SkillName'))}


def summoners(mid): return {M.name(b) for b in USED if b in M.MC and mid in (M.MC[b].get('SummonIDList') or [])}


# (MonsterID, 官方名字, 新名字, 召唤者, qfix)
NEW = [(4032020, '残破容器', '残破容器（至黑之剑）', '至黑之剑，盗火行者', []),
       (4032024, '残破容器', '残破容器（至黑之剑·虚构叙事）', '至黑之剑，盗火行者', []),
       (800301201, '外宇宙之冰', '外宇宙之冰（勾魂摄魄的支配者）', '勾魂摄魄的支配者', []),
       (800302201, '外宇宙之炎', '外宇宙之炎（勾魂摄魄的支配者）', '勾魂摄魄的支配者', []),
       (300301401, '惊梦剧团的十七分熟', '惊梦剧团的十七分熟（勾魂摄魄的支配者）', '勾魂摄魄的支配者', [('爆发炉灶', '烈焰爆炒')]),
       (301301201, '忆域迷因「狂怒褪去之壳」', '忆域迷因「狂怒褪去之壳」（勾魂摄魄的支配者）', '勾魂摄魄的支配者', [('哀哭如风悲鸣', '痛恶如刺剔骨')])]
for mid, base, nm, boss, qfix in NEW:
    assert M.name(mid) == base and not any(m['n'] == nm for m in MON['m']), nm
    assert boss in summoners(mid), (mid, summoners(mid))
    same = [names(m) for m in MON['m'][:NM0] if re.sub(r'（[^（）]*）$', '', m['n']) == base]   # 同名模板（含带后缀的）
    assert same and offn(mid) - {''} not in same, nm   # 同名模板有，但技能集合和原有同名模板都不同（两种残破容器技能名相同、原文和数值不同；魔王爪牙 / 时间刺客 / 小队生命刺客 是别的名字，技能名同 4032020）
    n0 = len(SK)
    o = M.build(MON, mid, nm, qfix=qfix)
    if not o.get('w'): o.pop('w', None)   # 官方 StanceWeakList 为空 = 没有弱点资料（同其他这类模板）
    for i in o['k'] + o.get('p', []):   # 已有同名同原文（含标签）技能的附加字段照抄（全部一致才抄）
        same = [k for j, k in enumerate(SK) if j < n0 and all(k[f] == SK[i][f] for f in ('n', 't', 'd'))]
        ex = {json.dumps({f: v for f, v in k.items() if f not in EXTRA}, sort_keys=True, ensure_ascii=False) for k in same}
        if len(ex) == 1:
            for f, v in json.loads(ex.pop()).items(): SK[i][f] = v
        elif len(ex) > 1: raise SystemExit(f'附加字段不一致 {nm} {SK[i]["n"]} {ex}')
    MON['m'].append(o)
    print('A', nm, {k: v for k, v in o.items() if k not in ('k', 'p', 'q')},
          'k', [(SK[i]['n'], SK[i]['t'], SK[i]['sp'], {f: v for f, v in SK[i].items() if f not in EXTRA}) for i in o['k']],
          'p', [SK[i]['n'] for i in o.get('p', [])], 'q', [SK[i]['n'] for i in o['q']])

c1 = tpl('残破容器（至黑之剑）'); c2 = tpl('残破容器（至黑之剑·虚构叙事）')
assert c1['s'] == 0 and c1['tn'] == 180 and c1['w'] == '冰雷量' and c1['k'] and 'x' not in c1, c1
assert c2['s'] == 140 and c2['tn'] == 180 and c2['w'] == '冰雷量', c2
assert [SK[i]['n'] for i in c1['q']] == ['共祭•亡死的黑云', '共祭•将尽的命数'] and [SK[i]['n'] for i in c1['p']] == ['为我祷咏', '为我设奠']
f1 = tpl('外宇宙之冰（勾魂摄魄的支配者）'); assert f1['s'] == 100 and f1['tn'] == 300 and 'w' not in f1 and f1['r'] == 'E'
assert [SK[i]['n'] for i in f1['q']] == ['叹息之寒', '霜晶凝华', '永冬之雨', '叹息之寒', '碎冰裂寒'], [SK[i]['n'] for i in f1['q']]
f2 = tpl('外宇宙之炎（勾魂摄魄的支配者）'); assert f2['s'] == 144 and f2['tn'] == 300 and 'w' not in f2
assert [SK[i]['n'] for i in f2['q']] == ['咆哮之火', '炎华爆燃', '净炎之雨', '熔聚', '轰炸前兆', '火炽轰炸']
f3 = tpl('惊梦剧团的十七分熟（勾魂摄魄的支配者）'); assert f3['s'] == 120 and f3['tn'] == 300 and 'w' not in f3
assert [SK[i]['n'] for i in f3['q']] == ['大力颠勺', '旋风翻锅', '爆发炉灶', '烈焰爆炒'] and [SK[i]['n'] for i in f3['p']] == ['厨房事故', '火炼佳肴', '猛火炉灶']
f4 = tpl('忆域迷因「狂怒褪去之壳」（勾魂摄魄的支配者）'); assert f4['s'] == 100 and f4['tn'] == 300 and 'w' not in f4
assert [SK[i]['n'] for i in f4['q']] == ['怀恨礼', '哀哭如风悲鸣', '痛恶如刺剔骨', '宿怨如浪翻涌'], [SK[i]['n'] for i in f4['q']]
for m in (c1, c2, f1, f2, f3, f4): assert 'ph' not in m and 'rs' not in m and 'd' not in m

# ---- B1：「所有或一无所有」按 8032030 ----
g = tpl('「所有或一无所有」')
assert [SK[i]['n'] for i in g.get('k', []) + g.get('p', [])] == ['运数莫测'] and g['tn'] == 90 and g['h'] == 232.5 and 'w' not in g, g
cand = [x for x in M.MC if M.name(x) == '「所有或一无所有」' and offn(x) == {'运数莫测'}]
assert cand == [8032030], cand
st = M.stats(8032030); assert st['tn'] == 0 and st['h'] == 46.5 and st['a'] == g['a'] and M.rawspd(M.MC[8032030]) == g['s'], st
assert not M.MC[8032030].get('StanceWeakList')
assert M.desc(M.MS[M.MC[8032030]['SkillList'][0]]).startswith('不会受到伤害')
assert M.stats(8032033)['tn'] == 90 and M.stats(8032033)['h'] == 232.5   # 原来的数取自这里（技能【投注】）
g['tn'] = 0; g['h'] = 46.5

# ---- B2：「残破容器」的 v 去掉 140 ----
b = tpl('残破容器'); assert b['v'] == [100, 135, 140], b.get('v')
spd = collections.defaultdict(set)
for x in M.MC:
    if M.name(x) == '残破容器': spd[num_ := round(M.rawspd(M.MC[x]), 4)].add(frozenset(offn(x)))
assert spd[140] == {frozenset(offn(4032024))} and frozenset(names(b)) not in spd[140], spd[140]
assert all(frozenset(names(b)) in spd[v] for v in (100, 135)), spd
b['v'] = [100, 135]

assert len(MON['m']) == NM0 + 6
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]

li = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + li + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 27 批')
