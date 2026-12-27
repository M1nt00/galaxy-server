#!/usr/bin/env python3
"""서버 진행도 요약. 읽기만 함. 쓰는 법: progress.py 서버폴더 [자세히 볼 닉]"""
import json, sys, glob, os, re, collections, yaml
S = sys.argv[1]; who = sys.argv[2] if len(sys.argv) > 2 else None
names = {u['uuid']: u['name'] for u in json.load(open(S + '/usercache.json'))}
def find(kind): return {os.path.basename(p)[:-5]: p for p in glob.glob(S + '/world/**/' + kind + '/*.json', recursive=True)}
st, ad = find('stats'), find('advancements')
sty = yaml.safe_load(open(S + '/plugins/SpawnStyle/players.yml', encoding='utf-8')) if os.path.exists(S + '/plugins/SpawnStyle/players.yml') else {}
def money(u):
    try: return float(yaml.safe_load(open(f'{S}/plugins/Essentials/userdata/{u}.yml', encoding='utf-8')).get('money', 0))
    except Exception: return 0
rows = []
for u, p in st.items():
    d = json.load(open(p))['stats']; g = lambda c, k: d.get('minecraft:' + c, {}).get('minecraft:' + k, 0); a = json.load(open(ad[u])) if u in ad else {}
    done = [k[10:] for k, v in a.items() if isinstance(v, dict) and v.get('done') and k.startswith('minecraft:') and not k.startswith('minecraft:recipes')]
    y = sty.get(u) or {}; dex = collections.Counter(x.split(':')[0] for x in (y.get('dex') or []) if x[0] not in '#+')
    rows.append((g('custom', 'play_time') / 72000, names.get(u, u[:8]), money(u), len(done), dict(dex), g('custom', 'deaths'), g('custom', 'mob_kills'), sum(d.get('minecraft:mined', {}).values()), g('mined', 'diamond_ore') + g('mined', 'deepslate_diamond_ore'), d, done))
print('NICK             HOURS   MONEY  ADV  MOB/FOOD/BIOME/ITEM  DEATH KILLS  MINED  DIA')
for r in sorted(rows, key=lambda r: -r[0]): x = r[4]; print(f"{r[1]:16} {r[0]:5.1f} {r[2]:7.0f}  {r[3]:3}  {'/'.join(str(x.get(k, 0)) for k in ('MOB','FOOD','BIOME','ITEM')):20} {r[5]:5} {r[6]:5} {r[7]:6} {r[8]:4}")
for r in rows:
    if r[1] != who: continue
    d = r[9]; top = lambda c, n=12: ' '.join(f"{k[10:]}={v}" for k, v in sorted(d.get('minecraft:' + c, {}).items(), key=lambda t: -t[1])[:n])
    print('\n[ADV]', ' '.join(x for x in r[10] if x.split('/')[0] in ('story', 'nether', 'end', 'husbandry', 'adventure')))
    for c in ('crafted', 'mined', 'killed', 'used', 'picked_up'): print(f'[{c}]', top(c, 16))
    c = d.get('minecraft:crafted', {}); print('[AUTO]', ' '.join(f"{k}={c.get('minecraft:' + k, 0)}" for k in ('hopper', 'piston', 'sticky_piston', 'observer', 'dispenser', 'dropper', 'comparator', 'repeater', 'redstone_torch', 'crafter', 'chest', 'rail', 'powered_rail', 'bucket')))
