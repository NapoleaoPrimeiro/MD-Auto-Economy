#!/bin/bash
# Run from source after building TB, TG, TA, ZB, ZG, ZA and the upgrade inputs.
# Run a single section with "bash fin15.sh static" etc. Keep the reports for review.
set -eu
cd "$(dirname "$0")"
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 MDAE_JOBS=${MDAE_JOBS:-4}
mkdir -p fin/{TB,ZB,ZG,ZA}
stage=${1:-all}
log(){ echo "$(date -u +%T) $*" | tee -a fin/log15; }
mod(){ echo "$PWD/build/$1/MD_Auto_Economy"; }
run(){
    local report="fin/$1/$2.txt"
    shift 2
    log "$report"
    "$@" > "$report" 2>&1 || { tail -c 800 "$report" >&2; return 1; }
}
stress(){
    local b=$1 kind=$2 name=$3
    shift 3
    log "$b $name"
    NEWB="build/$b" python3 stress.py "$kind" "fin/$b/$name.txt" "$@" > "fin/$b/$name.log" 2>&1
}
static(){
    for b in ZB ZG ZA; do
        run "$b" check10 python3 check10.py "build/$b"
        run "$b" scope python3 scopelint.py "$(mod "$b")"
        run "$b" war python3 wartest.py "$b"
        run "$b" warmd python3 wartest.py "$b" md
    done
    run ZB features python3 test15.py ZB
    run ZB featuresmd python3 test15.py ZB md
}
cwtools(){
    bash cwrun.sh TB out_prev
    bash cwrun.sh ZB out
    run ZB cw python3 cwcmp.py
}
compare(){
    local m=data/mi.json
    # cmp4 resumes existing rows. Never mix runs from different builds.
    if [ -f data/eq15.jsonl ]; then mv data/eq15.jsonl "fin/previous-eq-$(date +%s).jsonl"; fi
    python3 cmp4.py data/eq15.jsonl 4 data/TM.txt 971 oB=TB:panel:adv:$m nB=ZB:panel:adv:$m \
      oG=TG:panel:adv:$m nG=ZG:panel:adv:$m oA=TA:panel:adv:$m nA=ZA:panel:adv:$m \
      events "p=$MDAE_JOBS" > data/eq15.log 2>&1
    python3 eq15.py
}
updates(){
    for old in TB:14:3 SB:13:2 RB:12:2 N2:11:3 K:10:2; do
        IFS=: read -r folder ver years <<< "$old"
        OLDB="build/$folder" stress ZB up "up$ver" "$years"
    done
    if [ -d v06/MD_Auto_Economy ]; then OLDB=v06 stress ZB up up06 2; fi
    stress ZB legacy legacy 2
    stress ZB off off 2
    stress ZB off offmd 2 md
    stress TB pause pause 2
    stress ZB pause pause 2
}
countries(){
    for b in ZB ZG ZA; do
        run "$b" smoke python3 smoke.py "$b" 30 "$MDAE_JOBS"
        stress "$b" all all 3
        stress "$b" all allmd 2 md
        stress "$b" long long 35
    done
    WARY=2007 stress ZG all allwar 3
    WARY=2007 stress ZG all allwarmd 2 md
}
prices(){
    for b in ZB ZG ZA; do
        run "$b" prices python3 pricechk.py "$(mod "$b")" 6 60
        run "$b" pricesmd python3 pricechk.py "$(mod "$b")" 5 24 md
    done
}
extra(){
    run ZB late python3 latechk.py "$(mod ZB)" 10 GER,POL,EST,SOM,HAI,TON,KEN,CHL
    run ZB dry python3 dry35.py "$(mod ZB)" 35 CHI,RAJ,USA
    run ZB bk python3 bk.py "$(mod ZB)" 5 all
    run ZB mercosur python3 mertest.py COL,VEN ZB 5
}
case "$stage" in
    all) static; cwtools; updates; countries; compare; prices; extra; python3 sum15.py ;;
    static|cwtools|updates|countries|compare|prices|extra) "$stage" ;;
    *) echo "Unknown section $stage" >&2; exit 2 ;;
esac
log "Finished $stage"
