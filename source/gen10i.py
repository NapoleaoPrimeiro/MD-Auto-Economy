"""Part I: weapon sales (expansion Arms Against Tyranny). Millennium Dawn pays the seller a fixed sum every week for each running
contract and weapon type, however few weapons the contract holds. The game gives mods no way to put weapons up for sale, so this
part only shows what your contracts pay and which of your spare weapons pay best"""
from dsl import *
import vers
# number, name of Millennium Dawn's price, names in the stock, how many count as spare, English, Portuguese
P_=lambda a,L:[f'{a}_plane_{x}airframe' for x in L]
TYPES=[
(1,'lrg_pln',P_('large',('','cas_','awacs_','air_transport_')),3,'large planes','aviões grandes'),
(2,'med_pln',P_('medium',('','fighter_','cas_','maritime_patrol_'))+P_('cv_medium',('','fighter_','cas_','maritime_patrol_','scout_','air_transport_')),3,'medium planes','aviões médios'),
(3,'trans_helo',['heavy_tank_amphibious_chassis'],3,'transport helicopters','helicópteros de transporte'),
(4,'sml_pln',P_('small',('','cas_','strike_','naval_bomber_'))+P_('cv_small',('','cas_','strike_','naval_bomber_')),5,'small planes','aviões pequenos'),
(5,'train',['train_equipment'],20,'trains','trens'),
(6,'atk_helo',['heavy_tank_chassis'],3,'attack helicopters','helicópteros de ataque'),
(7,'spaa',['medium_tank_aa_chassis'],10,'anti-air vehicles','veículos antiaéreos'),
(8,'mbt',['medium_tank_chassis'],20,'main battle tanks','tanques de batalha'),
(9,'hat',['H_AT_Equipment'],50,'heavy anti-tank weapons','armas antitanque pesadas'),
(10,'light_tank',['medium_tank_destroyer_chassis'],20,'light tanks','tanques leves'),
(11,'util',['util_vehicle_type'],100,'utility vehicles','veículos utilitários'),
(12,'spart',['medium_tank_artillery_chassis'],20,'self-propelled artillery','artilharia autopropulsada'),
(13,'ifv',['medium_tank_flame_chassis'],50,'infantry fighting vehicles','veículos de combate de infantaria'),
(14,'apc',['medium_tank_amphibious_chassis'],50,'armored personnel carriers','veículos blindados de transporte'),
(15,'aa',['AA_Equipment'],50,'anti-air weapons','armas antiaéreas'),
(16,'at',['L_AT_Equipment'],50,'light anti-tank weapons','armas antitanque leves'),
(17,'art',['artillery_equipment'],50,'artillery','artilharia'),
(18,'cnc',['cnc_equipment_type'],100,'command equipment','equipamentos de comando'),
(19,'inf',['infantry_weapons_type'],2000,'infantry weapons','armas de infantaria')]
DLC='has_dlc = "Arms Against Tyranny"'
def renamed():return [(e,k) for _,_,L,k,*_ in TYPES for e in L if e in vers.EQUIP]
def part():
    s='''
# Weapon sales, advice only: Millennium Dawn pays for every running contract, not for every weapon.
MDAE_market:
    v.sell := 0
    v.sell2 := 0
    v.sell_pay := 0
    v.sell_pay2 := 0
    v.make_pay := 0
    v.buy_pct := 0
    if {%s}:
        MDAE_read!
        t.m := max(mod.international_market_income_modifier + 1, 0)*g.base_unit_cost
'''%DLC
    for n,c,L,k,*_ in TYPES:
        cond=[f'{{MDAE_has_{e} = yes}}' if e in vers.EQUIP else f'{{has_equipment = {{ {e} > {k} }}}}' for e in L]
        s+=f'''        if {cond[0] if len(cond)==1 else 'any('+' | '.join(cond)+')'}:
            t.x := t.m*g.{c}_cost_mult
            if t.x > v.sell_pay:
                v.sell2 := v.sell
                v.sell_pay2 := v.sell_pay
                v.sell := {n}
                v.sell_pay := t.x
            elif t.x > v.sell_pay2:
                v.sell2 := {n}
                v.sell_pay2 := t.x
'''
    return s+'''        # nothing to spare: trains and convoys are what small countries want to buy
        t.y := g.train_cost_mult
        v.make_pay := max(g.convoy_cost_mult, t.y)*t.m
        # a contract that brings less than 0.1%% of GDP a year is not worth your clicks
        t.x := v.sell_pay*t.k
        if t.x < 0.1:
            v.sell := 0
        t.x := v.sell_pay2*t.k
        if t.x < 0.1:
            v.sell2 := 0
        t.x := v.make_pay*t.k
        if t.x < 0.1:
            v.make_pay := 0
        # more money than the economy can use
        if t.cash > 100 & t.bal > 5:
            v.sell := 0
            v.make_pay := 0
        # a purchase costs the same fixed sum every week, even for a single weapon
        if market_purchase_factories > 0:
            v.buy_pct := market_purchase_factories_cost_track*t.k
'''.replace('%%','%')
from_sold='check_variable = { market_sold_contracts > 0 }'
def rows():
    c=lambda x:f'check_variable = {{ {x} }}'
    return [(f'NOT = {{ {DLC} }}','MDAE_sales_none'),(f'{from_sold} {c("MDAE_sell > 0")}','MDAE_sales_more'),(from_sold,'MDAE_sales_run'),(c('MDAE_sell > 0'),'MDAE_sales_start'),(c('MDAE_make_pay > 0'),'MDAE_sales_make'),(None,'MDAE_sales_none')]
