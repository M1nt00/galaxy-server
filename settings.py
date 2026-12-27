#!/usr/bin/env python3
"""서버가 꺼져 있을 때 한 번 도는 설정. 여러 번 돌려도 결과가 같음. 쓰는 법: settings.py 서버폴더 백업폴더"""
import os, re, shutil, sys, yaml
srv, old = sys.argv[1], sys.argv[2]
def write(path, text):
    if open(path, encoding='utf-8').read() == text: return
    st = os.stat(path); shutil.copy2(path, os.path.join(old, os.path.basename(path)))
    with open(path + '.new', 'w', encoding='utf-8') as f: f.write(text)
    os.chown(path + '.new', st.st_uid, st.st_gid); os.chmod(path + '.new', st.st_mode); os.replace(path + '.new', path); print('바꿈:', os.path.basename(path))
# 동물이 더 많이, 더 자주 나오게
p = srv + '/bukkit.yml'
if os.path.exists(p):
    t = open(p, encoding='utf-8').read()
    for k, v in (('animals', 15), ('animal-spawns', 300)):
        t, n = re.subn(r'(?m)^(  %s: )\d+$' % k, r'\g<1>%d' % v, t)
        if n != 1: sys.exit('bukkit.yml에 %s 줄이 %d개예요' % (k, n))
    if yaml.safe_load(t)['spawn-limits']['animals'] != 15: sys.exit('bukkit.yml 확인 실패')
    write(p, t)
# 엑스레이 방지: 땅속에 묻혀 안 보이는 광석을 돌로 바꿔서 보냄. 공기에 드러난 건 그대로 보임
p = srv + '/config/paper-world-defaults.yml'
if os.path.exists(p):
    t = open(p, encoding='utf-8').read(); m = re.search(r'(?m)^( +)anti-xray:\n(?:\1 +.*\n)+', t)
    if not m: sys.exit('엑스레이 방지 설정 자리를 못 찾았어요')
    b, n = re.subn(r'(?m)^( +enabled: )\w+$', r'\g<1>true', m[0], count=1); b, k = re.subn(r'(?m)^( +engine-mode: )\d+$', r'\g<1>1', b, count=1)
    if 'ancient_debris' not in b: b = re.sub(r'(?m)^( +hidden-blocks:\n)( *)- ', r'\1\2- ancient_debris\n\2- ', b, count=1)
    t = t[:m.start()] + b + t[m.end():]; x = yaml.safe_load(t)['anticheat']['anti-xray']
    if n != 1 or k != 1 or x['enabled'] is not True or x['engine-mode'] != 1 or not {'ancient_debris', 'diamond_ore', 'deepslate_diamond_ore'} <= set(x['hidden-blocks']): sys.exit('엑스레이 방지 설정 확인 실패')
    write(p, t)
# 1층 조리대 뒤의 음식 상인
p = srv + '/plugins/FancyNpcs/npcs.yml'
if os.path.exists(p):
    d = yaml.safe_load(open(p, encoding='utf-8')); npcs = d['npcs']
    if not any(n['name'] == 'food' for n in npcs.values()):
        like = next(n for n in npcs.values() if n['name'] == 'style'); n = yaml.safe_load(yaml.safe_dump(like))
        n.update(name='food', displayName='<#FFB36B><bold>♨ 음식 상인', location=dict(world='world', x=-274.5, y=65.0, z=-163.5, yaw=0.0, pitch=0.0), attributes=dict(profession='butcher', type='plains'),
                 actions={'RIGHT_CLICK': {'1': {'action': 'player_command', 'value': 'shop food'}}})
        npcs['6f0d1a52-3c1e-4b7a-9d55-f00df00df00d'] = n
        t = yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=1000)
        if yaml.safe_load(t) != d: sys.exit('npcs.yml 확인 실패')
        write(p, t)
