# Auto Economy for Millennium Dawn

A Hearts of Iron IV submod that runs Millennium Dawn's economy for you, for any country: construction, taxes, budgets, laws, debt, the economic cycle, power and protests.

**Version 1.0**, made for Millennium Dawn 2.0.3 on Hearts of Iron IV 1.19.

> Not tested in the real game yet. It was tested in a simulator that runs Millennium Dawn 2.0.3's own economy scripts. Try it in a new game or on a copy of your save first.

## Install

1. On this page, click **Code > Download ZIP** and unzip it.
2. Delete the old `MD_Auto_Economy` folder and `MD_Auto_Economy.mod` if you have them.
3. Copy **both** `MD_Auto_Economy.mod` and the folder `MD_Auto_Economy` into `Documents\Paradox Interactive\Hearts of Iron IV\mod`.
4. In the launcher, add "Auto Economy for Millennium Dawn" to your Millennium Dawn playset, placed **below** Millennium Dawn.
5. In game: **Decisions > Auto Economy > Turn Auto Economy ON**. You can also update in a running game: the mod carries on with the new version by itself.

## What it does

- Builds civilian factories, offices, farms, chip and composite plants, internet, railways, roads and power plants, in the state where each one pays most.
- Sets both taxes, five budgets, and the trade, employment, mining, healthcare and border laws.
- Picks what backs your currency and which reserve currency you hold. Nearly every country starts with bad ones that make the whole budget more expensive.
- Moves up the economic cycle, lowers corruption, pays debt back, sets the central bank rate, prints money and leases factories when that pays. A country with only a few factories may go into debt for its first leased ones, because they pay for themselves quickly.
- In a deep crisis it asks the IMF for a bailout. If a window then opens where the IMF wants something in return, choose the first answer (agree).
- Watches the protests and calms them before they become a civil war.
- Buys building slots, research slots, fuel and oil when you need them, and speeds up productivity in your biggest state when Political Power is left over.
- Buys reactor fuel from other countries, so your nuclear plants keep running.
- When no country sells more oil, it keeps more of your own oil at home, builds bigger fuel reserves and stops leasing more factories until the shortage is over.

Every action pays its normal price. Nothing is free and nothing is instant.

## What it does not do

Research, national focuses, politics, war, and defaulting on your debt. The panel gives advice instead.

## Settings

"Show settings" in the panel: civilian or military mode, the year your plan ends, Political Power to keep for yourself, and pause buttons for construction, taxes, budgets and laws, money tools, fuel imports and foreign deals.

In automatic mode every second new building is a military factory during a serious war: your enemies have at least half your strength, or you are losing land. In small wars nothing changes.

The texts are in English and Portuguese. Other game languages show the English text.

If you turn the mod off, leased factories stay leased and keep costing money until you give them back in the Economy window.

## Known problems

- China and India can still run out of fuel now and then from about 2014, because the world does not sell enough oil for them. Research the electrification technologies early: people then burn less fuel.
- The Vatican, Nagorno-Karabakh, and the rebel states of the PUK (Iraqi Kurdistan) and the MLC (Congo) go broke whatever the mod does, because Millennium Dawn starts them with costs far above their income.
- In very rich small countries like Luxembourg or Qatar almost everybody already has a job, so new buildings bring little there.

## If something is wrong

Send these two files from `Documents\Paradox Interactive\Hearts of Iron IV\logs`: `error.log` and `game.log`. Search for "AUTO ECONOMY" in `game.log` to see everything the mod did.

## How it is made

The script files are written by the programs in [`source`](source), which also hold the simulator used for the tests. You don't need that folder to play.

## Licence

Uses scripted effects from [Millennium Dawn](https://github.com/MillenniumDawn/Millennium-Dawn), by the Millennium Dawn team, CC BY-SA 4.0. This submod is shared under the same licence: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Not affiliated with or endorsed by the Millennium Dawn team.
