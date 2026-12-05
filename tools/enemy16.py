"""敌人第 16 批（2026-12-04 晚，每日敌人任务，没改 tv：只改 MON 数据，没有新字段，敌人卡不用迁移）。
用法：python3 -I tools/enemy16.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
（2026-12-05 每日校对按项目文档「敌人任务-2026-12-04-敌人第16批-未推送补丁」合回仓库：index.html 直接取自 claude.ai 页面第 428 版的 MON 行和更新日志，这个脚本按文档原样转录，没有重跑。）

A. 新敌人 0 个：官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条，
   MON 没有的名字仍只有 灵魂（3012033）、命运的大手 /（紧握）（等用户定）。

B. 敌人伤害倍率 / 攻击生命审计：tools/build_monstat.py 给同名敌人“取最常见的一组 (攻击, 生命, 技能列表)”，并按技能名字把第一个同名技能的倍率给所有同名技能，
   没有检查那组配置的技能和模板对不对得上。按“名字相同 + 主动技能名字列表和模板 k 完全一致”的官方配置逐个技能核对 MON.m[].x / a / h，
   对不上的（不含已知存疑：官方描述为空的重复技能、按【黑潮同步率】的固定伤害、衰亡伤害、残破容器拼起来的模板）：
B1. 杰帕德（k = 一意之拳 / 霜之惩击 / 戍卫气场 / 极寒瀑流 / 围攻打援 = 官方模板 1004020，19 个配置里 18 个）：
    a / h / x 以前取自 杰帕德（末日幻影）1004026（霜之惩击 3.6、没有极寒瀑流、生命 2790）。改成 1004020：霜之惩击 4.5（100402002）、极寒瀑流 3.5（100402004）、
    生命 1023（1004020 本身和 100402002 / 008 / 013，匹配配置里最常见）；攻击 18 不变。
B2. 忆域迷因「狂怒褪去之壳」（k 含 怒叱如雷轰鸣 = 3013010 / 3013011，12 个配置）：x 以前取自没有怒叱如雷轰鸣的 3013012（怀恨礼 2.8、宿怨如浪翻涌 1.5、痛恶如刺剔骨 1.4）。
    改成 怀恨礼 3（301301001）、宿怨如浪翻涌 1.8（301301003）、痛恶如刺剔骨 2 × 3 段（301301004 [2, 3]）。
B3. 蚕食者之影（错误）（8003041）：第 3 个【黄金年代的解放】（MON.sk 873，官方 800304108，原文“造成伤害的次数与自身剩余【追忆刻度】层数一致”）参数是 [3]，
    以前按名字拿了第 1 个（800304105）的 4。改成 3。
B4. 颁赐者，千军首，天谴之矛（k = 受征伐者皆见灾殃 / 殊死御侮皆临荣光 / 天谴降 / 畏怖溃军皆成铠仗 = 4014020）：天谴降，皆奠纷争昂藏（MON.sk 558）以前是 6，
    取自常胜军那一版（4014021 的 401402103，原文“控制【兵戈扰攘的常胜军】……场上每有一个【被征服者】……”）。改成 4014020 自己的 401402003 第 1 个参数 0.9
    （和（完整）0.75、迈德漠斯 0.4 一样按 build_monstat 的规则取第 1 个参数；原文“基于其生命上限百分比”，不是攻击力倍率，仍记在差异清单“按生命值算不准”）。
只在开了“敌人伤害扣我方生命值”（倍率 / 攻击）或“我方伤害扣敌人生命值”（生命值）时有影响；两个开关都关着时行动轴完全不变。
"""
import sys, json, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 16 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
SK = MON['sk']
M = Mon(D)


def tpl(name):
    r = [m for m in MON['m'] if m['n'] == name]; assert len(r) == 1, name; return r[0]


def acts(mid):
    out = []
    for sid in M.MC[mid].get('SkillList', []):
        sk = M.MS.get(sid)
        if sk and M.T(sk.get('SkillName')) and not (M.T(sk.get('SkillTypeDesc')) == '天赋' or M.T(sk.get('SkillTag')) == '天赋'):
            out.append((sid, sk))
    return out


def matched(m, base=None):
    """名字相同、主动技能名字列表和 MON 模板 k 一致的官方配置"""
    names = [SK[i]['n'] for i in m['k']]
    return [mid for mid in M.MC if M.name(mid) == (base or m['n']) and [M.T(sk['SkillName']) for _, sk in acts(mid)] == names]


def offx(m, mids):
    """按位置算每个主动技能的倍率，返回 {MON.sk 下标: Counter(倍率)}"""
    out = collections.defaultdict(collections.Counter)
    for mid in mids:
        for j, (sid, sk) in enumerate(acts(mid)):
            out[m['k'][j]][json.dumps(M.ratios(sk, M.T(sk.get('SkillTag'))))] += 1
    return out