EN={'MDAE_sales_none':'',
'MDAE_sales_start':'\\nWeapon sales: offer your spare [MDAE_GetSell] on the international market. Every running contract pays you §G[?MDAE_sell_pay|2]B§! a week, however few weapons it holds: sell to many countries and negotiate market access with them.',
'MDAE_sales_more':'\\nWeapon sales: §Y[?market_sold_contracts|0]§! contracts pay you §G[?market_sold_value_track|2]B§! a week. Every new one for your spare [MDAE_GetSell] adds §G[?MDAE_sell_pay|2]B§! a week, however few weapons it holds.',
'MDAE_sales_run':'\\nWeapon sales: §Y[?market_sold_contracts|0]§! contracts pay you §G[?market_sold_value_track|2]B§! a week, however few weapons they hold.',
'MDAE_sales_make':'\\nWeapon sales: you have nothing to spare. One military factory for trains or one dockyard for convoys is enough: every running sale contract pays up to §G[?MDAE_make_pay|2]B§! a week, however few it holds.',
'MDAE_sell_two':'§Y[MDAE_GetSell1]§! and §Y[MDAE_GetSell2]§!','MDAE_sell_one':'§Y[MDAE_GetSell1]§!',
'MDAE_advice_buying':'Your weapon purchases cost §R[?market_purchase_factories_cost_track|2]B§! a week. The price is the same for one weapon and for a hundred: buy everything in one contract, and cancel the ones you do not need.'}
PT={'MDAE_sales_none':'',
'MDAE_sales_start':'\\nVenda de armas: ofereça [MDAE_GetSell] que sobram no mercado internacional. Cada contrato em andamento paga §G[?MDAE_sell_pay|2]B§! por semana, não importa quantas armas ele tenha: venda para muitos países e negocie acesso ao mercado com eles.',
'MDAE_sales_more':'\\nVenda de armas: §Y[?market_sold_contracts|0]§! contratos pagam §G[?market_sold_value_track|2]B§! por semana. Cada novo contrato dos seus [MDAE_GetSell] que sobram traz mais §G[?MDAE_sell_pay|2]B§! por semana, não importa quantas armas ele tenha.',
'MDAE_sales_run':'\\nVenda de armas: §Y[?market_sold_contracts|0]§! contratos pagam §G[?market_sold_value_track|2]B§! por semana, não importa quantas armas eles tenham.',
'MDAE_sales_make':'\\nVenda de armas: não sobra nada para vender. Uma fábrica militar para trens ou um estaleiro para comboios já basta: cada contrato de venda em andamento paga até §G[?MDAE_make_pay|2]B§! por semana, não importa a quantidade.',
'MDAE_sell_two':'§Y[MDAE_GetSell1]§! e §Y[MDAE_GetSell2]§!','MDAE_sell_one':'§Y[MDAE_GetSell1]§!',
'MDAE_advice_buying':'Suas compras de armas custam §R[?market_purchase_factories_cost_track|2]B§! por semana. O preço é o mesmo para uma arma ou para cem: compre tudo em um só contrato e cancele os que você não precisa.'}
for n,c,L,k,e,p in TYPES:EN[f'MDAE_sell_{n}']=e;PT[f'MDAE_sell_{n}']=p
