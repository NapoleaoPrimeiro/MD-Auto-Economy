#!/bin/bash
# mk.sh NAME JSON ... : builds the mod with other numbers into build/NAME, and stops at the first problem
cd "$(dirname "$0")"
while [ $# -gt 1 ]; do MDP="$2" python3 gen10e.py $PWD/build/$1 > mk.log 2>&1 || { echo "FAILED $1"; tail -2 mk.log; exit 1; }; echo "$1 $2"; shift 2; done
