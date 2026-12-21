#!/bin/bash
# Использование: ./push_and_watch.sh N   (в каталоге репозитория, WSL)
# Старт: непосредственно перед git push. Финиш: когда страница показывает "Нажми меня vN!".
N=$1
[ -z "$N" ] && { echo "укажите номер релиза"; exit 1; }
URL=${URL:-http://127.0.0.1:5050/}
t0=$(date +%s.%N)
git push || { echo "push не удался"; exit 1; }
while true; do
  if curl -s -m 2 "$URL" | grep -q "Нажми меня v${N}!"; then break; fi
  sleep 0.5
done
t1=$(date +%s.%N)
sec=$(awk "BEGIN{printf \"%.1f\", $t1-$t0}")
echo "$N,$(date -d @$t0 +%T),$(date -d @$t1 +%T),$sec" | tee -a release_manual.csv