def ratio(sid):
    sk = M.MS[sid]; return M.ratios(sk, M.T(sk.get('SkillTag')))


# B1 杰帕德
m = tpl('杰帕德'); g = matched(m)
assert len(g) == 19 and sum(1 for x in g if M.MC[x]['MonsterTemplateID'] == 1004020) == 18, g
assert (m['a'], m['h'], m['x']) == (18, 2790, {'423': [3, 3, 1], '424': [3.6, 3.6, 1]}), m
assert [SK[i]['n'] for i in (423, 424, 426)] == ['一意之拳', '霜之惩击', '极寒瀑流'] and m['k'][3] == 426
ox = offx(m, [x for x in g if M.MC[x]['MonsterTemplateID'] == 1004020])
assert all(len(c) == 1 for c in ox.values()), ox
assert ratio(100402002) == [4.5, 4.5, 1] and ratio(100402004) == [3.5, 3.5, 1] and ratio(100402001) == [3, 3, 1]
assert ratio(100402602) == [3.6, 3.6, 1]   # 以前的 3.6 来自 1004026（末日幻影）
ah = collections.Counter((M.stats(x)['a'], M.stats(x)['h']) for x in g)
assert ah.most_common(1)[0] == ((18, 1023), 4) and (M.stats(1004020)['a'], M.stats(1004020)['h']) == (18, 1023), ah
assert (M.stats(1004026)['a'], M.stats(1004026)['h']) == (18, 2790)
m['h'] = 1023
m['x'] = {'423': [3, 3, 1], '424': [4.5, 4.5, 1], '426': [3.5, 3.5, 1]}

# B2 忆域迷因「狂怒褪去之壳」
m = tpl('忆域迷因「狂怒褪去之壳」'); g = matched(m)
assert sorted({M.MC[x]['MonsterTemplateID'] for x in g}) == [3013010, 3013011] and len(g) == 12, g
assert m['x'] == {'708': [2.8, 2.8, 1], '710': [1.5, 1.5, 1], '711': [1.4, 1.4, 3]}, m['x']
ox = offx(m, g)
want = {'708': [3, 3, 1], '710': [1.8, 1.8, 1], '711': [2, 2, 3]}
for k, v in want.items(): assert list(ox[int(k)]) == [json.dumps(v)], (k, ox[int(k)])
assert ratio(301301201) == [2.8, 2.8, 1] and ratio(301301203) == [1.5, 1.5, 1]   # 以前的值来自 3013012（没有怒叱如雷轰鸣）
m['x'] = want

# B3 蚕食者之影（错误）
m = tpl('蚕食者之影（错误）')
assert m['k'] == [865, 866, 867, 871, 870, 873, 874] and m['x']['873'] == [4, 4, 1], m
d = M.desc(M.MS[800304108]); assert d.startswith(SK[873]['d'].rstrip('…')[:60]) and '造成伤害的次数与自身剩余【追忆刻度】层数一致' in d, d
assert [sid for sid, _ in acts(8003041)][5] == 800304108 and ratio(800304108) == [3, 3, 1]
m['x']['873'] = [3, 3, 1]

# B4 颁赐者，千军首，天谴之矛
m = tpl('颁赐者，千军首，天谴之矛'); g = matched(m)
assert sorted({M.MC[x]['MonsterTemplateID'] for x in g}) == [4014020, 4014022] and m['x'] == {'558': [6, 6, 1]} and m['h'] == M.stats(4014020)['h'], (g, m['x'])
ox = offx(m, [x for x in g if M.MC[x]['MonsterTemplateID'] == 4014020]); assert list(ox[558]) == [json.dumps([0.9, 0.9, 1])], ox[558]
assert ratio(401402003) == [0.9, 0.9, 1] and ratio(401402103) == [6, 6, 1]
assert '【兵戈扰攘的常胜军】' in M.desc(M.MS[401402103]) and '基于其生命上限百分比' in M.desc(M.MS[401402003]) and SK[558]['d'].startswith(M.desc(M.MS[401402003])[:60])
assert tpl('颁赐者，千军首，天谴之矛（完整）')['x'] == {'558': [0.75, 0.75, 1]} and tpl('天谴之矛，迈德漠斯')['x'] == {'344': [0.4, 0.4, 1]}
m['x'] = {'558': [0.9, 0.9, 1]}

print('B1 杰帕德 / B2 狂怒褪去之壳 / B3 蚕食者之影（错误） / B4 颁赐者 ok')
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok')
