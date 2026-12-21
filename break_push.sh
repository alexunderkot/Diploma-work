#!/bin/bash
K=$1; N=$2
[ -z "$K" ] || [ -z "$N" ] && { echo "использование: ./break_push.sh K N"; exit 1; }
./break.sh "$K" "$N" || exit 1
echo "push K=$K N=$N $(date +%T)" | tee -a break_log.txt
git push
