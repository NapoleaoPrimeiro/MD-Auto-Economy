# Auto Economy for Millennium Dawn

A Hearts of Iron IV submod that runs Millennium Dawn's economy for you, for any country: construction, taxes, budgets, laws, debt, the economic cycle, power and protests.

**Version 1.5**, made for Millennium Dawn 2.0.3 on Hearts of Iron IV 1.19. It is also prepared for Millennium Dawn 2.1: it was tested with the developers' files of 1 January 2027, but 2.1 can still change before its release.

> Not tested in the real game yet. It was tested in a simulator that runs Millennium Dawn 2.0.3's own economy scripts. Try it in a new game or on a copy of your save first.

## Install

1. On this page, click **Code > Download ZIP** and unzip it.
2. Delete the old `MD_Auto_Economy` folder and `MD_Auto_Economy.mod` if you have them.
3. Copy **both** `MD_Auto_Economy.mod` and the folder `MD_Auto_Economy` into `Documents\Paradox Interactive\Hearts of Iron IV\mod`.
4. In the launcher, add "Auto Economy for Millennium Dawn" to your Millennium Dawn playset, placed **below** Millennium Dawn.
5. In game: **Decisions > Auto Economy**, choose a goal to turn it on, then click how many years you plan to play. You can also update in a running game: the mod carries on with the new version by itself. A game from 1.2, 1.3 or 1.4 keeps its goal, an older one starts with the goal "balanced".

## Choose a goal

The ten-year GDP estimates below come from earlier simulator runs. They are a guide to the three goals. The [1.5 test report](source/TESTS-1.5.md) compares the new version with 1.4.

| Goal | What you get | What it costs |
|---|---|---|
| **Fastest growth** | About **13 times** the GDP of the year 2000 after ten years (1.9 times what version 1.1 reached). | It lives on debt (usually 50 to 120% of the GDP) and very high inflation (up to 200%), because Millennium Dawn's scripts make construction and productivity faster when prices rise. After about two years military factories and dockyards make almost nothing. A financial collapse is rare but possible (in the simulator in 2 of 462 games within ten years): then your debt is cut, but another party may come to power and your subjects go free. |
| **Balanced** | About 9 times the GDP of the year 2000 after ten years (30% more than version 1.1). | Little debt, low inflation, and military factories work normally. In a serious war (enemies with at least half your strength, or you are losing land) every second new building is a military factory. |
| **Army** | About half of new construction goes to military factories and dockyards, even in peacetime. While the country is running out of money in peace it waits with new military factories, and lowers a military budget that eats up the economy. A country with a navy (3 dockyards or more) aims for one dockyard per four military factories. Smaller navies can opt in under settings. | The economy grows more slowly: about 7 times the GDP of the year 2000 after ten years. |

**If you plan a war that is ten or more years away, start with fastest growth and tell the mod the year of the war** (settings, "I am planning a war"). Six years before it the mod changes the goal to army, and a window tells you. There you can also put the war off by a year. When the year is over and you are at peace, another window offers your old goal back. Six years are needed because inflation comes down by 40 points a year at most, and military factories stand still until then. In 12 simulated games in six countries (Poland, Turkey, India, Brazil, Egypt and Ukraine) with a war after 12 years, this gave in the middle 1.9 times the GDP and 1.6 times the weapons per week of army from the first day (more weapons in 10 of the 12 games). Changing only four years before gave clearly fewer weapons than six, and two years before hardly any. The change also works from balanced, but it pays less there: in four games it gave 1.2 times the GDP and 0.8 times the weapons of army from the first day. In the years of growth the country makes almost no weapons, so do not do this next to an enemy who may attack early.

**If you are attacked while the goal is fastest growth,** a window opens as soon as the war is serious (the same rule as for balanced) and asks if the goal should change to army or balanced. It opens once in every war.

**Signs of a coming war.** When another country justifies a war against you, or already has a reason for one, the panel shows its name. If it has at least half your strength, a window also asks if the goal should change to army. The mod cannot see what the computer players plan, and wars that start from a focus or an event can come without any sign. When you change to army in one of these windows, the mod offers your old goal back once the war is over or did not come.

## What it does

