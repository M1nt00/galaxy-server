#!/usr/bin/env bash
# 갤럭시 서버 업데이트
#   sudo bash update.sh check     무엇이 바뀌는지 보기만 함
#   sudo bash update.sh apply     치장/스킨 넣기 (서버 안 끔)
#   sudo bash update.sh restart   플러그인, 매입 가격표, 도움말까지 바꾸기 (서버가 한 번 꺼졌다 켜짐)
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; B="${MC_BASE:-/opt/minecraft}"; P="$B/server/plugins"; S="$P/SpawnStyle"; D="$S/cosmetics"; MC="${MC_BIN:-/usr/local/bin/mc}"
[ "$(id -u)" -eq 0 ] || { echo "sudo를 붙여주세요"; exit 1; }
[ -d "$D" ] || { echo "치장 플러그인이 아직 없어요"; exit 1; }
ver() { python3 -c 'import sys,zipfile,re; print(re.search(r"(?m)^version:\s*(\S+)",zipfile.ZipFile(sys.argv[1]).read("plugin.yml").decode()).group(1))' "$1" 2>/dev/null || echo "없음"; }
NEW=(); MOD=(); for f in "$H"/cosmetics/*.zip; do n="$(basename "$f")"; if [ ! -f "$D/$n" ]; then NEW+=("$n"); elif ! cmp -s "$f" "$D/$n"; then MOD+=("$n"); fi; done
python3 -c 'import sys,zipfile; n=zipfile.ZipFile(sys.argv[1]).namelist(); sys.exit(not("style/StylePlugin.class" in n and "plugin.yml" in n))' "$H/spawnstyle.jar" || { echo "플러그인 파일이 온전하지 않아요. 멈출게요."; exit 1; }
VO="$(ver "$P/spawnstyle.jar")"; VN="$(ver "$H/spawnstyle.jar")"
echo "플러그인: 서버 $VO, 새 파일 $VN"; echo "새로 넣을 것 ${#NEW[@]}개: ${NEW[*]:-}"; echo "바뀐 것 ${#MOD[@]}개: ${MOD[*]:-}"
SH="$P/EconomyShopGUI"; HT="$P/Essentials/help.txt"; SC=; HC=
[ ! -d "$SH/shops" ] || { diff -rq "$H/shop/shops" "$SH/shops" >/dev/null && diff -rq "$H/shop/sections" "$SH/sections" >/dev/null; } || SC=1
[ ! -d "$P/Essentials" ] || cmp -s "$H/help.txt" "$HT" || HC=1
echo "매입 가격표: ${SC:+바뀜}${SC:-같음}, 도움말: ${HC:+바뀜}${HC:-같음}" | sed 's/바뀜1/바뀜/g'
[ "${1:-check}" != check ] || exit 0
put() { for n in ${NEW[@]+"${NEW[@]}"} ${MOD[@]+"${MOD[@]}"}; do cp "$H/cosmetics/$n" "$D/$n"; done; ! id minecraft &>/dev/null || chown -R minecraft:minecraft "$S"; }
backup() { O="$B/old-plugins/$(date +%Y%m%d-%H%M%S)"; mkdir -p "$O/cosmetics"; cp "$P/spawnstyle.jar" "$O/"; [ ! -f "$S/players.yml" ] || cp "$S/players.yml" "$O/"; [ ! -d "$S/storage" ] || cp -r "$S/storage" "$O/"; [ -z "$SC" ] || cp -r "$SH/shops" "$SH/sections" "$O/"; [ -z "$HC" ] || [ ! -f "$HT" ] || cp "$HT" "$O/"; cp "$D"/*.zip "$O/cosmetics/" 2>/dev/null || true; echo "백업: $O"; }
log() { journalctl -u minecraft --since "$since" --no-pager -o cat 2>/dev/null; }
since=$(date '+%Y-%m-%d %H:%M:%S')
case "$1" in
apply)
  [ "$VO" = "$VN" ] && [ -z "$SC$HC" ] || { echo "플러그인이나 가격표도 바뀌어서 재시작이 필요해요. 사람이 없을 때 restart로 해주세요."; exit 2; }
  [ $((${#NEW[@]}+${#MOD[@]})) -gt 0 ] || { echo "이미 최신이에요."; exit 0; }
  backup; put; "$MC" style reload >/dev/null; sleep "${REST:-4}"; log | grep -E '치장 [0-9]+개를|문제 있는 파일|치장 파일 오류' | tail -5 || echo "서버가 답을 안 했어요. sudo mc status 를 확인해주세요." ;;
restart)
  backup; systemctl stop minecraft; trap 'systemctl start minecraft' EXIT   # 중간에 실패해도 서버는 다시 켬
  install -m 644 "$H/spawnstyle.jar" "$P/spawnstyle.jar"; ! id minecraft &>/dev/null || chown minecraft:minecraft "$P/spawnstyle.jar"; put
  if [ -n "$SC" ]; then rm -rf "$SH/shops" "$SH/sections"; cp -r "$H/shop/shops" "$H/shop/sections" "$SH/"; ! id minecraft &>/dev/null || chown -R minecraft:minecraft "$SH"; fi
  if [ -n "$HC" ]; then cp "$H/help.txt" "$HT"; ! id minecraft &>/dev/null || chown minecraft:minecraft "$HT"; fi
  if [ -f "$H/settings.py" ]; then python3 "$H/settings.py" "$B/server" "$O" || echo "추가 설정은 못 바꿨어요 (나머지는 그대로 진행)"; fi
  trap - EXIT; since=$(date '+%Y-%m-%d %H:%M:%S'); systemctl start minecraft; echo "서버 켜는 중 (1~2분)"; ok=
  for i in $(seq 1 "${WAIT:-60}"); do if log | grep '준비 완료' >/dev/null; then ok=1; break; fi; sleep "${REST:-5}"; done
  [ -n "$ok" ] || { echo "5분 안에 준비가 안 됐어요:"; log | tail -15; exit 1; }
  if log | grep -E '치장 파일 오류|SpawnStyle.*(Exception|Error)'; then echo "플러그인에 문제가 있어 보여요."; exit 1; fi
  log | grep -oE '치장 [0-9]+개 준비 완료.*' | tail -1; echo "완료!" ;;
*) echo "check, apply, restart 중에 골라주세요"; exit 1 ;;
esac
