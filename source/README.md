# How the mod is made and tested

The script files in `MD_Auto_Economy` are written by the Python programs in this folder. To change the mod, change these programs and build it again:

```
python3 gen10e.py out
```

`out` then holds the complete mod, ready to copy into the game's `mod` folder. The builder copies a few effects from Millennium Dawn itself, so it needs the `md203` folder described under Simulator.

| File | What is in it |
| --- | --- |
| `dsl.py` | turns my short notation into Hearts of Iron IV script; the tuning numbers are in `P` |
| `gen10a.py` | what money, Political Power and factories are worth, and the value of every possible move |
| `gen10b.py` | carrying out a move, leasing, treasury, fuel, reactor fuel |
| `gen10c.py` | the builder and keeping count of the orders |
| `gen10d.py` | switching on and off, updates, the weekly plan, foreign deals |
| `gen10e.py` | buttons, panel, texts, readme |
| `gen10f.py` | moves with the internal factions |
| `base_triggers.txt`, `base_on_actions.txt` | two small parts written by hand |

## Simulator

The simulator runs Millennium Dawn's own economy scripts for one country, without the game. Construction, trade, fuel and time are imitations of the game's rules, so a good result here is not proof that the real game behaves the same.

It needs Millennium Dawn 2.0.3 in a folder called `md203` next to these files:

```
git clone https://github.com/MillenniumDawn/Millennium-Dawn md
git -C md worktree add ../md203 d8398dbf1ee12bea46ab07259643fe9dcac04cc3
```

| Command | What it does |
| --- | --- |
| `python3 run10.py EST 10 out/MD_Auto_Economy` | Estonia for 10 years, one line per year |
| `python3 dry35.py out/MD_Auto_Economy 35 CHI,RAJ,USA` | days without fuel, stability, leases and tax changes per year |
| `python3 stress.py off result.txt 2` | switching off gives the old settings back (also: `up`, `pause`, `long`, `all`) |
| `bash groups.sh NAME '{}'` | scores four groups of countries, about a minute |
| `bash sv11.sh NAME out/MD_Auto_Economy 10` | every country in the world for 10 years, about 10 minutes |
| `python3 svshow.py NAME 12` | reads that result and shows the 12 worst countries |
| `python3 cmp.py OLD NEW 12` | compares two of those results |
| `python3 same.py OLD NEW 4 60` | do two builds do exactly the same in 60 countries |
| `python3 late.py out/MD_Auto_Economy 10 GER,POL,EST` | what happens if the game refreshes its numbers only the next day |
| `python3 bk.py out/MD_Auto_Economy 5 all` | countries that go bankrupt, and what the mod does meanwhile |
| `python3 prices.py out/MD_Auto_Economy 6 60` | every law the mod buys in 60 countries: what it paid and what Millennium Dawn asks (add `md` at the end for the newer version) |
| `python3 curve.py 10 countries.txt result.json A=out1/MD_Auto_Economy B=out2/MD_Auto_Economy` | the growth of several builds over the years; `countries.txt` holds tags with commas between them |
| `python3 curveshow.py result.json A` | compares the whole curves of that result with build A |
| `python3 waste.py 10 all result.json out/MD_Auto_Economy` | what every country leaves unused: money, factories, slots, workers |
| `python3 check10.py out` | checks that every name exists in Millennium Dawn, both in `md203` and in `md` |
| `python3 scopelint.py FILE` | finds variables that are read but never written |

| `python3 mt.py result.jsonl 10 4 out BRA,GER,TUR 1,2` | the mod with national focuses and events: 10 years, 4 processes, seeds 1 and 2 |
| `python3 aiplay.py result.json 25.1 4 md203 BRA,GER,TUR 1,2` | the same countries played by an imitation of Millennium Dawn's own AI |
| `python3 smoke.py out 30 4` | the mod in every country for 30 weeks: crashes, unknown commands, impossible numbers |

`focussim.py`, `focusx.py` and `focusdata.py` choose national focuses and fire events, `aidec.py` holds the decisions of the AI. `world.py` is the simulator itself, `pdx.py` reads and runs the script language, `gdp0.json` lists the countries.

Two settings go in front of a command. `MDDIFF=4` sets the difficulty, 0 is the easiest and 4 the hardest: with 4 hardly any country sells reactor fuel. `MDROOT=md` makes `curve.py` use the newer Millennium Dawn.