- Builds civilian factories, offices, farms, chip and composite plants, internet, railways, roads and power plants, in the state where each one pays most.
- Sets both taxes, five budgets, and the trade, employment, mining, healthcare and border laws.
- Picks what backs your currency and which reserve currency you hold. Nearly every country starts with bad ones that make the whole budget more expensive.
- Moves up the economic cycle, lowers corruption, pays debt back, sets the central bank rate, prints money and leases factories when that pays. A country with only a few factories may go into debt for its first leased ones, because they pay for themselves quickly.
- It looks ahead: when the interest would soon eat up most of the income, it stops spending, raises taxes and cuts budgets in time (one year ahead with "fastest growth", two years with the other goals).
- When interest rises above 10% and money runs out, it asks the IMF for a bailout, or a country with influence over you to take over part of the debt. With the goal "fastest growth" even big countries can get one, because they first pay debt back with the cash they have left. If a window then opens where the IMF wants something in return, choose the first answer (agree).
- When the debt is hopeless (interest above 15%, empty treasury) it declares bankruptcy and settles it the same day. That removes three quarters of the debt, but causes a depression and gives the IMF and two other countries more influence over you. Pause "money tools" if you do not want this. Bankruptcy sets your subjects free, and so does the financial collapse, so with subjects it waits until the last two weeks before a collapse. With the goal "fastest growth" it waits until a few weeks before the financial collapse, because most countries recover without it.
- Watches the protests and calms them before they become a civil war. If a revolt starts anyway, it runs campaigns in the rebel states until they give up.
- Uses the internal factions of your country (small businesses, unions, farmers, bankers and so on).
- Sends workers where they bring the most. Rich countries run out of people after six to eight years, so from then on this matters as much as new buildings. It also keeps both taxes low when the goal is "fastest growth", because low taxes and a lasting deficit keep productivity rising.
- Asks the United Nations for aid and leaves its programs when they cost more than they bring.
- Weighs 296 country and regional decisions against other uses of money and Political Power. Examples include dams in Nigeria and Georgia, mining in Norway and Greece, and railways in China. It delays long projects with uncertain returns when a deficit and high debt payments put the budget under pressure.
- When eligible, the mod can request associate and full Mercosur membership. Pause special decisions to keep control of those requests. Joining the EU and adopting the euro remain your choice.
- When Political Power is available, the mod gradually demobilizes child soldiers. The tests showed no clear GDP benefit from this step alone.
- For Japan: uses the decisions that end the "lost decade", as soon as your national focuses unlock them.
- For Germany: funds the three departments that watch extremists. If one of them collapses, Germany falls into a depression around 2003. If you change one of these budgets yourself, the mod leaves that one to you.
- Under a socialist or green government: picks a more peaceful foreign intervention law, which brings Political Power. It makes it harder to start wars and join factions, so pause "foreign policy law" if you plan a war.
- Buys building slots, research slots, fuel and oil when you need them, and speeds up productivity in your biggest state when Political Power is left over.
- Buys reactor fuel from other countries, so your nuclear plants keep running.
- Accepts foreign companies that want to build in your country: they pay 90% and you keep the building. It stops the strongest investor before that country gains control over you. With friendly countries it signs trade agreements and investment treaties that bring more companies.
- When no country sells more oil, it keeps more of your own oil at home, builds bigger fuel reserves and stops leasing more factories until the shortage is over.

Every action pays its normal price. Nothing is free and nothing is instant.

## Your part

The game does not let a mod start national focuses, research, special projects or weapon sales. So the panel tells you what to pick, and it changes as your country changes:

- **National focus:** the best focus for your economy shines in the focus tree, and the panel shows its name. It never picks a focus that starts a war, gives land away, changes your government, alliances or army, or is about religion, rights or repression. If a focus is also a political choice, the panel says so. In some countries, for example Burma, Fiji and Indonesia, the economic focuses wait behind others. When nothing else is left, the panel names the ones that open them. If you don't want it, press "Suggest another national focus" and the mod leaves it out for two years. A few focuses look good but make the economy smaller in the long run, for example Estonia's Fighting Unemployment: afterwards every building needs more workers. The panel leaves those out. Many focuses cost a fixed number of billions: in a small economy they wait until you can carry the price. Only when a financial collapse is announced and Political Power is short, the panel asks you to leave the slot empty for a while, because every focus costs one point a day. When no focus of the list can start, the panel says so. Then choose one yourself and do not leave the slot empty: your political path opens more focuses for the economy, and the panel names them. In long games with the goal "balanced" this matters a lot in countries like Turkey, Spain, Nigeria and Indonesia: in tests with an earlier draft their economy was 30% to 120% bigger after 20 years. Do not use the continuous focuses: they cost far more than they bring.
- **Research:** the next technologies for your economy, the best one first. If you also need weapons, the first name on the list counts most.
- **Special projects** (needs the DLC Gotterdammerung): the few that make the economy grow faster. Chips and composites come first, then better maglev trains. If your country has no facility for them, the panel tells you when it is big enough to build one.
- **Weapon sales** (needs the DLC Arms Against Tyranny): Millennium Dawn pays the seller a fixed sum every week for each running sale contract, however few weapons it holds. The panel names the spare weapons that pay best in your country and shows what your contracts bring in. Many small contracts with many countries pay best. For the same reason, buy weapons in one big contract instead of many small ones.
- **Army:** a few countries start with an army that eats a quarter of the economy or more every year, for example Serbia, Iraq and Cuba. The panel says so. Delete the divisions you don't need, if you don't plan a war. When the debt grows too fast, the panel tells you how many divisions to send home. That helps from the first day and costs no Political Power, so it is the best rescue for a poor country.

You can ignore all of it. The mod works without it, but the economy grows more slowly.

## What it does not do

You control politics and war. The builder skips new nuclear plants and battery parks because their estimated returns were low for the cost. It can still supply existing reactors.

