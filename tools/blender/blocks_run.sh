#!/bin/bash
# builds blocks of London at the same time: bash blocks_run.sh "0,0 -1,0" [how many at once]. Logs in logs/. One line per block at the end.
cd "$(dirname "$0")"; mkdir -p logs; N=${2:-4}
for b in $(echo $1 | tr " " "\n" | awk "!s[\$0]++"); do
  while [ $(jobs -rp | wc -l) -ge $N ]; do sleep .3; done
  f=logs/c_${b/,/_}.log; (BLOCK=$b timeout ${3:-110} python -u -X faulthandler city.py > $f 2>&1; echo "$b exit $? $(grep -h -E 'FILED|Error|error' $f | tail -1 | cut -c1-220)") &
done; wait
