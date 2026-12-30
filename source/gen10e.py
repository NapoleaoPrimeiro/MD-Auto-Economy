"""Part E: buttons, live panel, texts and the small files.  gen10e.py OUTDIR writes the complete mod into OUTDIR/MD_Auto_Economy"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from gen10d import *
import os,sys
VER='1.1'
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
('foreign','MDAE_no_foreign','decision','foreign deals','Accepts foreign investors, sends offers to friends, sells spare energy, asks the United Nations for aid and leaves their programs that only cost money.','negócios no exterior','Aceita investidores estrangeiros, envia ofertas a países amigos, vende energia que sobra, pede ajuda à ONU e sai dos programas dela que só custam dinheiro.')]
D=[] # name, icon, visible, effect, available, en, en_desc, pt, pt_desc
def dec(n,icon,vis,eff,avail,*t):D.append((n,icon,vis,eff,avail,*t))
dec('MDAE_turn_on','construction',no('MDAE_enabled'),'custom_effect_tooltip = MDAE_turn_on_tt\n\t\t\thidden_effect = { MDAE_enable = yes }','',
 'Turn Auto Economy ON','Works for any country. Every action pays its normal price.','LIGAR a Economia Automática','Funciona com qualquer país. Cada ação paga o preço normal.')
dec('MDAE_settings_show','decision',ON+' '+no('MDAE_settings'),'set_country_flag = MDAE_settings','',
 'Show settings','Goal of the economy, end of the plan, Political Power kept for you, and switches for each part of the mod.','Mostrar configurações','Objetivo da economia, fim do plano, poder político guardado para você e botões para cada parte do mod.')
dec('MDAE_settings_hide','decision',SET,'clr_country_flag = MDAE_settings','',
 'Hide settings','','Esconder configurações','')
MODES=[('auto',0,'industry','Mode: Automatic','Only economy in peace and in small wars. When your enemies have at least half your strength or you are losing land, every second new building is a military factory.','Modo: Automático','Só economia em tempos de paz e em guerras pequenas. Quando os inimigos têm pelo menos metade da sua força ou você está perdendo território, uma em cada duas novas construções é uma fábrica militar.'),
('civ',1,'factory','Mode: Civilian','Never builds military factories.','Modo: Civil','Nunca constrói fábricas militares.'),
('mil',2,'military','Mode: Military','Every second new building is a military factory. GDP grows more slowly.','Modo: Militar','Uma em cada duas novas construções é uma fábrica militar. O PIB cresce mais devagar.')]
for k,n,ic,*t in MODES:
    dec('MDAE_mode_'+k,ic,SET+f' NOT = {{ {var(f"MDAE_mode = {n}")} }}',f'set_variable = {{ MDAE_mode = {n} }}','',*t)
dec('MDAE_year_up','industry',SET,'add_to_variable = { MDAE_end_year = 5 }',var('MDAE_end_year < 2100'),
 'Plan 5 years longer','Set this to the year you expect to stop playing. A later year means more civilian factories first.','Planejar 5 anos a mais','Escolha o ano em que você pretende parar de jogar. Um ano mais distante significa mais fábricas civis primeiro.')
dec('MDAE_year_down','industry',SET,'add_to_variable = { MDAE_end_year = -5 }',var('MDAE_end_year > MDAE_year_floor'),
 'Plan 5 years shorter','Set this to the year you expect to stop playing. An earlier year means offices and farms sooner.','Planejar 5 anos a menos','Escolha o ano em que você pretende parar de jogar. Um ano mais próximo significa escritórios e fazendas antes.')
dec('MDAE_pp_up','political_discourse',SET,'add_to_variable = { MDAE_keep_pp = 50 }',var('MDAE_keep_pp < 1000'),
 'Keep 50 more Political Power for me','The mod only spends Political Power above this amount.','Guardar mais 50 de poder político para mim','O mod só gasta o poder político acima desse valor.')
dec('MDAE_pp_down','political_discourse',SET,'add_to_variable = { MDAE_keep_pp = -50 }',var('MDAE_keep_pp > 0'),
 'Keep 50 less Political Power for me','The mod only spends Political Power above this amount.','Guardar menos 50 de poder político para mim','O mod só gasta o poder político acima desse valor.')
for k,f,ic,en,ent,pt,ptt in TOGGLES:
    dec(f'MDAE_{k}_stop',ic,SET+' '+no(f),f'set_country_flag = {f}','',f'Pause {en}',ent+' Pause it to do this yourself.',f'Pausar {pt}',ptt+' Pause para fazer isso você mesmo.')
    dec(f'MDAE_{k}_go',ic,SET+' '+yes(f),f'clr_country_flag = {f}','',f'§RPaused§! - resume {en}',ent,f'§RPausado§! - retomar {pt}',ptt)
dec('MDAE_forget_orders','construction',SET,'set_variable = { MDAE_forget = 1 }',f"OR = {{ {var('MDAE_open > 0')} {var('MDAE_open_power > 0')} }}",
 'I emptied my construction queue','Press this after deleting buildings from the queue yourself. The mod then orders new ones next week.','Esvaziei minha fila de construção','Use depois de apagar construções da fila. O mod encomenda novas na semana seguinte.')
dec('MDAE_turn_off','construction',ON,'custom_effect_tooltip = MDAE_turn_off_tt\n\t\t\thidden_effect = { MDAE_disable = yes }','',
 'Turn Auto Economy OFF','Stops all automatic actions. Buildings already ordered stay in your queue. Leased factories keep costing money until you give them back in the Economy window.','DESLIGAR a Economia Automática','Para todas as ações automáticas. As construções já encomendadas ficam na fila. As fábricas alugadas continuam custando dinheiro até você devolvê-las na janela de Economia.')
def decisions():
    s='MDAE_category = {'
    for n,ic,vis,eff,av,*_ in D:
        s+=f'\n\t{n} = {{\n\t\ticon = {G}{ic}\n\t\tcost = 0\n\t\tfire_only_once = no\n\t\tvisible = {{ {vis} }}\n'
        if av:s+=f'\t\tavailable = {{ {av} }}\n'
        s+=f'\t\tcomplete_effect = {{\n\t\t\t{eff}\n\t\t}}\n\t\tai_will_do = {{ factor = 0 }}\n\t}}\n'
    return s+'}\n'
CATEGORY='''MDAE_category = {
	allowed = { always = yes }
	icon = GFX_decision_category_generic_economy
	priority = 200
	visible = { is_ai = no }
}
'''
ONACT=open(HERE+'base_on_actions.txt').read()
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
98:('A reform to calm the protests','Uma reforma para acalmar os protestos'),99:('Appeasing the rebels','Acalmar os rebeldes'),101:('Tax relief to calm the protests','Alívio de impostos para acalmar os protestos'),
102:('A jobs program to calm the protests','Um programa de empregos para acalmar os protestos'),
103:('Looser border law','Lei de fronteiras mais flexível'),104:('Currency backed by gold','Moeda com lastro em ouro'),105:('Currency backed by silver','Moeda com lastro em prata'),
106:('Currency backed by gold and silver','Moeda com lastro em ouro e prata'),107:('Japanese yen as reserve currency','Iene japonês como moeda de reserva'),108:('Bitcoin as reserve currency','Bitcoin como moeda de reserva'),
109:('No foreign reserve currency','Nenhuma moeda de reserva estrangeira'),111:('A bailout from the IMF','Um resgate do FMI'),112:('Faster productivity in a state','Produtividade mais rápida num estado'),113:('Less open trade law','Lei de comércio mais fechada'),114:('Reactor fuel for the nuclear plants','Combustível nuclear para as usinas'),115:('Aid from the United Nations','Ajuda da ONU'),140:('Bankruptcy','Falência'),0:('Nothing yet','Nada ainda')}
MOVES.update(FNAMES)
BNAMES={1:('Civilian factory','Fábrica civil'),2:('Offices','Escritórios'),3:('Agriculture district','Distrito agrícola'),4:('Microchip plant','Fábrica de microchips'),5:('Composite plant','Fábrica de compósitos'),
6:('Synthetic refinery','Refinaria sintética'),7:('Military factory','Fábrica militar'),8:('Internet station','Estação de internet'),9:('Rail terminal','Terminal ferroviário'),10:('Infrastructure','Infraestrutura'),11:('Fossil power plant','Usina a combustível fóssil'),12:('Strategic resource reserve','Reserva de recursos estratégicos'),0:('Nothing yet','Nada ainda')}
# ---------------------------------------------------------------- live texts
def text(cond,key):
    return '\ttext = {\n'+(f'\t\ttrigger = {{ {cond} }}\n' if cond else '')+f'\t\tlocalization_key = {key}\n\t}}\n'
def defined(name,rows):return f'defined_text = {{\n\tname = {name}\n'+''.join(text(c,k) for c,k in rows)+'}\n'
UNREACH=var('MDAE_cycle_price > 1000')
# in a slump that a national problem causes, solving that problem is also what ends the protests
SLUMP='OR = { has_idea = depression has_idea = recession }'
ADVICE=[('bankrupt','has_active_mission = bankruptcy_incoming_collapse'),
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
('corrupt','NOT = { MDAE_corruption_can_drop = yes } NOT = { has_idea = corruption_level_01 }'),
('slots','has_country_flag = MDAE_enabled '+var('MDAE_free < 3')),
('pp','has_political_power > 1200'),
('',None)]
def sloc():
    s=defined('MDAE_GetStatus',[(no('MDAE_enabled'),'MDAE_status_off'),(None,'MDAE_status_on')])
    s+=defined('MDAE_GetMode',[(var('MDAE_mode = 1'),'MDAE_mode_name_civ'),(var('MDAE_mode = 2'),'MDAE_mode_name_mil'),(None,'MDAE_mode_name_auto')])
    s+=defined('MDAE_GetAdvice',[(c,'MDAE_advice_'+(k or 'none')) for k,c in ADVICE])
    s+=defined('MDAE_GetGrowth',[(var('MDAE_year_growth = 0'),'MDAE_growth_wait'),(var('MDAE_year_growth < 0'),'MDAE_growth_bad'),(None,'MDAE_growth_good')])
    s+=defined('MDAE_GetSaving',[(var('MDAE_goal = 0'),'MDAE_saving_none'),(None,'MDAE_saving')])
    s+=defined('MDAE_GetKeep',[(var('MDAE_keep_pp > 0'),'MDAE_keep_some'),(None,'MDAE_keep_none')])
    paused=' '.join(yes(f) for _,f,*_ in TOGGLES)
    s+=defined('MDAE_GetPaused',[(f'OR = {{ {paused} }}','MDAE_paused'),(None,'MDAE_paused_none')])
    for n,v_,T,k in(('MDAE_GetAction','MDAE_last_action',MOVES,'MDAE_m_'),('MDAE_GetGoal','MDAE_goal',MOVES,'MDAE_m_'),('MDAE_GetBuilding','MDAE_last_building',BNAMES,'MDAE_b_')):
        s+=defined(n,[(var(f'{v_} = {i}'),f'{k}{i}') for i in T if i]+[(None,k+'0')])
    return s
EN={'MDAE_category':'Auto Economy','MDAE_category_desc':'[MDAE_GetStatus]',
'MDAE_status_off':'Auto Economy is §ROFF§!.\\n\\nTurn it on and it runs your economy: construction, taxes, budgets, laws, debt, economic cycle, corruption, power and protests. You still choose research, focuses, politics and war.',
'MDAE_status_on':'Auto Economy is §GON§!   ·   Mode: §Y[MDAE_GetMode]§!   ·   Plan until: §Y[?MDAE_end_year|0]§![MDAE_GetPaused][MDAE_GetKeep]\\n\\n'
 '§HEconomy§!\\nGDP: §Y[?gdp_total|1]B§! (when switched on: [?MDAE_start_gdp|1]B)\\nGrowth last year: [MDAE_GetGrowth]\\nWeekly balance: §Y[?treasury_rate|+2]B§!   ·   Treasury: §Y[?treasury|1]B§!\\nDebt: §Y[?debt|1]B§! ([?MDAE_debt_pct|0]% of GDP) at §Y[?interest_rate|1]%§! interest\\nStability: §Y[?stability|%0]§!   ·   Inflation: §Y[?inflation_rate_var|%1]§!   ·   Unemployment: §Y[?total_unemployed_percentage_display|%0]§!\\n\\n'
 '§HConstruction§!\\nCivilian factories free to build: §Y[?MDAE_civs_free|0]§! of [?num_of_civilian_factories|0]\\nOrdered and not finished: §Y[?MDAE_open|0]§! buildings and §Y[?MDAE_open_power|0]§! power plants\\nLast order: §Y[MDAE_GetBuilding]§!\\n\\n'
 '§HDecisions§!\\nLast one: §Y[MDAE_GetAction]§!\\nSaving for: [MDAE_GetSaving]\\n\\n§YAdvice:§! [MDAE_GetAdvice]',
'MDAE_growth_wait':'§Yknown after 12 months§!','MDAE_growth_good':'§G[?MDAE_year_growth|1]%§!','MDAE_growth_bad':'§R[?MDAE_year_growth|1]%§!',
'MDAE_saving_none':'§Ynothing, all good moves are done§!','MDAE_saving':'§Y[MDAE_GetGoal]§! ([?political_power|0] of [?MDAE_goal_cost|0] Political Power)',
'MDAE_keep_none':'','MDAE_keep_some':'\\nPolitical Power kept for you: §Y[?MDAE_keep_pp|0]§!','MDAE_paused_none':'','MDAE_paused':'\\n§RSome parts are paused. See the settings.§!',
'MDAE_mode_name_auto':'Automatic','MDAE_mode_name_civ':'Civilian','MDAE_mode_name_mil':'Military',
'MDAE_advice_bankrupt':'Bankruptcy is close. Avoid every new expense. In the bankruptcy decisions, IMF concessions and selling factories lower what you owe.',
'MDAE_advice_debt':'This debt cannot be paid back any more. When Millennium Dawn allows it, the mod declares bankruptcy: that cuts three quarters of it, but causes a depression and gives two other countries more influence over you. Pause the money tools if you do not want that.',
'MDAE_advice_revolt':'A revolt is coming. It goes away when protest strength reaches 0 (now [?protest_strength|0]). Avoid wars and focuses that cost stability.',
'MDAE_advice_imf':'You pay no interest while the IMF loan runs. The budget has to be balanced within a year or you lose a factory, so avoid new expenses.',
'MDAE_advice_bailout':'The mod asked the IMF for a bailout. When the IMF wants something in return, agree: refusing makes building slower and debt dearer.',
'MDAE_advice_slots':'Almost every building slot is used. Research the railway technologies, each one adds 5% more slots, and pick national focuses that add building slots.',
'MDAE_advice_protest':'People are protesting. The mod raises budgets and makes promises to calm them. Avoid wars and focuses that cost stability.',
'MDAE_advice_fuel':'Fuel is short and no country sells more oil. Research the electrification technologies first, because they lower how much fuel your people burn, and then fuel refining.',
'MDAE_advice_reactor':'Your nuclear plants have reactor fuel for [?MDAE_reactor_left|0] more weeks and no country sells you any. Improve relations with a country that makes it, for example Russia, China, India, Germany, the Netherlands or the United Kingdom.',
'MDAE_advice_japan':'Japan is stuck in a lost decade. Do these focuses first: Toward a Decade of Brilliance, Declare a Price Target, Direct Household Support, Aggressive Public Investment. The mod then does the decisions they unlock.',
'MDAE_advice_brazil':'A weak currency locks your economic cycle. Do these focuses first: Reevaluate Our Crippled Currency, Nossa Economia, Pay Back the IMF.',
'MDAE_advice_locked':'Your economic cycle is locked by a national problem. Do the national focus that solves it as early as you can.',
'MDAE_advice_cycle':'The next step of the economic cycle costs [?MDAE_cycle_price|0] Political Power, far more than normal, because of a national problem. Do the national focus that solves it as early as you can: a recession also feeds protests.',
'MDAE_advice_stability':'Stability is very low. Pick national focuses and advisors that add stability.',
'MDAE_advice_corrupt':'A national problem keeps your corruption high. Do the national focus that solves it.',
'MDAE_advice_pp':'The mod has more Political Power than it needs. Spend some on advisors, politics or diplomacy.',
'MDAE_advice_none':'Research construction, computing and internet first. Pick national focuses that add productivity or building slots.',
'MDAE_turn_on_tt':'Starts to build and to run the economy by itself. Millennium Dawn\'s own tax and budget automation is paused while this is on.',
'MDAE_turn_off_tt':'Gives your old Millennium Dawn automation settings back.'}
PT={'MDAE_category':'Economia Automática','MDAE_category_desc':'[MDAE_GetStatus]',
'MDAE_status_off':'A Economia Automática está §RDESLIGADA§!.\\n\\nLigue e ela cuida da sua economia: construções, impostos, orçamentos, leis, dívida, ciclo econômico, corrupção, energia e protestos. Você continua escolhendo pesquisa, focos, política e guerra.',
'MDAE_status_on':'A Economia Automática está §GLIGADA§!   ·   Modo: §Y[MDAE_GetMode]§!   ·   Plano até: §Y[?MDAE_end_year|0]§![MDAE_GetPaused][MDAE_GetKeep]\\n\\n'
 '§HEconomia§!\\nPIB: §Y[?gdp_total|1]B§! (ao ligar: [?MDAE_start_gdp|1]B)\\nCrescimento no último ano: [MDAE_GetGrowth]\\nSaldo semanal: §Y[?treasury_rate|+2]B§!   ·   Tesouro: §Y[?treasury|1]B§!\\nDívida: §Y[?debt|1]B§! ([?MDAE_debt_pct|0]% do PIB) com juros de §Y[?interest_rate|1]%§!\\nEstabilidade: §Y[?stability|%0]§!   ·   Inflação: §Y[?inflation_rate_var|%1]§!   ·   Desemprego: §Y[?total_unemployed_percentage_display|%0]§!\\n\\n'
 '§HConstrução§!\\nFábricas civis livres para construir: §Y[?MDAE_civs_free|0]§! de [?num_of_civilian_factories|0]\\nEncomendadas e não prontas: §Y[?MDAE_open|0]§! construções e §Y[?MDAE_open_power|0]§! usinas\\nÚltima encomenda: §Y[MDAE_GetBuilding]§!\\n\\n'
 '§HDecisões§!\\nÚltima: §Y[MDAE_GetAction]§!\\nJuntando para: [MDAE_GetSaving]\\n\\n§YConselho:§! [MDAE_GetAdvice]',
'MDAE_growth_wait':'§Yaparece depois de 12 meses§!','MDAE_growth_good':'§G[?MDAE_year_growth|1]%§!','MDAE_growth_bad':'§R[?MDAE_year_growth|1]%§!',
'MDAE_saving_none':'§Ynada, todas as boas jogadas já foram feitas§!','MDAE_saving':'§Y[MDAE_GetGoal]§! ([?political_power|0] de [?MDAE_goal_cost|0] de poder político)',
'MDAE_keep_none':'','MDAE_keep_some':'\\nPoder político guardado para você: §Y[?MDAE_keep_pp|0]§!','MDAE_paused_none':'','MDAE_paused':'\\n§RAlgumas partes estão pausadas. Veja as configurações.§!',
'MDAE_mode_name_auto':'Automático','MDAE_mode_name_civ':'Civil','MDAE_mode_name_mil':'Militar',
'MDAE_advice_bankrupt':'A falência está perto. Evite qualquer gasto novo. Nas decisões de falência, concessões ao FMI e a venda de fábricas diminuem o que você deve.',
'MDAE_advice_debt':'Essa dívida não pode mais ser paga. Quando o Millennium Dawn permite, o mod declara falência: isso corta três quartos dela, mas causa uma depressão e dá a dois outros países mais influência sobre você. Pause as ferramentas de dinheiro se não quiser isso.',
'MDAE_advice_revolt':'Uma revolta está a caminho. Ela acaba quando a força dos protestos chega a 0 (agora [?protest_strength|0]). Evite guerras e focos que custam estabilidade.',
'MDAE_advice_imf':'Você não paga juros enquanto o empréstimo do FMI está ativo. O orçamento precisa ser equilibrado em um ano, senão você perde uma fábrica. Evite gastos novos.',
'MDAE_advice_bailout':'O mod pediu um resgate ao FMI. Quando o FMI quiser algo em troca, aceite: recusar deixa a construção mais lenta e a dívida mais cara.',
'MDAE_advice_slots':'Quase todos os espaços para construir estão ocupados. Pesquise as tecnologias de ferrovias, cada uma dá 5% mais espaços, e escolha focos nacionais que dão espaços para construir.',
'MDAE_advice_protest':'O povo está protestando. O mod aumenta orçamentos e faz promessas para acalmar. Evite guerras e focos que custam estabilidade.',
'MDAE_advice_fuel':'Falta combustível e nenhum país vende mais petróleo. Pesquise primeiro as tecnologias de eletrificação, porque elas diminuem o combustível que o povo gasta, e depois a refinação de combustível.',
'MDAE_advice_reactor':'Suas usinas nucleares têm combustível para mais [?MDAE_reactor_left|0] semanas e nenhum país vende para você. Melhore as relações com um país que produz, por exemplo Rússia, China, Índia, Alemanha, Holanda ou Reino Unido.',
'MDAE_advice_japan':'O Japão está preso numa década perdida. Faça primeiro estes focos: Toward a Decade of Brilliance, Declare a Price Target, Direct Household Support, Aggressive Public Investment. Depois o mod faz as decisões que eles liberam.',
'MDAE_advice_brazil':'A moeda fraca trava seu ciclo econômico. Faça primeiro estes focos: Reevaluate Our Crippled Currency, Nossa Economia, Pay Back the IMF.',
'MDAE_advice_locked':'Seu ciclo econômico está travado por um problema nacional. Faça o quanto antes o foco nacional que resolve isso.',
'MDAE_advice_cycle':'A próxima fase do ciclo econômico custa [?MDAE_cycle_price|0] de poder político, muito mais que o normal, por causa de um problema nacional. Faça o quanto antes o foco nacional que resolve isso: a recessão também alimenta os protestos.',
'MDAE_advice_stability':'A estabilidade está muito baixa. Escolha focos nacionais e conselheiros que dão estabilidade.',
'MDAE_advice_corrupt':'Um problema nacional mantém sua corrupção alta. Faça o foco nacional que resolve isso.',
'MDAE_advice_pp':'O mod tem mais poder político do que precisa. Gaste um pouco com conselheiros, política ou diplomacia.',
'MDAE_advice_none':'Pesquise primeiro construção, computação e internet. Escolha focos nacionais que dão produtividade ou espaços para construir.',
'MDAE_turn_on_tt':'Começa a construir e a cuidar da economia sozinha. A automação de impostos e orçamento do próprio Millennium Dawn fica pausada enquanto isto está ligado.',
'MDAE_turn_off_tt':'Devolve suas configurações antigas de automação do Millennium Dawn.'}
for n,ic,vis,eff,av,en,end,pt,ptd in D:
    EN[n]=en;EN[n+'_desc']=end;PT[n]=pt;PT[n+'_desc']=ptd
for T,k in((MOVES,'MDAE_m_'),(BNAMES,'MDAE_b_')):
    for i,(a,b) in T.items():EN[f'{k}{i}']=a;PT[f'{k}{i}']=b
README=f'''AUTO ECONOMY FOR MILLENNIUM DAWN - version {VER}

INSTALL
1. Delete the old "MD_Auto_Economy" folder and "MD_Auto_Economy.mod" if you have them.
2. Copy BOTH "MD_Auto_Economy.mod" and the folder "MD_Auto_Economy" into:
   Documents\\Paradox Interactive\\Hearts of Iron IV\\mod
3. In the launcher, add "Auto Economy for Millennium Dawn" to your Millennium Dawn playset,
   placed BELOW Millennium Dawn.
4. In game: Decisions > Auto Economy > Turn Auto Economy ON.
   You can also update in a running game: the mod carries on with the new version by itself.

WHAT IT DOES, FOR ANY COUNTRY
- Builds civilian factories, offices, farms, chip and composite plants, internet, railways,
  roads and power plants, in the state where each one pays most.
- Sets both taxes, five budgets, the trade, employment, mining, healthcare and border laws.
- Picks what backs your currency and which reserve currency you hold. Nearly every country
  starts with bad ones that make the whole budget more expensive.
- Moves up the economic cycle, lowers corruption, pays debt back, sets the central bank rate,
  prints money and leases factories when that pays. A country with only a few factories may go
  into debt for its first leased ones, because they pay for themselves quickly.
- In a deep crisis it asks the IMF for a bailout. If a window then opens where the IMF wants
  something in return, choose the first answer (agree).
- When the debt is hopeless (interest above 15%, empty treasury) it declares bankruptcy and settles
  it the same day. That removes three quarters of the debt, but causes a depression and gives the IMF
  and two other countries more influence over you. Pause "money tools" if you do not want this.
  It never does this while you have subjects, because bankruptcy would set them free.
- Watches the protests and calms them before they become a civil war. If a revolt starts anyway,
  it runs campaigns in the rebel states until they give up.
- Uses the internal factions of your country (small businesses, unions, farmers, bankers and so
  on) and moves workers between factories when that pays.
- Asks the United Nations for aid and leaves its programs when they cost more than they bring.
- For Japan: uses the decisions that end the "lost decade", as soon as your national focuses
  unlock them.
- Buys building slots, research slots, fuel and oil when you need them, and speeds up productivity
  in your biggest state when Political Power is left over.
- Buys reactor fuel from other countries, so your nuclear plants keep running.
- When no country sells more oil, it keeps more of your own oil at home, builds bigger fuel
  reserves and stops leasing more factories until the shortage is over.
Every action pays its normal price. Nothing is free and nothing is instant.

WHAT IT DOES NOT DO
Research, national focuses, politics and war. The panel gives advice instead.
Some countries start with a national problem that locks their economic cycle or makes it very
expensive. Only national focuses solve that, so do them first:
- Brazil: Reevaluate Our Crippled Currency, Nossa Economia, then Pay Back the IMF.
- Japan: Toward a Decade of Brilliance, Declare a Price Target, Direct Household Support, then
  Aggressive Public Investment.

SETTINGS
"Show settings" in the panel: civilian or military mode, the year your plan ends, Political Power
to keep for yourself, and pause buttons for construction, taxes, budgets and laws, money tools,
fuel imports and foreign deals.
In automatic mode every second new building is a military factory during a serious war: your
enemies have at least half your strength, or you are losing land. In small wars nothing changes.
The texts are in English and Portuguese. Other game languages show the English text.
If you turn the mod off, leased factories stay leased and keep costing money until you give them
back in the Economy window.

KNOWN PROBLEMS
China and India can still run out of fuel now and then from about 2014, because the world does not
sell enough oil for them. Research the electrification technologies early: people then burn less fuel.
A few very small or rebel countries go broke whatever the mod does (PUK, MLC, RCD, Anguilla, the
Vatican, Nagorno-Karabakh), because Millennium Dawn starts them with costs far above their income.

NOT TESTED IN THE GAME YET
It was tested in a simulator that runs Millennium Dawn 2.0.3's own economy scripts.
Try it in a new game or on a copy of your save first.

IF SOMETHING IS WRONG, send these two files from
Documents\\Paradox Interactive\\Hearts of Iron IV\\logs :  error.log and game.log
(search for "AUTO ECONOMY" in game.log to see everything the mod did)

Uses scripted effects from Millennium Dawn, by the Millennium Dawn team
(github.com/MillenniumDawn/Millennium-Dawn, CC BY-SA 4.0).
This submod is shared under the same licence: https://creativecommons.org/licenses/by-sa/4.0/
Not affiliated with or endorsed by the Millennium Dawn team.
'''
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
    M=out+'/MD_Auto_Economy';assert EN.keys()==PT.keys()
    def w(p,s,bom=False,crlf=False):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        open(p,'w',encoding='utf-8-sig' if bom else 'utf-8',newline='\r\n' if crlf else '\n').write(s)
    write(M)
    w(M+'/common/on_actions/MDAE_on_actions.txt',ONACT);w(M+'/common/decisions/MDAE_decisions.txt',decisions());w(M+'/common/decisions/categories/MDAE_categories.txt',CATEGORY)
    w(M+'/common/scripted_localisation/MDAE_scripted_localisation.txt',sloc())
    # the other languages of the game show the English text instead of raw code names
    for lang,t in(('english',EN),('braz_por',PT),*((x,EN) for x in LANGS)):
        w(f'{M}/localisation/{lang}/MDAE_l_{lang}.yml',f'l_{lang}:\n'+''.join(f' {k}:0 "{v}"\n' for k,v in t.items()),bom=True)
    w(M+'/descriptor.mod',DESC);w(out+'/MD_Auto_Economy.mod',DESC+'path="mod/MD_Auto_Economy"\n');w(out+'/README.txt',README,crlf=True)
if __name__=='__main__':
    o=sys.argv[1] if len(sys.argv)>1 else HERE+'out'
    full(o);print('texts',len(EN),'buttons',len(D),'moves',len(MOVES))