When an economic event opens a window, you choose the answer yourself. While the mod is on, the answer that is best for the economy has a green mark. Follow the marks above all when the debt is high: with a debt above 125% of the GDP companies threaten to leave, and each one that goes takes a civilian factory with it.

Some countries start with a national problem that locks their economic cycle or makes it very expensive. Only national focuses solve that, so do them first:

- Brazil: Reevaluate Our Crippled Currency, Nossa Economia, then Pay Back the IMF.
- Japan: Toward a Decade of Brilliance, Declare a Price Target, Direct Household Support, then Aggressive Public Investment.

## Settings

**Say how long you will play.** When you turn the mod on, four buttons in the decision list ask how many years you plan to play: about 5 to 7, about 10, about 15, or 20 and more. The mod builds factories first and switches to offices, farms and other buildings that raise the GDP itself when the end comes near. In tests with an earlier draft the right answer made the economy about 10% bigger in games of 5 to 7 years and about 6% bigger after 10 years. If you don't answer, the mod plans for 25 years. You can change the year at any time with "Plan until" in the settings (plus 5 or minus 5 years per click). When the year is reached, the question comes back, and the plan goes on for 10 more years until you answer.

"Show settings" in the panel: the goal, the year of a war you plan, the year your plan ends, Political Power to keep for yourself, and pause buttons for construction, taxes, budgets and laws, money tools, fuel imports, foreign deals, the foreign policy law, special decisions and dockyards. There you can also stop the record of the game.

The texts are in English and Portuguese. Other game languages show the English text.

Millennium Dawn has its own automation for taxes and budgets (Automation Settings, page Economy). Leave it off while this mod is on, or pause that part of this mod: otherwise the two undo each other's changes, and every change costs Political Power. The panel warns you when both are on.

If you turn the mod off, leased factories stay leased and keep costing money until you give them back in the Economy window.

## Known problems

- China and India can still run out of fuel now and then from about 2014, because the world does not sell enough oil for them. When it happens, the research list in the panel puts the technologies that save fuel first.
- Artsakh goes broke in almost every game, because Millennium Dawn starts it with costs far above its income and does not allow a bankruptcy to a country that belongs to another one. In the simulator it was the only one of the 231 countries that collapsed, in two games each and with each of the three goals. Cuba, Serbia, Burma, Indonesia, the Maldives and some rebel countries stay close to the edge: there a collapse or a bankruptcy can still happen. In Cuba and Serbia, send home the divisions you don't need at the start. With the files of Millennium Dawn 2.1, Burma, Indonesia, Armenia and the Congo collapsed in some games. A collapse is not the end: the debt is cut and the economy grows on, sometimes after a year or two of standstill.
- Growth differs a lot between countries and between two games with the same country, because events, protests and foreign investors differ.
- In some countries, for example Spain, Turkey and Indonesia, most economic focuses wait behind a political choice or an election. There the panel soon has no focus to name until you choose your political path.
- In very rich small countries like Luxembourg or Qatar almost everybody already has a job, so new buildings bring little there.

## The record of your games

The mod writes your game into the game's own log: a short line every week, the whole economy of your country once a month, all countries of the world once a year, everything the mod does and every button you press. It only writes, it changes nothing in the country. It also runs while the automation is off.

The game starts that log anew each time you open it, and a mod cannot make folders. So there is a small Windows program that keeps the record:

1. Open `SAVE_LOGS.bat` in `Documents\Paradox Interactive\Hearts of Iron IV\mod\MD_Auto_Economy`, while you play or after playing, but before you start the game again. Windows may ask if you trust the file.
2. If the game is running, leave the window open. It saves every five minutes, and once more when you close the game.

It makes the folder `MD_Auto_Economy_Logs` next to the game's folder `logs`. Every game you play has its own folder in there, for example `BRA_417`, also when you play it on many days:

- `summary.txt`: year by year, the changes of the goal, the problems, and what the mod did most.
- `economy.csv`, `weeks.csv` and `world.csv`: the numbers of every month, every week, and of all countries. They open in Excel.
- `actions.txt`: everything the mod did, and your national focuses, decisions and events.
- `errors_001.txt`: error messages of the game about this mod, if there are any.
- `SEND_THIS.zip`: all of it in one file.

The folder `whole_logs` keeps the complete logs of the game, packed. You can delete it when you need the space.

The program reads `game.log` and `error.log`, writes only into that folder and sends nothing anywhere. You can read it: it is the text file `save_logs.ps1`. It was tested with simulated logs, not with the real game yet.

## If something is wrong

Send `SEND_THIS.zip` of that game. Without Windows, send `error.log` and `game.log` from `Documents\Paradox Interactive\Hearts of Iron IV\logs`.

## How it is made

The script files are written by the programs in [`source`](source), which also hold the simulator used for the tests. You don't need that folder to play.

## Licence

Uses scripted effects from [Millennium Dawn](https://github.com/MillenniumDawn/Millennium-Dawn), by the Millennium Dawn team, CC BY-SA 4.0. This submod is shared under the same licence: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Not affiliated with or endorsed by the Millennium Dawn team.
