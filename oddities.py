#!/usr/bin/env python3
"""이상한 점 훑어보기. 읽기만 함. 쓰는 법: oddities.py 서버폴더"""
import json, sys, glob, os, re, gzip, sqlite3, shutil, collections, tempfile
S = sys.argv[1]; names = {u['uuid']: u['name'] for u in json.load(open(S + '/usercache.json'))}
print('NICK            STONE  DIA DEBRIS(mined/picked/sold) EMERALD GOLD  NETHERRACK  dia/1000stone')
sold = collections.Counter(); db = S + '/plugins/EconomyShopGUI/transactions/transactions.db'
if os.path.exists(db):
    t = tempfile.mktemp(); shutil.copy(db, t); c = sqlite3.connect(t)
    for (n,) in c.execute("select name from sqlite_master where type='table' and name like 'SINGLE%'").fetchall():
        for u, i, a in c.execute(f"select uuid,item,sum(amount) from {n} where action='SELL' group by uuid,item"): sold[u, i.split('.')[-1]] += a
    c.close(); os.remove(t)
for p in glob.glob(S + '/world/**/stats/*.json', recursive=True):
    u = os.path.basename(p)[:-5]; d = json.load(open(p))['stats']; m = lambda k, c='mined': d.get('minecraft:' + c, {}).get('minecraft:' + k, 0)
    st = sum(m(k) for k in ('stone', 'deepslate', 'tuff', 'granite', 'diorite', 'andesite')); dia = m('diamond_ore') + m('deepslate_diamond_ore')
    print(f"{names.get(u, u[:8]):15} {st:5} {dia:4}  {m('ancient_debris')}/{m('ancient_debris', 'picked_up')}/{sold[u, 'ancient_debris']:<12} {m('emerald_ore') + m('deepslate_emerald_ore'):6} {m('gold_ore') + m('deepslate_gold_ore') + m('nether_gold_ore'):5} {m('netherrack'):8}   {dia * 1000 / max(st, 1):.1f}")
pat = re.compile(r'a server operator|no longer a server operator|issued server command: /(?:minecraft:)?(give|gamemode|gm\w*|i|item|fly|god|eco|tp|op|deop|speed|heal|feed|enchant|xp|exp)\b|Set own game mode|game mode|Gave \d+|moved too quickly|moved wrongly|floating too long|Duplicate|duplicate UUID', re.I)
hit = collections.Counter(); last = []
for f in sorted(glob.glob(S + '/logs/*.log.gz'), key=os.path.getmtime) + [S + '/logs/latest.log']:
    for l in (gzip.open if f.endswith('gz') else open)(f, 'rt', encoding='utf-8', errors='replace'):
        if pat.search(l) and 'Loading' not in l:
            x = re.sub(r'^\[[^\]]*\] \[[^\]]*\]: ', '', l.strip()); hit[re.sub(r'[-\d.,]+', '#', x)[:110]] += 1; last.append(os.path.basename(f)[:12] + ' ' + l[:10] + ' ' + x[:120])
print('\n[LOG]'); [print(n, k) for k, n in hit.most_common(28)]
