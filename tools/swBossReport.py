"""node tools/swBossAudit.js index.html | python -B tools/swBossReport.py > 银狼强普核查.md"""
import collections,json,sys
from pathlib import Path
src=Path('index.html').read_text()
M=json.JSONDecoder().raw_decode(src.split('const MON')[1].split('=',1)[1].strip())[0]
rows=json.load(sys.stdin)
assert len({r[0] for r in rows})==len(rows)==len(M["m"])
def group(m):
    p=set(m.get('p',[]))
    n=m['n']
    if p & {103,1377,1172,1178,1552,1554}:return '铁墓部件锁血'
    if p & {138,1311,655,1493} or n.endswith('（末日兽）'):return '末日兽与灭星兽'
    if p & {48}:return '归寂三面'
    if m.get('shareTo') or any(n in a.get('shareTo',[]) for a in M['m']):return '伤害转移'
    if m.get('hpFloor') or m.get('immuneDmg') or p & {207,211,363,952,1480}:return '砂金与骰子'
    if n in ["1号输出端","2号输出端"] or p & {227,1368} or '玻吕刻斯' in n:return '需区分形态与时点'
    if p & {306,346,349,403,864,875,1300,1305,1313} or n in ['喰云之首','裂维之爪','辟尘之尾','「飞霄」之影','业火焚心的影将军'] or n.startswith('蕉研组的'):return '共享血量待核'
    if p & {91,130,133,1279,1286,305} or n in ['阳雷之鸦','百眼之末','百眼之梢','枯槁的筛骨','干涸的泪骨'] or n.endswith('（勾魂摄魄的支配者）'):return '同步扣血待核'
    if p & {1246,1256,164,218,420}:return '致命后回复或重召待核'
    if m.get('smn') or any('召唤' in M['sk'][k]['d'] for k in p.union(m.get('k',[]))):return '需带召唤物复测'
    return "仅单卡基线" if m["r"] in "BL" else "其他精英和普通单位"
groups=collections.defaultdict(list)
for i,n,ph,hp,re,share in rows:
    m=M['m'][i]
    assert n==m['n']
    groups[group(m)].append((n,m['r'],ph,hp,re,share))
ranks=collections.Counter(m['r'] for m in M['m'])
assert sum(m['r'] in 'BL' for m in M['m'])==sum(M['m'][r[0]]['r'] in 'BL' for r in rows)
print(f"""# 银狼 LV.999 强普跨阶段核查

2026-12-30 · 行动轴 tv 394 · 本页记录模拟器测试，未在游戏客户端逐个复测。

扫描 {len(M['m'])} 张敌人卡和 {len(M['sk'])} 条技能。单卡回归覆盖全部 {ranks['B']} 张大首领、{ranks['L']} 张小首领及 {len(rows)-ranks['B']-ranks['L']} 张相关敌人卡。不同形态分开计数。**不能用单卡通过率推算实战续打率。**

## 哪些情况会影响续打

强普需要全场致命，出现可攻击目标后才续放。只打空首领的一管血不能证明满足条件。模拟器按剩余伤害比例估算，没有逐一保留每发弹射和每个盲盒。下表区分已实现行为和未验证情况。

| 场景 | 模拟器处理与证据边界 |
|---|---|
| 反造物主与秘所思、逻各斯 | 普通、承露天人配置均有 LockHP。按玩家反馈，部件重创未退场时不续打。孤立首领不触发该限制。不能外推给其他铁墓形态。 |
| 诛尽杀绝的灭星兽 | 末日幻影的三个部件在场时不可直击本体。OnHPChange 同步实际损失，不转移溢出。基础血量 7672.5 减 1674、1395、1395 后剩 3208.5，约 41.8%。部件全灭后本体仍有血时，不发放跨阶段额外回合。部件重召及同一次攻击内解锁的准确时点待核。 |
| 普通末日兽 | 部件未全部击溃时不可选本体。普通版不套用末日幻影联动。 |
| 神主日与回声、飞翼兽与天马 | 唯一归属时转移伤害，未退场单位可能阻止续放。测试已排除提前打穿第二管的错误，实际退场时点待核。 |
| 归寂 | 三面共用血条，仍有独立小怪时不提前续放。贪饕回满与换阶段要分开核对。 |
| 砂金 | 普通赌局骰子免伤，败罚骰子锁 1 血。掷骰者的可击杀骰子和双倍好运不套用这两条。 |
| 火花大会、玻吕刻斯 | 玩家反馈有吞段现象。火花大会承露天人有 HardLockHP，玻吕刻斯配置有剧情锁血。未证实其他形态或全程生效。 |
| 蕉研组、剧目、飞霄、斯科特等 | 共血与单纯代为承伤不同，单卡测试不能确定队列中的各部位何时被视为退场。 |
| 百眼、遗骨、唤声灵形 | 技能含本体联动。多形态归属、部件复活、溢出的处理须分别核对。 |

## 优先核实的录像

1. 铁墓。分别记录只剩重创部件和部件仍有血时，本体换血条后是否出现银狼额外回合。
2. 火花大会。记录模式、连麦 PK 状态、两个输出端是否在场，以及本体血量是停在阈值还是实际归零。
3. 玻吕刻斯。区分剧情与非剧情，记录最后一次弹射、盲盒及终结一击。最后一击才打空不适合作为吞段证据。
4. 共享血量组合。记录主血条归零时各部件是否仍可选、换阶段前后银狼是否重新出手。

## 单卡回归明细

每张卡单独入场，人工设置两管血 60 和 500，关闭贪饕，输入 120 点强普结算伤害。只测结算函数。首领实际是否多阶段、召唤哪些敌人以及技能何时触发均不由该测试推断。表中百分比为模拟器排队续放的伤害占比。分组按首项匹配，一张卡可有其他未列出的机制。
""")
for g,items in sorted(groups.items(),key=lambda x:len(x[1])):
    print(f'### {g}（{len(items)}）\n\n| 模板 | 类型 | 结算后血条 | 余血 | 续放比例 |\n|---|---|---:|---:|---:|')
    for n,r,ph,hp,re,share in items:
        print(f'| {n} | '+dict(B='大首领',L='小首领',E='精英',M='普通')[r]+f' | {ph+1} | {hp} | {share:.0%} |')
    print()
print("""## 核查依据与复现

- [银狼技能文本](https://wiki.biligame.com/sr/银狼LV.999) · [灭星兽资料](https://wiki.biligame.com/sr/诛尽杀绝的灭星兽) · [金血恶兽攻略，含两阶段打完部件后的血量观察](https://news.17173.com/content/07082025/114801391.shtml)
- [战斗配置镜像](https://github.com/DimbreathBot/TurnBasedGameData/tree/main/Config/ConfigAbility/Monster) 中的 Monster_AML_Boss_00_Ability_IF、IronTombCorePart、Vtuber_00_RS、Pollux_00。具体生效条件须结合关卡核对。
- [8 月玩家讨论](https://www.reddit.com/r/silverwolflevel999/comments/1vzeugq/) · [10 月玩家讨论](https://www.reddit.com/r/silverwolflevel999/comments/1xe17zp/)。反馈未统一版本、样本量和队伍，不作为实测统计。
- 单卡脚本见 [swBossAudit.js](tools/swBossAudit.js)。组合测试见 [伤害转移](tools/axis390.js)、[部件锁血](tools/axis391.js)、[灭星兽](tools/axis394.js)。在安装 Playwright 和 Chromium 的环境中从仓库根目录运行。

```sh
node tools/swBossAudit.js index.html | python -B tools/swBossReport.py
```
""",end="")
