#!/bin/bash
# groups.sh NAME 'json' : the four country groups with one setting
cd "$(dirname "$0")"
A=BEN,ERI,EGU,EST,CHA,GAH,ACE,HAI,KAC,LAO,GUI,BUR; C=ICE,LIT,LAT,CRO,SLV,CYP,ALB,JOR,TUN,PAN,URG,NEP; N=GRE,POR,HUN,COL,PER,CHL,KEN,NIG,EGY,SWE,POL,GER; W=SER,ROM,BUL,CUB,MAD,KAR,ARM,GEO,PAR,BOL,HON
(NP=1 timeout 178 python3 tune.py $1.A 10 $A "$2" > /dev/null 2>$1.errA)& (NP=1 timeout 178 python3 tune.py $1.C 10 $C "$2" > /dev/null 2>$1.errC)& (NP=1 timeout 178 python3 tune.py $1.N 9 $N "$2" > /dev/null 2>$1.errN)& (NP=1 timeout 178 python3 tune.py $1.W 10 $W "$2" > /dev/null 2>$1.errW)& wait
for g in A C N W; do printf "$g "; grep -v done $1.$g | cut -c1-330; done; cat $1.err? | tail -2
