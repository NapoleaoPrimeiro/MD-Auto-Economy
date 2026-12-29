#!/bin/bash
# sv.sh NAME MODDIR|none YEARS [root]: whole-world survey in 4 parallel slices
cd "$(dirname "$0")"; for i in 0 1 2 3; do (timeout 1700 python3 survey11.py $1.$i $2 $3 $i 4 $4 > /dev/null 2>&1) & done; wait
