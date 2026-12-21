#!/bin/bash
# Использование: ./break.sh K N   (в каталоге репозитория, WSL)
# K = 1..5 тип поломки, N = номер релиза. Меняет текст кнопки на vN, вносит поломку, делает коммит.
K=$1; N=$2
[ -z "$K" ] || [ -z "$N" ] && { echo "использование: ./break.sh K N"; exit 1; }
sed -i "s|>Нажми меня[^<]*</button>|>Нажми меня v${N}!</button>|" web/app.py
case $K in
  1) sed -i 's|^app = Flask(__name__)|app = Flask(__name__|' web/app.py ;;                 # синтаксическая ошибка
  2) sed -i 's|http://api-service:5000|http://api-servise:5000|' k8s/web-deployment.yaml ;;  # неверный адрес API
  3) sed -i "s|{API_URL}/increment|{API_URL}/incremen|" web/app.py ;;                        # неверный путь в запросе
  4) sed -i 's|web:v[0-9]*|&x|' k8s/web-deployment.yaml ;;                                   # несуществующий тег образа
  5) sed -i '/^requests/d' web/requirements.txt ;;                                            # пропущенная зависимость
  *) echo "K должен быть от 1 до 5"; exit 1 ;;
esac
git add -A && git commit -qm "release v${N} (поломка ${K})" && echo "готово: v${N}, поломка ${K}"
