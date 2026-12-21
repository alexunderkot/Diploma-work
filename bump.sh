#!/bin/bash
# Использование: ./bump.sh N   (в каталоге репозитория, WSL). Меняет текст кнопки и делает коммит.
N=$1
[ -z "$N" ] && { echo "укажите номер релиза"; exit 1; }
sed -i "s|>Нажми меня[^<]*</button>|>Нажми меня v${N}!</button>|" web/app.py
git add web/app.py && git commit -qm "release v${N}" && echo "готово: v${N}"
