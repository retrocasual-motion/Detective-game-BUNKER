#!/bin/sh
# fit_round.sh — один круг подгонки: проверка страницы, снимки дня и ночи, сверка с целями. Запуск из папки демо: sh tools/fit_round.sh <номер круга> ["доп. параметры адреса"]
N=$1; X=$2
PYTHONUTF8=1 python -c "
import io,re
s=io.open('index.html',encoding='utf-8').read(); m=re.findall(r'<script type=\"module\">(.*?)</script>', s, re.S)
io.open('shots/fit/_check.mjs','w',encoding='utf-8').write(m[-1])" && node --check shots/fit/_check.mjs || exit 1
PYTHONUTF8=1 python tools/shots.py http://127.0.0.1:8752/ shots/fit "day$N=index.html?view=desk&clean=1$X@1600x900" "night$N=index.html?view=desk&clean=1&lamp=0$X@1600x900" 2>&1 | tail -2
echo "=== ДЕНЬ"; PYTHONUTF8=1 python tools/fit_measure.py shots/fit/day$N.png gen64/TG10_day_final.png shots/fit/pair_day$N.jpg | sed -n '2,22p'
PYTHONUTF8=1 python tools/fit_profile.py shots/fit/day$N.png gen64/TG10_day_final.png | sed -n '10,12p;13p;15p;17p;19p;21p'
echo "=== НОЧЬ"; PYTHONUTF8=1 python tools/fit_measure.py shots/fit/night$N.png gen64/TG11_night_a.png shots/fit/pair_night$N.jpg | sed -n '2,22p'
PYTHONUTF8=1 python tools/fit_profile.py shots/fit/night$N.png gen64/TG11_night_a.png | sed -n '10,12p;13p;15p;17p;19p;21p'
