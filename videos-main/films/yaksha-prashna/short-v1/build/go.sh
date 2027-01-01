rm -f seg/*; python3 - <<'P' | xargs -P4 -L1 sh -c '../venv/bin/python film.py seg $0 $1 $2 && echo $2 >> seg/log'
S=[0,4.85,7.85,11.8,17.0,20.1,24.4,27.6,33.95,38.6,42.85,45.35,50.85,55.6,59.2,62.8,66.5];F=[round(x*24) for x in S]
import math
F=[0]+[math.ceil(x*24) for x in S[1:-1]]+[1596]
for i,(a,b) in enumerate(zip(F,F[1:])):print(a,b,f'seg/{i:02d}.mp4')
P
echo ALL >> seg/log
