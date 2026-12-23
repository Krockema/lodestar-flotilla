#!/bin/bash
cd "$(dirname "$0")"; mkdir -p out; HERE=$PWD; SC=${SCULTA_DIR:?set SCULTA_DIR to a folder with sculta installed}
for f in "$@"; do n=${f%.s}
 if [[ $n == p_* ]]; then H='CH=(0.36,0.5,0.68)
C2=(0.23,0.34,0.49)
CD=(0.1,0.17,0.26)
CA=(1.0,0.72,0.3)
CG=(0.6,0.9,1.0)
CR=(0.9,0.35,0.12)'; elif [[ $n == i_* ]]; then H='CH=(0.42,0.36,0.62)
C2=(0.27,0.22,0.42)
CD=(0.12,0.1,0.2)
CA=(1.0,0.42,0.34)
CG=(0.75,0.6,1.0)
CR=(0.4,0.2,0.6)'; elif [[ $n == f_* ]]; then H='CH=(0.62,0.48,0.2)
C2=(0.38,0.31,0.16)
CD=(0.15,0.14,0.11)
CA=(1.0,0.42,0.34)
CG=(0.7,1.0,0.35)
CR=(0.8,0.35,0.1)'; else H='CH=(0.5,0.32,0.36)
C2=(0.33,0.21,0.24)
CD=(0.16,0.1,0.12)
CA=(1.0,0.42,0.34)
CG=(1.0,0.45,0.85)
CR=(0.8,0.3,0.15)'; fi
 (echo "$H"; cat $n.s) | (cd $SC && npx sculta eval --strict --scene --out $HERE/out/$n.glb --render $HERE/out/$n.png) > out/$n.log 2>&1
 echo "$n: $(head -1 out/$n.log) $(grep -c 'WT=ok' out/$n.log) ok-parts, bad: $(grep -E '^- ' out/$n.log | grep -vc 'WT=ok NM=0') $(grep -iE 'error|ERR' out/$n.log | head -2) $(stat -c %s out/$n.glb 2>/dev/null)"
done
