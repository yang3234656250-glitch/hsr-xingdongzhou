import json, sys, os, collections
def walk(o, out, path):
    if isinstance(o, dict):
        if o.get('$type') == 'RPG.GameCore.DamageByAttackProperty' or ('AttackProperty' in o and isinstance(o.get('AttackProperty'), dict)):
            ap = o.get('AttackProperty') or {}
            hs = ap.get('HitSplitRatio') or {}
            v = (hs.get('FixedValue') or {}).get('Value') if hs and not hs.get('IsDynamic') else None
            if v is None:
                sp = ap.get('SPHitRatio') or {}
                v = (sp.get('FixedValue') or {}).get('Value') if sp and not sp.get('IsDynamic') else None
            tt = o.get('TargetType') or {}
            al = tt.get('Alias') or tt.get('$type','').split('.')[-1]
            out.append((al, v, ap.get('AttackType') or ''))
        for k, x in o.items(): walk(x, out, path + [k])
    elif isinstance(o, list):
        for x in o: walk(x, out, path)
def abil(f):
    d = json.load(open(f, encoding='utf-8'))
    R = collections.OrderedDict()
    for a in d.get('AbilityList', []):
        out = []; walk(a, out, []); 
        if out: R[a.get('Name')] = out
    return R
if __name__ == '__main__':
    for f in sys.argv[1:]:
        for n, L in abil(f).items():
            print(n, [(a, v) for a, v, t in L])
