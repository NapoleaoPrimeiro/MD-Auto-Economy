"""marks.py : the player gives the answers the mod marks as best (gen10k.BEST), with the same conditions as the marks in the game"""
F='internal_factions_events.'
PPX=0
# answers chosen by their price: Political Power first, then the good will of the groups (measured: a point is worth 0.5 to 8 Political Power), money and laws
MORE=[(F+'0',2,7),(F+'0',0,8),(F+'1',0,1),(F+'2',0,7),(F+'2',1,8),(F+'3',1,1),(F+'4',1,1),(F+'5',2,1),(F+'7',0,1),(F+'8',0,1),(F+'9',1,1),(F+'14',2,1),(F+'15',1,7),(F+'16',1,1),(F+'17',3,1),(F+'18',2,1),(F+'19',3,1),(F+'20',1,1),
(F+'22',1,1),(F+'23',1,1),(F+'24',2,7),(F+'24',3,8),(F+'25',3,1),(F+'26',1,1),(F+'27',2,1),(F+'28',0,1),(F+'29',1,1),(F+'31',0,1),(F+'32',0,1),(F+'33',0,1),(F+'34',0,1),(F+'35',1,7),(F+'37',1,1),(F+'38',2,1),(F+'39',1,1),(F+'40',0,1),(F+'41',2,1),
(F+'42',1,1),(F+'43',0,1),(F+'44',0,1),(F+'47',1,1),(F+'48',1,1),(F+'49',1,1),(F+'51',1,1),(F+'53',1,1),(F+'54',1,1),(F+'55',1,1),(F+'56',2,1),(F+'57',1,1),(F+'58',2,1),(F+'59',0,1),(F+'60',1,1),(F+'61',2,1),(F+'62',2,1),(F+'63',2,1),
('migrant_event.2',0,1),('MD_wacky.1',1,1),('MD_wacky.3',1,1),('AGRI_random.2',2,1),('corruption.7',1,1),('corruption.8',0,1),('corruption.9',0,1),('corruption.11',0,1),('corruption.13',0,1),('corruption.1',0,1),('corruption.3',0,1),('corruption.4',0,1),('corruption.10',1,1),('corruption.12',1,1),('corruption.14',1,1),('corruption.19',1,1)]
FARMS=8   # fewer farm districts than this: the answer that keeps the farm (marks 9)
FARM=[('internal_factions_events.31',1,9),('internal_factions_events.32',1,9),('internal_factions_events.33',1,9)]
FIX=[('internal_factions_events.44',0,6),('internal_factions_events.25',3,10),('internal_factions_events.35',1,10)]   # one-off prices a tiny country cannot pay (gen10k, fixev)
PORT=[('internal_factions_events.55',1,11)]   # no dockyard for a small country (gen10k, portev)
def use(more=False,farm=False,fix=False,port=None,ppa=False,ppx=0):
    global PPX
    PPX=ppx
    import gen10k
    if port is None:port=fix
    _use(more,farm,(FIX if fix else [])+(PORT if port else [])+(gen10k.PPA if ppa else []))
def _use(more,farm,FX):
    import focussim,gen10k
    B={}
    # more=2: the price-conscious answers only while the country is short of money
    M=[] if not more else MORE if more!=2 else [(i,n,7) for i,n,k in MORE if k!=8]
    for i,n,k in [z for z in gen10k.BEST if z[2] not in(9,10,11) and z[0]!='internal_factions_events.44']+(FARM if farm else [])+FX+M:B.setdefault(i,[]).append((n,k))
    import json,os
    PS=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/ppsave.json')) if PPX else {}
    def ans(F,i,n):
        # a financial collapse is announced and every point of Political Power counts: the answer that costs none (gen10k, ppsav)
        if i in PS and F.me.ex['pp']<150 and ('bankruptcy_incoming_collapse' in F.me.ex['missions'] or PPX>1 and F.me.ex['pp']<0):return PS[i]
        for k,c in B.get(i,()):
            W=F.W;m=W.lvl(W.main,'industrial_complex');g=W.main.v.get('gdp_total',0)
            if c==1 or c==2 and m<gen10k.MANY or c==3 and m>=gen10k.MANY or c==4 and g<gen10k.RICH or c==5 and g>=gen10k.RICH or c==6 and g<gen10k.TINY:return k
            if c==10:
                if g<gen10k.MINI:return k
                continue
            if c==11:
                if g<gen10k.PORT:return k
                continue
            if c==9:
                if W.lvl(W.main,'agriculture_district')<FARMS:return k
                continue
            if c>6 and (c==7)==(W.main.v.get('debt_rate',0)>.2*max(W.main.v.get('potential_income',0),.001)):return k
        return None
    focussim.Focus.ANS=ans
