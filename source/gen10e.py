"""Part E: buttons, live panel, texts and the small files.  gen10e.py OUTDIR writes the complete mod into OUTDIR/MD_Auto_Economy"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from gen10d import *
import gen10h,gen10i,gen10k,gen10l,vers
import os,sys
VER=VT
ON='has_country_flag = MDAE_enabled'
SET=ON+' has_country_flag = MDAE_settings'
G='GFX_decision_generic_'
def yes(f):return f'has_country_flag = {f}'
def no(f):return f'NOT = {{ has_country_flag = {f} }}'
def var(c):return f'check_variable = {{ {c} }}'
# ---------------------------------------------------------------- buttons
TOGGLES=[ # key, flag, icon, English name, English text, Portuguese name, Portuguese text
('build','MDAE_no_build','construction','construction','Orders buildings, power plants and building slots.','construções','Encomenda construções, usinas e espaços para construir.'),
('taxes','MDAE_no_taxes','fundraising','taxes','Moves the corporate and population tax, one point at a time.','impostos','Ajusta o imposto das empresas e o da população, um ponto por vez.'),
('laws','MDAE_no_laws','political_discourse','budgets and laws','Budgets, currency, economic cycle, corruption, and the trade, employment, mining, healthcare, border and upkeep laws.','orçamentos e leis','Orçamentos, moeda, ciclo econômico, corrupção e as leis de comércio, emprego, mineração, saúde, fronteiras e manutenção.'),
('tricks','MDAE_no_tricks','fundraising','money tools','Prints money, sets the central bank rate, leases factories, and asks the IMF for a bailout in a deep crisis.','ferramentas de dinheiro','Imprime dinheiro, define os juros do banco central, aluga fábricas e pede um resgate ao FMI em uma crise grave.'),
('trade','MDAE_no_trade','operation','fuel imports','Buys fuel, oil and reactor fuel when you are running out.','importação de combustível','Compra combustível, petróleo e combustível nuclear quando está acabando.'),
('foreign','MDAE_no_foreign','decision','foreign deals','Signs treaties with rich countries so that their companies build in yours, accepts foreign investors, sends offers to friends, sells spare energy, asks the United Nations for aid and leaves their programs that only cost money.','negócios no exterior','Assina tratados com países ricos para que as empresas deles construam no seu, aceita investidores estrangeiros, envia ofertas a países amigos, vende energia que sobra, pede ajuda à ONU e sai dos programas dela que só custam dinheiro.'),
('sats','MDAE_no_sats','operation','satellites','Launches satellites one at a time for faster construction and more Political Power. Only for countries with a finished space program.','satélites','Lança satélites, um de cada vez, para construir mais rápido e ganhar mais poder político. Só para países com o programa espacial pronto.'),
('peace','MDAE_no_peace','decision','foreign policy law','Socialist and green governments earn more Political Power when they stay out of the affairs of others. This law makes it harder to start wars and to join factions, so switch it off if you plan a war.','lei de política externa','Governos socialistas e verdes ganham mais poder político quando não se metem nos assuntos dos outros. Essa lei dificulta começar guerras e entrar em facções: desligue se você planeja uma guerra.')]
TOGGLES=[x for x in TOGGLES if x[0]!='sats' or P['sats']]
if P['nat']:TOGGLES.append(('nation','MDAE_no_nation','decision','special decisions','Takes the special decisions of your own country that help the economy: mines, oil fields, dams, railways, reforms. Decisions about politics, the army and other countries stay yours.','decisões especiais','Usa as decisões especiais do seu próprio país que ajudam a economia: minas, petróleo, hidrelétricas, ferrovias, reformas. As decisões de política, exército e outros países continuam suas.'))
if P['docks']:TOGGLES.append(('docks','MDAE_no_docks','factory','dockyards','With the goal army, a country with a navy (3 dockyards or more) also gets one dockyard for every four military factories.','estaleiros','Com o objetivo exército, um país com marinha (3 estaleiros ou mais) também ganha um estaleiro para cada quatro fábricas militares.'))
D=[] # name, icon, visible, effect, available, en, en_desc, pt, pt_desc
def dec(n,icon,vis,eff,avail,*t):D.append((n,icon,vis,eff,avail,*t))
if not P['dual']:dec('MDAE_turn_on','construction',no('MDAE_enabled'),'custom_effect_tooltip = MDAE_turn_on_tt\n\t\t\thidden_effect = { MDAE_enable = yes }','',
 'Turn Auto Economy ON','Works for any country. Every action pays its normal price.','LIGAR a Economia Automática','Funciona com qualquer país. Cada ação paga o preço normal.')
dec('MDAE_settings_show','decision',ON+' '+no('MDAE_settings'),'set_country_flag = MDAE_settings','',
 'Show settings','Goal of the economy, end of the plan, Political Power kept for you, and switches for each part of the mod.','Mostrar configurações','Objetivo da economia, fim do plano, poder político guardado para você e botões para cada parte do mod.')
dec('MDAE_settings_hide','decision',SET,'clr_country_flag = MDAE_settings','',
 'Hide settings','','Esconder configurações','')
dec('MDAE_focus_other','decision',ON+' has_variable = MDAE_focus NOT = { check_variable = { MDAE_focus = 0 } }','hidden_effect = { MDAE_focus_skip = yes }','',
 'Suggest another national focus','Press this when you do not want the focus that shines now. The mod leaves it out for two years.','Sugerir outro foco nacional','Use quando você não quiser o foco que está brilhando agora. O mod deixa ele de fora por dois anos.')
MODES=[('auto',0,'industry','Mode: Automatic','Only economy in peace and in small wars. When your enemies have at least half your strength or you are losing land, every second new building is a military factory.','Modo: Automático','Só economia em tempos de paz e em guerras pequenas. Quando os inimigos têm pelo menos metade da sua força ou você está perdendo território, uma em cada duas novas construções é uma fábrica militar.'),
('civ',1,'factory','Mode: Civilian','Never builds military factories.','Modo: Civil','Nunca constrói fábricas militares.'),
('mil',2,'military','Mode: Military','Every second new building is a military factory. GDP grows more slowly.','Modo: Militar','Uma em cada duas novas construções é uma fábrica militar. O PIB cresce mais devagar.')]
if P['dual']:
    # the goal changes the whole way of running the country, so it is asked at the start, with its price
    MODES=[('civ',1,'factory','Goal: fastest growth','The biggest economy. It lives on debt and very high inflation, so after about two years military factories and dockyards make almost nothing. Good for long years of peace, and also the best start for a war that is ten or more years away: '+('name the year of the war in the settings, and the mod changes the goal to army in time.' if P['wary'] else 'change the goal to army about six years before it.')+' A financial collapse can happen on the way: then another party may come to power and your subjects go free.','Objetivo: crescimento máximo','A maior economia. Vive de dívida e de inflação muito alta, por isso depois de uns dois anos as fábricas militares e os estaleiros quase param. Serve para muitos anos de paz e também é o melhor começo para uma guerra daqui a dez anos ou mais: '+('diga o ano da guerra nas configurações, e o mod troca o objetivo para exército a tempo.' if P['wary'] else 'mude o objetivo para exército uns seis anos antes dela.')+' No caminho pode haver um colapso financeiro: aí outro partido pode chegar ao poder e os seus países subordinados ficam livres.'),
    ('auto',0,'industry','Goal: balanced','Good growth with little debt and low inflation, and military factories work normally. In a serious war (enemies with at least half your strength, or you are losing land) every second new building is a military factory.','Objetivo: equilíbrio','Bom crescimento com pouca dívida e inflação baixa, e as fábricas militares funcionam normalmente. Numa guerra séria (inimigos com pelo menos metade da sua força, ou você perdendo território) uma em cada duas novas construções é uma fábrica militar.'),
    ('mil',2,'military','Goal: army','For a war in the next ten years: every second new building is a military factory, with little debt and low inflation. After years of fastest growth it first brings inflation down, and builds military factories as soon as they can work again.','Objetivo: exército','Para uma guerra nos próximos dez anos: uma em cada duas novas construções é uma fábrica militar, com pouca dívida e inflação baixa. Depois de anos de crescimento máximo, primeiro baixa a inflação e constrói fábricas militares assim que elas puderem voltar a produzir.')]
if P['dual']:
    for k,n,ic,en,ent,pt,ptt in reversed(MODES):   # shown first in the list
        D.insert(0,('MDAE_turn_on_'+k,ic,no('MDAE_enabled'),'custom_effect_tooltip = MDAE_turn_on_tt\n\t\t\thidden_effect = {\n\t\t\t\tset_variable = { MDAE_mode = '+str(n)+' }\n\t\t\t\tMDAE_enable = yes\n\t\t\t}','',
          en.replace('Goal: ','Turn Auto Economy ON: '),ent+' Works for any country, and every action pays its normal price.',pt.replace('Objetivo: ','LIGAR a Economia Automática: '),ptt+' Funciona com qualquer país, e cada ação paga o preço normal.'))
# the second question at the start: how long will the game last? The buttons stay until one is pressed, and come back when the plan is over
PLAN_EN='Factories pay off after years, offices and farms raise the GDP at once, and the mod picks the moment to change from one to the other. So your answer matters: in tests the right one made the economy about 10% bigger in games of 5 to 7 years. You can change the year later in the settings.'
PLAN_PT='Fábricas só compensam depois de anos, escritórios e fazendas aumentam o PIB na hora, e o mod escolhe o momento de passar de um para o outro. Por isso sua resposta importa: nos testes, a resposta certa deixou a economia uns 10% maior em partidas de 5 a 7 anos. Dá para mudar o ano depois, nas configurações.'
_i=len([x for x in D if x[0].startswith('MDAE_turn_on')])
for j,(n,en,pt) in enumerate(((P['plan5'],'I will play about 5 to 7 years','Vou jogar uns 5 a 7 anos'),(P['plan10'],'I will play about 10 years','Vou jogar uns 10 anos'),(15,'I will play about 15 years','Vou jogar uns 15 anos'),(25,'I will play 20 years or more','Vou jogar 20 anos ou mais'))):
    D.insert(_i+j,(f'MDAE_plan_{j+1}','industry',ON+' '+no('MDAE_plan_set'),f'hidden_effect = {{\n\t\t\t\tset_variable = {{ MDAE_end_year = global.year }}\n\t\t\t\tadd_to_variable = {{ MDAE_end_year = {n} }}\n\t\t\t\tset_country_flag = MDAE_plan_set\n\t\t\t}}','',en,PLAN_EN,pt,PLAN_PT))
for k,n,ic,*t in MODES:
    dec('MDAE_mode_'+k,ic,SET+f' NOT = {{ {var(f"MDAE_mode = {n}")} }}',f'set_variable = {{ MDAE_mode = {n} }}','',*t)
if P['wary']:
    _N={6:('six','seis')}[P['wary']]
    _EN=f'Military factories need years to be built, and high inflation needs years to come down. So the mod changes the goal to army {_N[0]} years before the war, and a window tells you.'
    _PT=f'Fábricas militares levam anos para ficar prontas, e a inflação alta leva anos para baixar. Por isso o mod troca o objetivo para exército {_N[1]} anos antes da guerra, e uma janela avisa você.'
    dec('MDAE_war_set','military',SET+' '+var('MDAE_war_year < 1'),'hidden_effect = {\n\t\t\t\tset_variable = { MDAE_war_year = global.year }\n\t\t\t\tadd_to_variable = { MDAE_war_year = 10 }\n\t\t\t\tclr_country_flag = MDAE_war_ready\n\t\t\t}','',
     'I am planning a war','Starts with a war in ten years. Then set the right year with the buttons that appear. '+_EN,'Estou planejando uma guerra','Começa com uma guerra daqui a dez anos. Depois acerte o ano com os botões que aparecem. '+_PT)
    dec('MDAE_war_later','military',SET+' '+var('MDAE_war_year > 0'),'add_to_variable = { MDAE_war_year = 1 }',var('MDAE_war_year < 2100'),
     'Plan the war for one year later',_EN,'Planejar a guerra para um ano depois',_PT)
    dec('MDAE_war_sooner','military',SET+' '+var('MDAE_war_year > 0'),'add_to_variable = { MDAE_war_year = -1 }',var('MDAE_war_year > global.year'),
     'Plan the war for one year earlier',_EN,'Planejar a guerra para um ano antes',_PT)
    dec('MDAE_war_none','military',SET+' '+var('MDAE_war_year > 0'),'hidden_effect = {\n\t\t\t\tif = {\n\t\t\t\t\tlimit = { has_country_flag = MDAE_war_ready '+var('MDAE_mode = 2')+' }\n\t\t\t\t\tset_variable = { MDAE_mode = MDAE_war_old }\n\t\t\t\t}\n\t\t\t\tclr_country_flag = MDAE_war_ready\n\t\t\t\tset_variable = { MDAE_war_year = 0 }\n\t\t\t}','',
     'No war planned any more','If the mod had already changed the goal to army for this war, your old goal comes back.','Não planejo mais nenhuma guerra','Se o mod já tinha trocado o objetivo para exército por causa dessa guerra, seu objetivo antigo volta.')
dec('MDAE_year_up','industry',SET,'add_to_variable = { MDAE_end_year = 5 } set_country_flag = MDAE_plan_set',var('MDAE_end_year < 2100'),
 'Plan 5 years longer','Set this to the year you expect to stop playing. A later year means more civilian factories first.','Planejar 5 anos a mais','Escolha o ano em que você pretende parar de jogar. Um ano mais distante significa mais fábricas civis primeiro.')
dec('MDAE_year_down','industry',SET,'add_to_variable = { MDAE_end_year = -5 } set_country_flag = MDAE_plan_set',var('MDAE_end_year > MDAE_year_floor'),
 'Plan 5 years shorter','Set this to the year you expect to stop playing. An earlier year means offices and farms sooner.','Planejar 5 anos a menos','Escolha o ano em que você pretende parar de jogar. Um ano mais próximo significa escritórios e fazendas antes.')
dec('MDAE_pp_up','political_discourse',SET,'add_to_variable = { MDAE_keep_pp = 50 }',var('MDAE_keep_pp < 1000'),
 'Keep 50 more Political Power for me','The mod only spends Political Power above this amount.','Guardar mais 50 de poder político para mim','O mod só gasta o poder político acima desse valor.')
dec('MDAE_pp_down','political_discourse',SET,'add_to_variable = { MDAE_keep_pp = -50 }',var('MDAE_keep_pp > 0'),
 'Keep 50 less Political Power for me','The mod only spends Political Power above this amount.','Guardar menos 50 de poder político para mim','O mod só gasta o poder político acima desse valor.')
if P['docks']:
    dec('MDAE_docks_on','factory',SET+' check_variable = { MDAE_mode = 2 } num_of_naval_factories < 3 '+no('MDAE_docks')+' '+no('MDAE_no_docks'),'set_country_flag = MDAE_docks','',
     'Build up a navy: order dockyards too','Your country has fewer than 3 dockyards, so the mod builds none. Press this if you want a navy: one dockyard for every four military factories, in states at the sea.','Criar uma marinha: encomendar estaleiros também','Seu país tem menos de 3 estaleiros, então o mod não constrói nenhum. Use se você quer uma marinha: um estaleiro para cada quatro fábricas militares, em estados no litoral.')
    dec('MDAE_docks_off','factory',SET+' has_country_flag = MDAE_docks','clr_country_flag = MDAE_docks','',
     'No navy: stop ordering dockyards','','Sem marinha: parar de encomendar estaleiros','')
for k,f,ic,en,ent,pt,ptt in TOGGLES:
    dec(f'MDAE_{k}_stop',ic,SET+' '+no(f),f'set_country_flag = {f}'+(' hidden_effect = { MDAE_end_fuel_order = yes }' if k=='trade' and P['stopf'] else ''),'',f'Pause {en}',ent+' Pause it to do this yourself.',f'Pausar {pt}',ptt+' Pause para fazer isso você mesmo.')
    dec(f'MDAE_{k}_go',ic,SET+' '+yes(f),f'clr_country_flag = {f}','',f'§RPaused§! - resume {en}',ent,f'§RPausado§! - retomar {pt}',ptt)
if P['rec']:
    dec('MDAE_record_stop','decision',SET+' '+no('MDAE_no_record'),'set_country_flag = MDAE_no_record','','Stop recording the game','The mod writes the economy of your country into the log of the game: a short line every week, everything once a month, and all countries once a year. It changes nothing in the game. After playing, open SAVE_LOGS.bat in the folder MD_Auto_Economy to keep it in a folder of its own.','Parar de gravar a partida','O mod anota a economia do seu país no registro do jogo: uma linha curta por semana, tudo uma vez por mês e todos os países uma vez por ano. Não muda nada no jogo. Depois de jogar, abra SAVE_LOGS.bat na pasta MD_Auto_Economy para guardar tudo em uma pasta própria.')
    dec('MDAE_record_go','decision',SET+' '+yes('MDAE_no_record'),'clr_country_flag = MDAE_no_record','','§RNot recording§! - record the game again','The mod writes the economy of your country into the log of the game: a short line every week, everything once a month, and all countries once a year. It changes nothing in the game. After playing, open SAVE_LOGS.bat in the folder MD_Auto_Economy to keep it in a folder of its own.','§RSem gravar§! - voltar a gravar a partida','O mod anota a economia do seu país no registro do jogo: uma linha curta por semana, tudo uma vez por mês e todos os países uma vez por ano. Não muda nada no jogo. Depois de jogar, abra SAVE_LOGS.bat na pasta MD_Auto_Economy para guardar tudo em uma pasta própria.')
dec('MDAE_forget_orders','construction',SET,'set_variable = { MDAE_forget = 1 }',f"OR = {{ {var('MDAE_open > 0')} {var('MDAE_open_power > 0')} }}",
 'I emptied my construction queue','Press this after deleting buildings from the queue yourself. The mod then orders new ones next week.','Esvaziei minha fila de construção','Use depois de apagar construções da fila. O mod encomenda novas na semana seguinte.')
dec('MDAE_turn_off','construction',ON,'custom_effect_tooltip = MDAE_turn_off_tt\n\t\t\thidden_effect = { MDAE_disable = yes }','',
 'Turn Auto Economy OFF','Stops all automatic actions. Buildings already ordered stay in your queue. Leased factories keep costing money until you give them back in the Economy window.','DESLIGAR a Economia Automática','Para todas as ações automáticas. As construções já encomendadas ficam na fila. As fábricas alugadas continuam custando dinheiro até você devolvê-las na janela de Economia.')
def decisions():
    s='MDAE_category = {'
    for n,ic,vis,eff,av,*_ in D:
        s+=f'\n\t{n} = {{\n\t\ticon = {G}{ic}\n\t\tcost = 0\n\t\tfire_only_once = no\n\t\tvisible = {{ {vis} }}\n'
        if av:s+=f'\t\tavailable = {{ {av} }}\n'
        s+='\t\tcomplete_effect = {\n'+(f'\t\t\tlog = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: button {n[5:]}"\n' if P['rec'] else '')+f'\t\t\t{eff}\n\t\t}}\n\t\tai_will_do = {{ factor = 0 }}\n\t}}\n'
    return s+'}\n'
CATEGORY='''MDAE_category = {
	allowed = { always = yes }
	icon = GFX_decision_category_generic_economy
	priority = 200
	visible = { is_ai = no }
}
'''
ONACT=open(HERE+'base_on_actions.txt').read()
# the research list follows every finished technology, so it is made anew each day
ONACT=ONACT.replace('on_actions = {\n','''on_actions = {
	on_daily = {
		effect = {
			if = {
				limit = {
					is_ai = no
					has_country_flag = MDAE_enabled
					has_capitulated = no
				}
				MDAE_research = yes
				MDAE_focus_advice = yes
			}
		}
	}
''',1);assert 'MDAE_research' in ONACT
if P['crs']:
    _a='''				MDAE_weekly = yes
			}
''';assert ONACT.count(_a)==1
    ONACT=ONACT.replace(_a,_a+'''			# the weeks until a financial collapse also count while the automation is off
			else_if = {
				limit = { is_ai = no }
				MDAE_watch = yes
			}
''')
if P['rec']:
    for _w,_x in(('on_weekly',gen10l.ON_WEEK),('on_monthly',gen10l.ON_MONTH)):
        _a=f'\t{_w} = {{\n\t\teffect = {{\n';assert ONACT.count(_a)==1;ONACT=ONACT.replace(_a,_a+_x)
# ---------------------------------------------------------------- names of moves and buildings
MOVES={11:('More money for bureaucracy','Mais dinheiro para a burocracia'),12:('Less money for bureaucracy','Menos dinheiro para a burocracia'),
21:('More money for the police','Mais dinheiro para a polícia'),22:('Less money for the police','Menos dinheiro para a polícia'),
31:('More money for education','Mais dinheiro para a educação'),32:('Less money for education','Menos dinheiro para a educação'),
41:('More money for healthcare','Mais dinheiro para a saúde'),42:('Less money for healthcare','Menos dinheiro para a saúde'),
51:('More money for social programs','Mais dinheiro para programas sociais'),52:('Less money for social programs','Menos dinheiro para programas sociais'),
62:('Less money for the military','Menos dinheiro para os militares'),
71:('Higher corporate tax','Imposto das empresas mais alto'),72:('Lower corporate tax','Imposto das empresas mais baixo'),
73:('Higher population tax','Imposto da população mais alto'),74:('Lower population tax','Imposto da população mais baixo'),
75:('Leaving the research program of the United Nations','Saída do programa de pesquisa da ONU'),76:('Leaving the industry program of the United Nations','Saída do programa de indústria da ONU'),77:('Leaving the development fund of the United Nations','Saída do fundo de desenvolvimento da ONU'),
81:('Next step of the economic cycle','Próxima fase do ciclo econômico'),82:('Less corruption','Menos corrupção'),83:('More open trade law','Lei de comércio mais aberta'),
84:('Looser employment law','Lei trabalhista mais flexível'),85:('Stricter employment law','Lei trabalhista mais rígida'),86:('Looser mining law','Lei de mineração mais flexível'),
87:('Cheaper upkeep of infrastructure','Manutenção mais barata da infraestrutura'),88:('Normal upkeep of infrastructure','Manutenção normal da infraestrutura'),
89:('More private healthcare','Saúde mais privada'),90:('More public healthcare','Saúde mais pública'),91:('Printing money','Imprimir dinheiro'),
92:('Lower central bank rate','Juros do banco central mais baixos'),93:('Higher central bank rate','Juros do banco central mais altos'),94:('A new building slot','Um novo espaço para construir'),
95:('A new research slot','Um novo espaço de pesquisa'),96:('An investment offer to a friendly country','Uma oferta de investimento a um país amigo'),97:('Selling spare energy to a neighbor','Venda de energia a um vizinho'),
98:('A reform to calm the protests','Uma reforma para acalmar os protestos'),99:('Appeasing the rebels','Acalmar os rebeldes'),163:('Money for the leaders of the protests','Dinheiro para os líderes dos protestos'),164:('Promises to calm the protests','Promessas para acalmar os protestos'),165:('A demand of the protesters','Uma exigência dos manifestantes'),101:('Tax relief to calm the protests','Alívio de impostos para acalmar os protestos'),
102:('A jobs program to calm the protests','Um programa de empregos para acalmar os protestos'),
103:('Looser border law','Lei de fronteiras mais flexível'),151:('No women in the military','Sem mulheres nas forças armadas'),152:('Foreign policy: local security only','Política externa: só segurança local'),153:('Foreign policy: isolation','Política externa: isolamento'),154:('Cheaper officer training','Treinamento de oficiais mais barato'),155:('Partial draft instead of volunteers','Alistamento parcial em vez de voluntários'),156:('Draft army','Serviço militar obrigatório'),157:('Defensive nuclear doctrine','Doutrina nuclear defensiva'),104:('Currency backed by gold','Moeda com lastro em ouro'),105:('Currency backed by silver','Moeda com lastro em prata'),
106:('Currency backed by gold and silver','Moeda com lastro em ouro e prata'),107:('Japanese yen as reserve currency','Iene japonês como moeda de reserva'),108:('Bitcoin as reserve currency','Bitcoin como moeda de reserva'),
109:('No foreign reserve currency','Nenhuma moeda de reserva estrangeira'),111:('A bailout from the IMF','Um resgate do FMI'),**({162:('A cheap loan from the IMF','Um empréstimo barato do FMI')} if P['imfl'] else {}),**({191:('A request to the most influential country to take over debt','Um pedido ao país mais influente para assumir dívida'),192:('A request to the second most influential country to take over debt','Um pedido ao segundo país mais influente para assumir dívida')} if P['ask'] else {}),**({193:('Bankruptcy by choice, before the financial collapse','Calote por conta própria, antes do colapso financeiro')} if P['fleew'] else {}),112:('Faster productivity in a state','Produtividade mais rápida num estado'),160:('An investment treaty with a rich country','Um tratado de investimento com um país rico'),161:('A trade agreement with a rich country','Um acordo comercial com um país rico'),113:('Less open trade law','Lei de comércio mais fechada'),114:('Reactor fuel for the nuclear plants','Combustível nuclear para as usinas'),115:('Aid from the United Nations','Ajuda da ONU'),140:('Bankruptcy','Falência'),0:('Nothing yet','Nada ainda')}
MOVES.update(FNAMES)
for _k,_n in(('wom',(151,)),('offl',(154,)),('cons',(155,156)),('nukl',(157,))):
    if not P[_k]:
        for _i in _n:MOVES.pop(_i)
BNAMES={1:('Civilian factory','Fábrica civil'),2:('Offices','Escritórios'),3:('Agriculture district','Distrito agrícola'),4:('Microchip plant','Fábrica de microchips'),5:('Composite plant','Fábrica de compósitos'),
6:('Synthetic refinery','Refinaria sintética'),7:('Military factory','Fábrica militar'),8:('Internet station','Estação de internet'),9:('Rail terminal','Terminal ferroviário'),10:('Infrastructure','Infraestrutura'),11:('Fossil power plant','Usina a combustível fóssil'),12:('Strategic resource reserve','Reserva de recursos estratégicos'),0:('Nothing yet','Nada ainda')}
if P['docks']:BNAMES[13]=('Dockyard','Estaleiro')
NAT=[]   # (number, text) of the special decisions: Millennium Dawn's own names, a plain one where it has none
if P['nat']:
    import gen10m,natrev;gen10m.parts();MOVES[999]=('A special decision of your country','Uma decisão especial do seu país');_L=natrev.loc();NAT=[(i,n if n in _L else 'MDAE_m_999') for i,n in sorted(gen10m.NAMES.items())]
# ---------------------------------------------------------------- live texts
def text(cond,key):
    return '\ttext = {\n'+(f'\t\ttrigger = {{ {cond} }}\n' if cond else '')+f'\t\tlocalization_key = {key}\n\t}}\n'
NAMED={'railway_system_03':('Railways, step 3 (after Post Conventional Railways)','Ferrovias, etapa 3 (depois de Post Conventional Railways)')}
def mdkeys(c={}):
    """every text name of Millennium Dawn 2.0.3 and 2.1 in English"""
    if not c:
        import glob,re,pickle
        L=glob.glob(vers.SP+'md203/localisation/**/*_l_english.yml',recursive=True)+glob.glob(vers.SP+'md/localisation/**/*_l_english.yml',recursive=True);sig=(len(L),sum(os.path.getsize(f) for f in L));p=vers.SP+'data/cache_mdkeys.pkl'
        if os.path.exists(p):
            s,k=pickle.load(open(p,'rb'))
            if s==sig:c.update(k);return c
        for f in L:
            for k in re.findall(r'^\s*([\w.\-]+):\d*\s*"',open(f,encoding='utf-8-sig',errors='ignore').read(),re.M):c[k]=1
        pickle.dump((sig,dict(c)),open(p+str(os.getpid()),'wb'));os.replace(p+str(os.getpid()),p)
    return c
def named(k):
    """the text name of a technology or focus of Millennium Dawn; the few that have no text there get one here"""
    if k in mdkeys():return k
    import re
    n='MDAE_name_'+re.sub(r'\W','_',k);a,b=NAMED.get(k,(k.replace('_',' '),)*2);EN[n]=a;PT[n]=b;return n
def both_names(cond,t):
    """a technology that has another name in Millennium Dawn 2.1 gets two rows"""
    return ([(var(cond)+' MDAE_new_version = yes',vers.TECH[t])] if t in vers.TECH else [])+[(var(cond),named(t))]
def defined(name,rows):return f'defined_text = {{\n\tname = {name}\n'+''.join(text(c,k) for c,k in rows)+'}\n'
UNREACH=var('MDAE_cycle_price > 1000')
# in a slump that a national problem causes, solving that problem is also what ends the protests
SLUMP='OR = { has_idea = depression has_idea = recession }'
ADVICE=[('bankrupt','has_active_mission = bankruptcy_incoming_collapse'),
('army',var('MDAE_army_pct > 25')+' has_war = no'),
('debt','OR = { AND = { '+var('MDAE_debt_pct > 250')+' '+var('interest_rate > 14')+' } '+var('MDAE_debt_year > 15')+' }'),
('japan','OR = { has_idea = JAP_entrenched_demand_shortfall_idea_1 has_idea = JAP_entrenched_demand_shortfall_idea_2 has_idea = JAP_entrenched_demand_shortfall_idea_3 } NOT = { has_completed_focus = JAP_cash_transfers_households }'),
('brazil','OR = { has_idea = BRA_idea_crippled_currency_one has_idea = BRA_idea_crippled_currency_two }'),
('locked',SLUMP+' NOT = { MDAE_cycle_can_climb = yes }'),
('cycle',SLUMP+' MDAE_cycle_can_climb = yes '+UNREACH),
('revolt','has_active_mission = MD_incoming_revolt'),
('imf','has_active_mission = cheap_loan_from_the_imf_mission'),
('bailout','has_country_flag = MDAE_x_bailout'),
('protest','has_active_mission = MD_incoming_protest_movement'),
('fuel','has_country_flag = MDAE_dry'),
('reactor',var('MDAE_reactor_lost > 0')+' '+var('MDAE_reactor_left < 26')),
('locked','NOT = { MDAE_cycle_can_climb = yes } NOT = { has_idea = economic_boom }'),
('cycle','MDAE_cycle_can_climb = yes '+UNREACH),
('stability','has_stability < 0.25'),
('buying',var('MDAE_buy_pct > 0.5')),
('corrupt','NOT = { MDAE_corruption_can_drop = yes } NOT = { has_idea = corruption_level_01 }'),
('slots','has_country_flag = MDAE_enabled '+var('MDAE_free < 3')),
('friend','NOT = { has_country_flag = MDAE_no_foreign } '+var('MDAE_almost > 0')),
('pp','has_political_power > 1200'),
('',None)]
if P['dual']:
    GROW=var('MDAE_mode = 1')
    ADVICE=[('war',GROW+' has_war = yes OR = { enemies_strength_ratio > 0.5 surrender_progress > 0.1 }'),('collapse',GROW+' has_active_mission = bankruptcy_incoming_collapse')]+ADVICE
    if P['homeh']:
        # the one thing the mod cannot do itself: sending divisions home. It helps at once and needs no Political Power
        ADVICE.insert([k for k,_ in ADVICE].index('collapse'),('home','has_war = no '+var(f"MDAE_army_pct > {P['homeh']}")+' OR = { has_active_mission = bankruptcy_incoming_collapse '+var('MDAE_tight > 0.25')+' }'))
    # with this goal a big debt is no reason to worry
    ADVICE=[(k,c+' NOT = { '+GROW+' }') if k=='debt' else (k,c) for k,c in ADVICE]
    ADVICE.insert(len(ADVICE)-1,('plan',GROW));ADVICE.insert([k for k,_ in ADVICE].index('protest'),('calm',var('MDAE_mode = 2')+' '+var('inflation_rate_var > 0.6')))
if P['twice']:
    # Millennium Dawn has its own automation of taxes and budgets (Automation Settings): two automations would undo each other's work and pay for every change
    _f=lambda l:'OR = { '+' '.join(f'has_country_flag = automation_{x}' for x in l)+' }'
    ADVICE.insert(1 if P['dual'] else 0,('twice','has_country_flag = MDAE_enabled OR = { AND = { NOT = { has_country_flag = MDAE_no_taxes } '+_f(('population_tax','corporate_tax'))+' } AND = { NOT = { has_country_flag = MDAE_no_laws } '+_f([f'budget_{x}' for x in('bureaucracy','crime_fighting','education_budget','health_budget','social_budget','military_spending')])+' } }'))
# special projects that help the economy; they need the expansion Gotterdammerung and a click
def project(p,more=''):return f'has_dlc = "Gotterdammerung" {more} NOT = {{ is_special_project_completed = sp:{p} }} NOT = {{ is_special_project_being_researched = sp:{p} }}'
LAB='any_owned_state = { nuclear_facility > 0 }'
MAGLEV=project('sp_improved_maglev_trains','OR = { has_tech = railway_system_05 original_tag = CHI }')
WATER=project('sp_atmospheric_water_recycling')
DRONE=project('sp_agriculture_drone','has_tech = agriculture_5')
# a country without chip or composite plants gets them from a special project: about 10% and 5% more GDP after ten to fifteen years. The higher steps of the composites need the project too
CHIPS=project('sp_microchip_production','has_tech = microprocessors NOT = { has_tech = microchip_production_1 }')
COMPOS=project('sp_composite_production')
SPS=(('chip','sp_microchip_production',CHIPS),('compos','sp_composite_production',COMPOS),('maglev','sp_improved_maglev_trains',MAGLEV),('water','sp_atmospheric_water_recycling',WATER),('drone','sp_agriculture_drone',DRONE))
# one facility works on one project at a time: nothing to do while one of them runs
BUSY='has_dlc = "Gotterdammerung" OR = { '+' '.join(f'is_special_project_being_researched = sp:{p}' for _,p,_c in SPS)+' }'
PROJECTS=[('none',BUSY),('lab',f'{var("MDAE_lab_ok = 1")} NOT = {{ {LAB} }} OR = {{ '+' '.join(f'AND = {{ {c} }}' for k,_,c in SPS if k!='drone')+' }')]+[(k,f'{LAB} {c}') for k,_,c in SPS]+[('none',None)]
TECHS=[(3,var('MDAE_tech4 > 0')),(2,var('MDAE_tech3 > 0')),(1,var('MDAE_tech2 > 0')),(0,var('MDAE_tech1 > 0')),('none',None)]
def sloc():
    s=defined('MDAE_GetStatus',[(no('MDAE_enabled'),'MDAE_status_off'),(None,'MDAE_status_on')])
    s+=defined('MDAE_GetMode',[(var('MDAE_mode = 1'),'MDAE_mode_name_civ'),(var('MDAE_mode = 2'),'MDAE_mode_name_mil'),(None,'MDAE_mode_name_auto')])
    if P['wary']:s+=defined('MDAE_GetWar',[(var('MDAE_war_year > 0')+' has_country_flag = MDAE_war_ready','MDAE_war_near'),(var('MDAE_war_year > 0'),'MDAE_war_far'),(None,'MDAE_empty_war')])
    if P['wsign']:s+=defined('MDAE_GetFoe',[(var('MDAE_foe > 0'),'MDAE_foe_some'),(None,'MDAE_foe_none')])
    s+=defined('MDAE_GetAdvice',[(c,'MDAE_advice_'+(k or 'none')) for k,c in ADVICE])
    s+=defined('MDAE_GetGrowth',[(var('MDAE_year_growth = 0'),'MDAE_growth_wait'),(var('MDAE_year_growth < 0'),'MDAE_growth_bad'),(None,'MDAE_growth_good')])
    s+=defined('MDAE_GetSaving',[(var('MDAE_goal = 0'),'MDAE_saving_none'),(None,'MDAE_saving')])
    s+=defined('MDAE_GetKeep',[(var('MDAE_keep_pp > 0'),'MDAE_keep_some'),(None,'MDAE_keep_none')])
    s+=defined('MDAE_GetFocus',[*([('has_country_flag = MDAE_pp_first','MDAE_focus_wait')] if P['fpause'] else []),(var('MDAE_focus_party = 1'),'MDAE_focus_party'),('NOT = { '+var('MDAE_focus = 0')+' }','MDAE_focus_some'),(None,'MDAE_focus_none')])
    FN=gen10h.names();s+=defined('MDAE_GetFocusName',[(var(f'MDAE_focus < {b+1}'),f'MDAE_fn_{t}') for t,a,b,l in FN]+[(None,'MDAE_b_0')])
    for t,a,b,l in FN:s+=defined(f'MDAE_GetFocus_{t}',[(var(f'MDAE_focus = {n}'),named(i)) for n,i in l]+[(None,'MDAE_b_0')])
    s+=defined('MDAE_GetTechs',[(c,f'MDAE_techs_{k}') for k,c in TECHS])
    for i in range(1,5):s+=defined(f'MDAE_GetTech{i}',[z for n,t in gen10g.names() for z in both_names(f'MDAE_tech{i} = {n}',t)]+[(None,'MDAE_techs_none')])
    s+=defined('MDAE_GetProject',[(c,'MDAE_project_'+k) for k,c in PROJECTS])
    if P['evans']:s+=''.join(defined(*z) for z in gen10k.rows())
    s+=defined('MDAE_GetSales',gen10i.rows())+defined('MDAE_GetSell',[(var('MDAE_sell2 > 0'),'MDAE_sell_two'),(None,'MDAE_sell_one')])
    for k,q in((1,''),(2,'2')):s+=defined(f'MDAE_GetSell{k}',[(var(f'MDAE_sell{q} = {n}'),f'MDAE_sell_{n}') for n,*_ in gen10i.TYPES]+[(None,'MDAE_b_0')])
    paused=' '.join(yes(f) for _,f,*_ in TOGGLES)
    s+=defined('MDAE_GetPaused',[(f'OR = {{ {paused} }}','MDAE_paused'),(None,'MDAE_paused_none')])
    for n,v_,T,k in(('MDAE_GetAction','MDAE_last_action',MOVES,'MDAE_m_'),('MDAE_GetGoal','MDAE_goal',MOVES,'MDAE_m_'),('MDAE_GetBuilding','MDAE_last_building',BNAMES,'MDAE_b_')):
        s+=defined(n,[(var(f'{v_} = {i}'),f'{k}{i}') for i in T if i and i!=999]+([(var(f'{v_} = {i}'),x) for i,x in NAT] if T is MOVES else [])+[(None,k+'0')])
    return s
EN={'MDAE_category':'Auto Economy','MDAE_category_desc':'[MDAE_GetStatus]',
'MDAE_status_off':'Auto Economy is §ROFF§!.\\n\\nTurn it on and it runs your economy: construction, taxes, budgets, laws, debt, economic cycle, corruption, power and protests. It also shows which national focus and which research help your economy most. Politics and war stay yours.',
'MDAE_status_on':'Auto Economy is §GON§!   ·   Mode: §Y[MDAE_GetMode]§!   ·   Plan until: §Y[?MDAE_end_year|0]§![MDAE_GetPaused][MDAE_GetKeep]\\n\\n'
 '§HEconomy§!\\nGDP: §Y[?gdp_total|1]B§! (when switched on: [?MDAE_start_gdp|1]B)\\nGrowth last year: [MDAE_GetGrowth]\\nWeekly balance: §Y[?treasury_rate|+2]B§!   ·   Treasury: §Y[?treasury|1]B§!\\nDebt: §Y[?debt|1]B§! ([?MDAE_debt_pct|0]% of GDP) at §Y[?interest_rate|1]%§! interest\\nStability: §Y[?stability|%0]§!   ·   Inflation: §Y[?inflation_rate_var|%1]§!   ·   Unemployment: §Y[?total_unemployed_percentage_display|%0]§!\\n\\n'
 '§HConstruction§!\\nCivilian factories free to build: §Y[?MDAE_civs_free|0]§! of [?num_of_civilian_factories|0]\\nOrdered and not finished: §Y[?MDAE_open|0]§! buildings and §Y[?MDAE_open_power|0]§! power plants\\nLast order: §Y[MDAE_GetBuilding]§!\\n\\n'
 '§HDecisions§!\\nLast one: §Y[MDAE_GetAction]§!\\nSaving for: [MDAE_GetSaving]\\n\\n'
 '§HYour part§!\\nNational focus: [MDAE_GetFocus]\\nResearch next: [MDAE_GetTechs][MDAE_GetProject][MDAE_GetSales]\\n§YAdvice:§! [MDAE_GetAdvice]',
'MDAE_focus_some':'§Y[MDAE_GetFocusName]§! (it shines in your focus tree)','MDAE_focus_party':'§Y[MDAE_GetFocusName]§! (it shines in your focus tree). It is also a political choice: if you do not want it, the button below gives you another one',**({'MDAE_focus_wait':'§Ynone for now, leave the slot empty.§! Every focus costs 1 Political Power a day, and your country needs it now to avoid the financial collapse'} if P['fpause'] else {}),'MDAE_focus_none':'none of my list can start now, or the ones left cost too much for your economy. §YChoose one yourself and do not leave the slot empty.§! A political path, a party or a law opens more focuses for the economy, and they then show up here',
'MDAE_techs_none':'§Ynothing left that helps the economy§!','MDAE_techs_0':'§Y[MDAE_GetTech1]§!','MDAE_techs_1':'§Y[MDAE_GetTech1]§!, then §Y[MDAE_GetTech2]§!','MDAE_techs_2':'§Y[MDAE_GetTech1]§!, then §Y[MDAE_GetTech2]§! and §Y[MDAE_GetTech3]§!',
'MDAE_techs_3':'§Y[MDAE_GetTech1]§!, then §Y[MDAE_GetTech2]§!, §Y[MDAE_GetTech3]§! and §Y[MDAE_GetTech4]§!',
'MDAE_project_none':'','MDAE_project_lab':'\\nSpecial project: build a §Y$nuclear_facility$§! and put a scientist in it. Projects that make your economy grow faster start there. It costs as much as one and a half civilian factories and pays off after about ten years.',
'MDAE_project_chip':'\\nSpecial project: start §Y$sp_microchip_production$§! in your $nuclear_facility$. Then your country can build microchip plants, which raise your GDP a lot. It needs one breakthrough from a scientist there, takes about three years more, and uses 6 chromium and 12 tungsten while it runs.',
'MDAE_project_compos':'\\nSpecial project: start §Y$sp_composite_production$§! in your $nuclear_facility$. Then your country can build composite plants, which raise your GDP a lot. It needs one breakthrough from a scientist there, takes about three years more, and uses 9 chromium and 9 rubber while it runs.',
'MDAE_project_maglev':'\\nSpecial project: start §Y$sp_improved_maglev_trains$§! in your $nuclear_facility$. Productivity then grows 30% faster.',
'MDAE_project_water':'\\nSpecial project: start §Y$sp_atmospheric_water_recycling$§! in your $nuclear_facility$. Farms then make 15% more. It needs one breakthrough, which a scientist there earns with time.',
'MDAE_project_drone':'\\nSpecial project: start §Y$sp_agriculture_drone$§! in your $nuclear_facility$. Farms then make 15% more with fewer workers.',
'MDAE_growth_wait':'§Yknown after 12 months§!','MDAE_growth_good':'§G[?MDAE_year_growth|1]%§!','MDAE_growth_bad':'§R[?MDAE_year_growth|1]%§!',
'MDAE_saving_none':'§Ynothing, all good moves are done§!','MDAE_saving':'§Y[MDAE_GetGoal]§! ([?political_power|0] of [?MDAE_goal_cost|0] Political Power)',
'MDAE_keep_none':'','MDAE_keep_some':'\\nPolitical Power kept for you: §Y[?MDAE_keep_pp|0]§!','MDAE_paused_none':'','MDAE_paused':'\\n§RSome parts are paused. See the settings.§!',
'MDAE_mode_name_auto':'Automatic','MDAE_mode_name_civ':'Civilian','MDAE_mode_name_mil':'Military',
'MDAE_advice_bankrupt':'Bankruptcy is close. Avoid every new expense. In the bankruptcy decisions, IMF concessions and selling factories lower what you owe.',
'MDAE_advice_army':'Your land army costs [?MDAE_army_pct|0]% of your GDP every year, too much for this economy. Delete the divisions you do not need: an army half as big can mean a much bigger economy in ten years.',
'MDAE_advice_debt':'This debt cannot be paid back any more. When Millennium Dawn allows it, the mod declares bankruptcy: that cuts three quarters of it, but causes a depression and gives two other countries more influence over you. Pause the money tools if you do not want that.',
'MDAE_advice_revolt':'A revolt is coming. It goes away when protest strength reaches 0 (now [?protest_strength|0]). Avoid wars and focuses that cost stability.',
'MDAE_advice_imf':'You pay no interest while the IMF loan runs. The budget has to be balanced within a year or you lose a factory, so avoid new expenses.',
'MDAE_advice_bailout':'The mod asked the IMF for a bailout. When the IMF wants something in return, agree: refusing makes building slower and debt dearer.',
'MDAE_advice_slots':'Almost every building slot is used. Pick national focuses that add building slots.',
'MDAE_advice_protest':'People are protesting. The mod raises budgets and makes promises to calm them. Avoid wars and focuses that cost stability.',
'MDAE_advice_fuel':'Fuel is short and no country sells more oil. The research list above now puts the technologies that save fuel first.',
'MDAE_advice_reactor':'Your nuclear plants have reactor fuel for [?MDAE_reactor_left|0] more weeks and no country sells you any. Improve relations with a country that makes it, for example Russia, China, India, Germany, the Netherlands or the United Kingdom.',
'MDAE_advice_japan':'Japan is stuck in a lost decade. Do these focuses first: Toward a Decade of Brilliance, Declare a Price Target, Direct Household Support, Aggressive Public Investment. The mod then does the decisions they unlock.',
'MDAE_advice_brazil':'A weak currency locks your economic cycle. Do these focuses first: Reevaluate Our Crippled Currency, Nossa Economia, Pay Back the IMF.',
'MDAE_advice_locked':'Your economic cycle is locked by a national problem. Do the national focus that solves it as early as you can.',
'MDAE_advice_cycle':'The next step of the economic cycle costs [?MDAE_cycle_price|0] Political Power, far more than normal, because of a national problem. Do the national focus that solves it as early as you can: a recession also feeds protests.',
'MDAE_advice_stability':'Stability is very low. Pick national focuses and advisors that add stability.',
'MDAE_advice_corrupt':'A national problem keeps your corruption high. Do the national focus that solves it.',
'MDAE_advice_friend':'Companies from [?MDAE_almost.GetNameWithFlag] may invest in your country this year. Improve relations until it likes you [?MDAE_almost_need|0] points more: the mod can then sign treaties that bring far more of them.',
'MDAE_advice_pp':'The mod has more Political Power than it needs. Spend some on advisors, politics or diplomacy.',
'MDAE_advice_none':'Nothing special. Follow the list above, the mod does the rest.',
'MDAE_turn_on_tt':'Starts to build and to run the economy by itself. Millennium Dawn\'s own tax and budget automation is paused while this is on.',
'MDAE_turn_off_tt':'Gives your old Millennium Dawn automation settings back.'}
if P['dual']:
    EN['MDAE_status_on']=EN['MDAE_status_on'].replace('Mode: §Y','Goal: §Y');EN.update({'MDAE_mode_name_auto':'Balanced','MDAE_mode_name_civ':'Fastest growth','MDAE_mode_name_mil':'Army',
    'MDAE_status_off':EN['MDAE_status_off']+'\\n\\n§YChoose a goal below.§! You can change it later in the settings.',
    'MDAE_advice_plan':'Nothing special. Debt and high inflation are part of this goal: they make everything grow faster, except weapons. Follow the list above, the mod does the rest.',
    'MDAE_advice_calm':'Inflation is still so high that military factories make little or nothing. The mod brings it down by up to 40 points a year. Until then, buy weapons from other countries if you need them.',
    'MDAE_advice_war':'You are in a serious war, and with the goal §Yfastest growth§! military factories make almost nothing. Choose §Yarmy§! in the settings. It takes years until they work normally again, so buy weapons from other countries meanwhile.',
    'MDAE_advice_twice':'Millennium Dawn is changing your taxes or budgets by itself too, and this mod then changes them back. That wastes Political Power. Open the $AUTOMATION_SETTINGS_TITLE$ of Millennium Dawn, page $AUTOMATION_SETTINGS_ECONOMY_PAGE$, and switch off taxes and budgets there.',
    'MDAE_advice_home':'Your debt grows too fast, and your land army costs [?MDAE_army_pct|0]% of your GDP every year. The fastest help: send about half of your divisions home (§Y[?MDAE_army_half|0]§! of [?num_armies|0]). Select them and press Delete. That saves money from the first day, costs no Political Power, and the weapons go back to your stockpile.',
    'MDAE_advice_collapse':'Interest is higher than your income. If that lasts until the financial collapse, your debt is cut, but another party may come to power and your subjects go free. The mod asks the IMF for help when it can. You can still avoid it with IMF concessions or by selling factories in the bankruptcy decisions.'})
PT={'MDAE_category':'Economia Automática','MDAE_category_desc':'[MDAE_GetStatus]',
'MDAE_status_off':'A Economia Automática está §RDESLIGADA§!.\\n\\nLigue e ela cuida da sua economia: construções, impostos, orçamentos, leis, dívida, ciclo econômico, corrupção, energia e protestos. Ela também mostra qual foco nacional e qual pesquisa ajudam mais a sua economia. Política e guerra continuam com você.',
'MDAE_status_on':'A Economia Automática está §GLIGADA§!   ·   Modo: §Y[MDAE_GetMode]§!   ·   Plano até: §Y[?MDAE_end_year|0]§![MDAE_GetPaused][MDAE_GetKeep]\\n\\n'
 '§HEconomia§!\\nPIB: §Y[?gdp_total|1]B§! (ao ligar: [?MDAE_start_gdp|1]B)\\nCrescimento no último ano: [MDAE_GetGrowth]\\nSaldo semanal: §Y[?treasury_rate|+2]B§!   ·   Tesouro: §Y[?treasury|1]B§!\\nDívida: §Y[?debt|1]B§! ([?MDAE_debt_pct|0]% do PIB) com juros de §Y[?interest_rate|1]%§!\\nEstabilidade: §Y[?stability|%0]§!   ·   Inflação: §Y[?inflation_rate_var|%1]§!   ·   Desemprego: §Y[?total_unemployed_percentage_display|%0]§!\\n\\n'
 '§HConstrução§!\\nFábricas civis livres para construir: §Y[?MDAE_civs_free|0]§! de [?num_of_civilian_factories|0]\\nEncomendadas e não prontas: §Y[?MDAE_open|0]§! construções e §Y[?MDAE_open_power|0]§! usinas\\nÚltima encomenda: §Y[MDAE_GetBuilding]§!\\n\\n'
 '§HDecisões§!\\nÚltima: §Y[MDAE_GetAction]§!\\nJuntando para: [MDAE_GetSaving]\\n\\n'
 '§HSua parte§!\\nFoco nacional: [MDAE_GetFocus]\\nPesquise a seguir: [MDAE_GetTechs][MDAE_GetProject][MDAE_GetSales]\\n§YConselho:§! [MDAE_GetAdvice]',
'MDAE_focus_some':'§Y[MDAE_GetFocusName]§! (ele brilha na sua árvore de focos)','MDAE_focus_party':'§Y[MDAE_GetFocusName]§! (ele brilha na sua árvore de focos). Ele também é uma escolha política: se não quiser, o botão abaixo mostra outro',**({'MDAE_focus_wait':'§Ynenhum por enquanto, deixe vazio.§! Cada foco custa 1 de Poder Político por dia, e o seu país precisa dele agora para evitar o colapso financeiro'} if P['fpause'] else {}),'MDAE_focus_none':'nenhum da minha lista pode começar agora, ou os que faltam custam caro demais para a sua economia. §YEscolha um você mesmo e não deixe vazio.§! Um caminho político, um partido ou uma lei abre mais focos para a economia, e depois eles aparecem aqui',
'MDAE_techs_none':'§Ynão falta nada que ajude a economia§!','MDAE_techs_0':'§Y[MDAE_GetTech1]§!','MDAE_techs_1':'§Y[MDAE_GetTech1]§!, depois §Y[MDAE_GetTech2]§!','MDAE_techs_2':'§Y[MDAE_GetTech1]§!, depois §Y[MDAE_GetTech2]§! e §Y[MDAE_GetTech3]§!',
'MDAE_techs_3':'§Y[MDAE_GetTech1]§!, depois §Y[MDAE_GetTech2]§!, §Y[MDAE_GetTech3]§! e §Y[MDAE_GetTech4]§!',
'MDAE_project_none':'','MDAE_project_lab':'\\nProjeto especial: construa uma §Y$nuclear_facility$§! e coloque um cientista nela. É lá que começam projetos que fazem a economia crescer mais rápido. Ela custa tanto quanto uma fábrica civil e meia e compensa depois de uns dez anos.',
'MDAE_project_chip':'\\nProjeto especial: comece §Y$sp_microchip_production$§! na sua $nuclear_facility$. Depois o seu país pode construir fábricas de microchips, que aumentam muito o PIB. Precisa de um avanço científico, que um cientista lá consegue com o tempo, leva mais uns três anos e usa 6 de cromo e 12 de tungstênio enquanto está em andamento.',
'MDAE_project_compos':'\\nProjeto especial: comece §Y$sp_composite_production$§! na sua $nuclear_facility$. Depois o seu país pode construir fábricas de compósitos, que aumentam muito o PIB. Precisa de um avanço científico, que um cientista lá consegue com o tempo, leva mais uns três anos e usa 9 de cromo e 9 de borracha enquanto está em andamento.',
'MDAE_project_maglev':'\\nProjeto especial: comece §Y$sp_improved_maglev_trains$§! na sua $nuclear_facility$. A produtividade passa a crescer 30% mais rápido.',
'MDAE_project_water':'\\nProjeto especial: comece §Y$sp_atmospheric_water_recycling$§! na sua $nuclear_facility$. As fazendas passam a produzir 15% mais. Precisa de um avanço científico, que um cientista lá consegue com o tempo.',
'MDAE_project_drone':'\\nProjeto especial: comece §Y$sp_agriculture_drone$§! na sua $nuclear_facility$. As fazendas passam a produzir 15% mais com menos trabalhadores.',
'MDAE_growth_wait':'§Yaparece depois de 12 meses§!','MDAE_growth_good':'§G[?MDAE_year_growth|1]%§!','MDAE_growth_bad':'§R[?MDAE_year_growth|1]%§!',
'MDAE_saving_none':'§Ynada, todas as boas jogadas já foram feitas§!','MDAE_saving':'§Y[MDAE_GetGoal]§! ([?political_power|0] de [?MDAE_goal_cost|0] de poder político)',
'MDAE_keep_none':'','MDAE_keep_some':'\\nPoder político guardado para você: §Y[?MDAE_keep_pp|0]§!','MDAE_paused_none':'','MDAE_paused':'\\n§RAlgumas partes estão pausadas. Veja as configurações.§!',
'MDAE_mode_name_auto':'Automático','MDAE_mode_name_civ':'Civil','MDAE_mode_name_mil':'Militar',
'MDAE_advice_bankrupt':'A falência está perto. Evite qualquer gasto novo. Nas decisões de falência, concessões ao FMI e a venda de fábricas diminuem o que você deve.',
'MDAE_advice_army':'Seu exército terrestre custa [?MDAE_army_pct|0]% do seu PIB por ano, demais para esta economia. Apague as divisões de que você não precisa: metade do exército pode significar uma economia muito maior em dez anos.',
'MDAE_advice_debt':'Essa dívida não pode mais ser paga. Quando o Millennium Dawn permite, o mod declara falência: isso corta três quartos dela, mas causa uma depressão e dá a dois outros países mais influência sobre você. Pause as ferramentas de dinheiro se não quiser isso.',
'MDAE_advice_revolt':'Uma revolta está a caminho. Ela acaba quando a força dos protestos chega a 0 (agora [?protest_strength|0]). Evite guerras e focos que custam estabilidade.',
'MDAE_advice_imf':'Você não paga juros enquanto o empréstimo do FMI está ativo. O orçamento precisa ser equilibrado em um ano, senão você perde uma fábrica. Evite gastos novos.',
'MDAE_advice_bailout':'O mod pediu um resgate ao FMI. Quando o FMI quiser algo em troca, aceite: recusar deixa a construção mais lenta e a dívida mais cara.',
'MDAE_advice_slots':'Quase todos os espaços para construir estão ocupados. Escolha focos nacionais que dão espaços para construir.',
'MDAE_advice_protest':'O povo está protestando. O mod aumenta orçamentos e faz promessas para acalmar. Evite guerras e focos que custam estabilidade.',
'MDAE_advice_fuel':'Falta combustível e nenhum país vende mais petróleo. A lista de pesquisa acima agora coloca primeiro as tecnologias que economizam combustível.',
'MDAE_advice_reactor':'Suas usinas nucleares têm combustível para mais [?MDAE_reactor_left|0] semanas e nenhum país vende para você. Melhore as relações com um país que produz, por exemplo Rússia, China, Índia, Alemanha, Holanda ou Reino Unido.',
'MDAE_advice_japan':'O Japão está preso numa década perdida. Faça primeiro estes focos: Toward a Decade of Brilliance, Declare a Price Target, Direct Household Support, Aggressive Public Investment. Depois o mod faz as decisões que eles liberam.',
'MDAE_advice_brazil':'A moeda fraca trava seu ciclo econômico. Faça primeiro estes focos: Reevaluate Our Crippled Currency, Nossa Economia, Pay Back the IMF.',
'MDAE_advice_locked':'Seu ciclo econômico está travado por um problema nacional. Faça o quanto antes o foco nacional que resolve isso.',
'MDAE_advice_cycle':'A próxima fase do ciclo econômico custa [?MDAE_cycle_price|0] de poder político, muito mais que o normal, por causa de um problema nacional. Faça o quanto antes o foco nacional que resolve isso: a recessão também alimenta os protestos.',
'MDAE_advice_stability':'A estabilidade está muito baixa. Escolha focos nacionais e conselheiros que dão estabilidade.',
'MDAE_advice_corrupt':'Um problema nacional mantém sua corrupção alta. Faça o foco nacional que resolve isso.',
'MDAE_advice_friend':'Empresas de [?MDAE_almost.GetNameWithFlag] podem investir no seu país este ano. Melhore as relações até esse país gostar de você [?MDAE_almost_need|0] pontos a mais: aí o mod pode assinar tratados que trazem muito mais delas.',
'MDAE_advice_pp':'O mod tem mais poder político do que precisa. Gaste um pouco com conselheiros, política ou diplomacia.',
'MDAE_advice_none':'Nada de especial. Siga a lista acima, o mod faz o resto.',
'MDAE_turn_on_tt':'Começa a construir e a cuidar da economia sozinha. A automação de impostos e orçamento do próprio Millennium Dawn fica pausada enquanto isto está ligado.',
'MDAE_turn_off_tt':'Devolve suas configurações antigas de automação do Millennium Dawn.'}
if P['dual']:
    PT['MDAE_status_on']=PT['MDAE_status_on'].replace('Modo: §Y','Objetivo: §Y');PT.update({'MDAE_mode_name_auto':'Equilíbrio','MDAE_mode_name_civ':'Crescimento máximo','MDAE_mode_name_mil':'Exército',
    'MDAE_status_off':PT['MDAE_status_off']+'\\n\\n§YEscolha um objetivo abaixo.§! Dá para mudar depois nas configurações.',
    'MDAE_advice_plan':'Nada de especial. Dívida e inflação alta fazem parte deste objetivo: elas fazem tudo crescer mais rápido, menos as armas. Siga a lista acima, o mod faz o resto.',
    'MDAE_advice_calm':'A inflação ainda está tão alta que as fábricas militares produzem pouco ou nada. O mod baixa a inflação em até 40 pontos por ano. Até lá, compre armas de outros países se precisar.',
    'MDAE_advice_war':'Você está numa guerra séria, e com o objetivo §Ycrescimento máximo§! as fábricas militares quase não produzem. Escolha §Yexército§! nas configurações. Elas levam anos para voltar ao normal, então compre armas de outros países enquanto isso.',
    'MDAE_advice_twice':'O Millennium Dawn também está mudando seus impostos ou orçamentos sozinho, e este mod depois muda de volta. Isso desperdiça poder político. Abra $AUTOMATION_SETTINGS_TITLE$ do Millennium Dawn, página $AUTOMATION_SETTINGS_ECONOMY_PAGE$, e desligue ali os impostos e os orçamentos.',
    'MDAE_advice_home':'Sua dívida cresce rápido demais, e o seu exército terrestre custa [?MDAE_army_pct|0]% do seu PIB por ano. A ajuda mais rápida: mande cerca de metade das divisões para casa (§Y[?MDAE_army_half|0]§! de [?num_armies|0]). Selecione-as e aperte Delete. Isso poupa dinheiro desde o primeiro dia, não custa poder político, e as armas voltam para o seu estoque.',
    'MDAE_advice_collapse':'Os juros estão maiores que a sua renda. Se isso durar até o colapso financeiro, sua dívida é cortada, mas outro partido pode chegar ao poder e os seus países subordinados ficam livres. O mod pede ajuda ao FMI quando pode. Você ainda pode evitar isso com concessões ao FMI ou vendendo fábricas nas decisões de falência.'})
for n,ic,vis,eff,av,en,end,pt,ptd in D:
    EN[n]=en;EN[n+'_desc']=end;PT[n]=pt;PT[n+'_desc']=ptd
for T,k in((MOVES,'MDAE_m_'),(BNAMES,'MDAE_b_')):
    for i,(a,b) in T.items():EN[f'{k}{i}']=a;PT[f'{k}{i}']=b
if P['wary']:
    # windows: name, picture, title and text, answers with their effects
    _w=('six','seis')
    EN['MDAE_status_on']=EN['MDAE_status_on'].replace('[MDAE_GetPaused]','[MDAE_GetWar][MDAE_GetPaused]',1);PT['MDAE_status_on']=PT['MDAE_status_on'].replace('[MDAE_GetPaused]','[MDAE_GetWar][MDAE_GetPaused]',1)
    EN.update({'MDAE_empty_war':'','MDAE_war_far':f'\\nWar planned for §Y[?MDAE_war_year|0]§!: the goal changes to army {_w[0]} years before it','MDAE_war_near':'\\nWar planned for §Y[?MDAE_war_year|0]§!: the goal is army until it is over'})
    PT.update({'MDAE_empty_war':'','MDAE_war_far':f'\\nGuerra planejada para §Y[?MDAE_war_year|0]§!: o objetivo muda para exército {_w[1]} anos antes','MDAE_war_near':'\\nGuerra planejada para §Y[?MDAE_war_year|0]§!: o objetivo é exército até ela acabar'})
    READY='MDAE_get_ready = yes' if P['wsign'] else 'set_variable = { MDAE_mode = 2 }'
    SETM=lambda n:f'set_variable = {{ MDAE_mode = {n} }}'
    EVENTS=[('mdae.1','GFX_military_exercise','MDAE_ev_war',
      ('Auto Economy: a serious war','Your enemies have at least half your strength, or you are losing land. Your goal is §Yfastest growth§!, and with it the high inflation leaves military factories almost standing still.\\n\\nWith the goal §Yarmy§! the mod brings inflation down by up to 40 points a year and builds military factories as soon as they can work again. That takes years, so buy weapons from other countries meanwhile.'),
      ('Economia Automática: uma guerra séria','Seus inimigos têm pelo menos metade da sua força, ou você está perdendo território. Seu objetivo é §Ycrescimento máximo§!, e com ele a inflação alta deixa as fábricas militares quase paradas.\\n\\nCom o objetivo §Yexército§! o mod baixa a inflação em até 40 pontos por ano e constrói fábricas militares assim que elas puderem voltar a produzir. Isso leva anos, então compre armas de outros países enquanto isso.'),
      [('Change the goal to army','Trocar o objetivo para exército',READY),('Change the goal to balanced','Trocar o objetivo para equilíbrio',SETM(0)),('Keep growing, I can handle this war','Continuar crescendo, eu dou conta dessa guerra','')]),
     ('mdae.2','GFX_military_exercise','MDAE_ev_plan',
      ('Auto Economy: getting ready for your war','You planned a war for §Y[?MDAE_war_year|0]§!. From now on the goal is §Yarmy§!: the mod brings inflation down, so that military factories work at full speed, and every second new building is a military factory.\\n\\nThe economy grows more slowly in these years.'),
      ('Economia Automática: preparando sua guerra','Você planejou uma guerra para §Y[?MDAE_war_year|0]§!. A partir de agora o objetivo é §Yexército§!: o mod baixa a inflação para as fábricas militares trabalharem a todo vapor, e uma em cada duas novas construções é uma fábrica militar.\\n\\nA economia cresce mais devagar nesses anos.'),
      [('Good','Certo',''),('The war can wait one more year','A guerra pode esperar mais um ano','add_to_variable = { MDAE_war_year = 1 }\n\t\t\tset_variable = { MDAE_mode = MDAE_war_old }\n\t\t\tclr_country_flag = MDAE_war_ready')]),
     ('mdae.3','GFX_military_exercise','MDAE_ev_peace',
      ('Auto Economy: peace again?','The war you got ready for is over or did not come, and your country is at peace. The goal is still §Yarmy§!, and with it the economy grows much more slowly.\\n\\nDo you want the goal from before the war back? If the war can still come, plan it again in the settings.'),
      ('Economia Automática: paz de novo?','A guerra para a qual você se preparou acabou ou não veio, e seu país está em paz. O objetivo ainda é §Yexército§!, e com ele a economia cresce bem mais devagar.\\n\\nQuer de volta o objetivo de antes da guerra? Se a guerra ainda pode vir, planeje ela de novo nas configurações.'),
      [('Stay with the goal army','Continuar com o objetivo exército',''),('Back to the goal from before','Voltar ao objetivo de antes','set_variable = { MDAE_mode = MDAE_war_old }')])]
    if P['wsign']:
        EN.update({'MDAE_foe_none':'','MDAE_foe_some':'\\n§RA war may be coming:§! §Y[?MDAE_foe.GetName]§! is justifying a war against you, or already has a reason for one'})
        PT.update({'MDAE_foe_none':'','MDAE_foe_some':'\\n§RPode vir uma guerra:§! §Y[?MDAE_foe.GetName]§! está justificando uma guerra contra você ou já tem um motivo'})
        for _T in(EN,PT):_T['MDAE_status_on']=_T['MDAE_status_on'].replace('[MDAE_GetWar]','[MDAE_GetWar][MDAE_GetFoe]',1)
        EVENTS.append(('mdae.4','GFX_military_exercise','MDAE_ev_foe',
         ('Auto Economy: a war may be coming','§Y[?MDAE_foe.GetName]§! is justifying a war against you, or already has a reason for one, and has at least half your strength. The war can come soon, or never.\\n\\nWith the goal §Yarmy§! every second new building is a military factory. New factories take time, and after years of fastest growth it takes years until they work at full speed. So also buy weapons from other countries now, and send divisions to the border.'),
         ('Economia Automática: pode vir uma guerra','§Y[?MDAE_foe.GetName]§! está justificando uma guerra contra você ou já tem um motivo, e tem pelo menos metade da sua força. A guerra pode vir logo, ou nunca.\\n\\nCom o objetivo §Yexército§! uma em cada duas novas construções é uma fábrica militar. Fábricas novas demoram, e depois de anos de crescimento máximo leva anos até elas trabalharem a todo vapor. Então compre também armas de outros países agora e mande divisões para a fronteira.'),
         [('Change the goal to army','Trocar o objetivo para exército',READY),('Keep my goal','Manter meu objetivo','')]))
    for _id,_pic,_k,_e,_p,_o in EVENTS:
        EN[_k+'_t'],EN[_k+'_d']=_e;PT[_k+'_t'],PT[_k+'_d']=_p
        for _i,(_a,_b,_x) in enumerate(_o):EN[f'{_k}_{_i+1}']=_a;PT[f'{_k}_{_i+1}']=_b
def events():
    s='add_namespace = mdae\n'
    for i,pic,k,_e,_p,O in EVENTS:
        s+=f'\ncountry_event = {{\n\tid = {i}\n\ttitle = {k}_t\n\tdesc = {k}_d\n\tpicture = {pic}\n\tis_triggered_only = yes\n'+(f'\n\timmediate = {{ log = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: window {i}" }}\n' if P['rec'] else '')
        for n,(_a,_b,x) in enumerate(O):s+=f'\n\toption = {{\n\t\tname = {k}_{n+1}\n'+(f'\t\tlog = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: answer {n+1} in window {i}"\n' if P['rec'] else '')+(f'\t\thidden_effect = {{\n\t\t\t{x}\n\t\t}}\n' if x else '')+'\t}\n'
        s+='}\n'
    return s
import readme;README=readme.txt()   # the same text as on the web page (readme13.md)
DESC=f'''version="{VER}"
tags={{
	"Gameplay"
	"Utilities"
}}
name="Auto Economy for Millennium Dawn"
supported_version="1.19.*"
dependencies={{
	"Millennium Dawn: A Modern Day Mod"
	"Millennium Dawn: Developer Version"
}}
'''
LANGS=('french','german','japanese','korean','polish','russian','simp_chinese','spanish')
def full(out):
    EN.update(gen10i.EN);PT.update(gen10i.PT)
    if P['evans']:EN.update(gen10k.EN);PT.update(gen10k.PT)
    M=out+'/MD_Auto_Economy';assert EN.keys()==PT.keys();assert not [k for t in(EN,PT) for k,v in t.items() if '"' in v]
    for t,*_ in gen10h.names():EN[f'MDAE_fn_{t}']=PT[f'MDAE_fn_{t}']=f'[MDAE_GetFocus_{t}]'
    def w(p,s,bom=False,crlf=False):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        open(p,'w',encoding='utf-8-sig' if bom else 'utf-8',newline='\r\n' if crlf else '\n').write(s)
    write(M)
    w(M+'/common/on_actions/MDAE_on_actions.txt',ONACT);w(M+'/common/decisions/MDAE_decisions.txt',decisions());w(M+'/common/decisions/categories/MDAE_categories.txt',CATEGORY)
    w(M+'/common/scripted_localisation/MDAE_scripted_localisation.txt',sloc())
    if P['wary']:w(M+'/events/MDAE_events.txt',events())
    if P['rec']:   # the small Windows program that puts the record of the games into a folder
        import shutil
        for f in('SAVE_LOGS.bat','save_logs.ps1'):shutil.copy(HERE+'logtool/'+f,M+'/'+f)
    w(M+'/common/scripted_effects/MDAE_focus_effects.txt',gen10h.script())
    # the other languages of the game show the English text instead of raw code names
    for lang,t in(('english',EN),('braz_por',PT),*((x,EN) for x in LANGS)):
        w(f'{M}/localisation/{lang}/MDAE_l_{lang}.yml',f'l_{lang}:\n'+''.join(f' {k}:0 "{v}"\n' for k,v in t.items()),bom=True)
    # the best answer in the windows of economic events gets a mark
    if P['evans']:
        for lang,t in gen10k.texts().items():w(f'{M}/localisation/{lang}/replace/MDAE_events_l_{lang}.yml',f'l_{lang}:\n'+''.join(f' {k}:0 "{v}"\n' for k,v in t.items()),bom=True)
    w(M+'/descriptor.mod',DESC);w(out+'/MD_Auto_Economy.mod',DESC+'path="mod/MD_Auto_Economy"\n');w(out+'/README.txt',README,crlf=True)
if __name__=='__main__':
    o=sys.argv[1] if len(sys.argv)>1 else HERE+'build/full'
    full(o);print('texts',len(EN),'buttons',len(D),'moves',len(MOVES))
