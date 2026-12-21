#!/bin/bash
# Чек-лист проверки релиза (запускать на ВМ сразу после деплоя).
# Без параметров останавливается на первом проваленном шаге (так измеряется обнаружение).
# ALL=1 ./checklist.sh  - выполнить все шаги и показать итог по каждому (не для замера времени).
URL=${URL:-http://127.0.0.1:5050}
ts(){ date +%T; }
STATUS=0
fail(){
  echo "$(ts) ПРОВАЛ шага $1: $2"
  STATUS=1
  [ "$ALL" = "1" ] || exit 1
}
ok(){ echo "$(ts) шаг $1 пройден"; }
echo "$(ts) старт чек-листа"

# Шаг 1: раскатка завершилась
if kubectl rollout status deployment/web-deployment --timeout=60s >/dev/null 2>&1; then ok 1; else fail 1 "раскатка web не завершилась за 60 с"; fi

# Шаг 2: все поды Running и готовы
bad=$(kubectl get pods --no-headers | awk '{split($2,a,"/"); if ($3!="Running" || a[1]!=a[2]) print $1}')
if [ -z "$bad" ]; then ok 2; else fail 2 "поды не готовы: $(echo $bad)"; fi

# Шаг 3: на странице нет сообщений об ошибке
page=$(curl -s -m 5 "$URL/")
if [ -z "$page" ]; then fail 3 "страница недоступна";
elif echo "$page" | grep -qE '❌|⏱️|⚠️'; then fail 3 "на странице сообщение об ошибке";
else ok 3; fi

# Шаг 4: клик увеличивает счётчик на 1
before=$(echo "$page" | grep -oP 'class="counter">\K[^<]+')
curl -s -m 5 -o /dev/null -X POST "$URL/click"
after=$(curl -s -m 5 "$URL/" | grep -oP 'class="counter">\K[^<]+')
if [[ "$before" =~ ^[0-9]+$ && "$after" =~ ^[0-9]+$ && "$after" -eq $((before+1)) ]]; then ok 4
else fail 4 "счётчик не вырос на 1 (было: ${before:-нет}, стало: ${after:-нет})"; fi

[ "$STATUS" -eq 0 ] && echo "$(ts) ВСЕ ШАГИ ПРОЙДЕНЫ" || echo "$(ts) ЕСТЬ ПРОВАЛЫ"
exit $STATUS
