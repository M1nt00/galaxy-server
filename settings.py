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
    for k, v in (('animals', 20), ('animal-spawns', 200)):
        t, n = re.subn(r'(?m)^(  %s: )\d+$' % k, r'\g<1>%d' % v, t)
        if n != 1: sys.exit('bukkit.yml에 %s 줄이 %d개예요' % (k, n))
    if yaml.safe_load(t)['spawn-limits']['animals'] != 20: sys.exit('bukkit.yml 확인 실패')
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
