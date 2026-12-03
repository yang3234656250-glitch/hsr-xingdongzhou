"""敌人第 14 批（2026-12-02 晚，每日敌人任务，没改 tv：只加 MON.sk 的新字段和引擎里“没有就是旧行为”的分支，敌人卡不用迁移）。
用法：python3 -I tools/enemy14.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>

A. 新敌人 0 个：官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条，
   MON 没有的名字只剩 灵魂（3012033，官方没有任何怪物的 SummonIDList 召唤它，存疑）、命运的大手 /（紧握）。
   新查到：贪欢的神颅 MonsterConfig 的 SummonIDList 同时列了冰、火两组（5035010 → [5032020, 5032030]，5035011 / 5035012 → [5032022, 5032032]），
   等用户定要不要按弱点分两个模板加（和哀悯长臂同一个问题），这次不加。

B. 横扫“从我方队伍左侧 / 右侧起横扫攻击我方3个连续目标”（官方 MonsterSkillConfig 原文，SkillTag 横扫）：
   以前「横扫」和群攻一样打我方全体（4 人都受击回能、触发受到攻击），现在按原文只打左起 / 右起连续 3 个可被攻击的角色（卡片顺序 = 队伍顺序）。
   新字段 MON.sk[].sw = 3（左起 3 个）/ −3（右起 3 个）；引擎：选完目标后 tgs = pool.slice(0, 3) 或 pool.slice(−3)（少于 3 人时就是全体）。
   每个目标的伤害倍率仍按主倍率（和以前一样）。嘲讽、【谐星荟萃】对横扫仍不生效（和以前一样）。
   「从黎明杀往天帷」（戮力双雄•铸铠御戈的白卫士，401301601 / 401301701）原文是“对我方迎战【白卫士】的目标”（两个战场，玩家分组），不加 sw，记进差异清单。
（2026-12-02 晚推不上仓库，2026-12-03 每日校对按项目文档转录合回。）
"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 14 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
SK = MON['sk']
M = Mon(D); T = M.T

# 官方：横扫原文
L3 = '从我方队伍左侧起横扫攻击我方3个连续目标'
R3 = '从我方队伍右侧起横扫攻击我方3个连续目标'
offL = offR = 0
for x in M.MS.values():
    d = M.desc(x)
    if d.startswith(L3): offL += 1
    if d.startswith(R3): offR += 1
assert offL and offR, (offL, offR)
# 官方里写“连续目标 / 左侧 / 右侧”但不是这两句开头的：只有扫射（从左 / 右侧起发动数次攻击，优先对我方全体逐个攻击）
for x in M.MS.values():
    d = M.desc(x)
    if re.search(r'连续目标', d): assert d.startswith(L3) or d.startswith(R3), d

n = {'L': 0, 'R': 0}
for i, k in enumerate(SK):
    d = k['d']
    if '连续目标' in d:
        assert k['t'] == '横扫' and 'sw' not in k and 'ht' not in k and not k.get('ha'), (i, k)
        if d.startswith(L3): k['sw'] = 3; n['L'] += 1
        elif d.startswith(R3): k['sw'] = -3; n['R'] += 1
        else: raise AssertionError(d)
# 横扫里没加 sw 的只剩白卫士那招
rest = sorted(set(k['n'] + '：' + k['d'] for k in SK if k['t'] == '横扫' and 'sw' not in k))
assert rest == ['从黎明杀往天帷：对我方迎战【白卫士】的目标造成少量虚数属性伤害。'], rest
assert n == {'L': 7, 'R': 5}, n
print('sw', n)
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:80]); s = s.replace(a, b)


a = '          else if (HIT3.includes(tT) && main) { const k = pool.indexOf(main); tgs = pool.filter((x, n) => Math.abs(n - k) <= 1); }\n'
rep(a, a + '          if (num(sk.sw) && tgs.length > Math.abs(num(sk.sw))) tgs = num(sk.sw) > 0 ? pool.slice(0, num(sk.sw)) : pool.slice(num(sk.sw));   // MON.sk.sw：横扫“从我方队伍左侧 / 右侧起横扫攻击我方3个连续目标”（3 = 左起、−3 = 右起；敌人第 14 批）\n')
# 卡片“点技能加到末尾”按钮的提示：标签后面写左起 / 右起 3 人
rep('（${esc(MON.sk[k].t)}${MON.sk[k].sp ? " · 回能 " + MON.sk[k].sp : ""}',
    '（${esc(MON.sk[k].t)}${num(MON.sk[k].sw) ? (MON.sk[k].sw > 0 ? " · 左起 " : " · 右起 ") + Math.abs(MON.sk[k].sw) + " 人" : ""}${MON.sk[k].sp ? " · 回能 " + MON.sk[k].sp : ""}')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok')
