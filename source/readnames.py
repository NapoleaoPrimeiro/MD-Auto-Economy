"""readnames.py FILE.json [from] [to] : names of the listed focuses that are not clearly about the economy, tree by tree, to read them by hand"""
import json,sys,re,focsafe
F=json.load(open(sys.argv[1]));N=focsafe.NAMES;a,b=(int(x) for x in(sys.argv[2:4] or (0,999)))
H=re.compile(r"school|educat|hospital|health|road|rail|highway|airport|harbou?r|bridge|hous(e|ing)|water|solar|wind|nuclear|reactor|power.plant|pipeline|hydro|dam(?![a-z])|metro|subway|research|innovat|develop|moderni[sz]|infrastr|internet|digital|broadband|telecom|satellite|space|aero|automo|car(?![a-z])|steel|alumin|coal|mining|mines?(?![a-z])|refiner|petro|chemic|pharma|electron|semicond|comput|software|silicon|robot|tour(is|)|hotel|fish|crop|wheat|dairy|livestock|food|forest|timber|cotton|textile|corrupt|subsid|privati|deregul|credit|loan|debt|currency|inflation|export|import|customs|tariff|growth|product|labou?r|employ|job|worker|wage|urban|cit(y|ies)|green|renewable|climate|environment|recycl|waste|logistic|shipping|shipyard|dock|naval|navy|army|air.?force|military|defen[cs]e|missile|tank|drone|fighter|helicopter|weapon|arms",re.I)
n=0
for k,(t,l) in enumerate(sorted(F.items())):
    if not a<=k<b:continue
    o=[]
    for i in l:
        s=N.get(i,i)
        if focsafe.RE.search(s) or H.search(s) or H.search(i):continue
        o.append(s+('*' if focsafe.party(i) else ''))
    n+=len(o);print(f'## {t} ({len(l)}):',' | '.join(o))
print(n)
