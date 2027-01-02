# How the mod is made and tested

The script files in `MD_Auto_Economy` are written by the Python programs in this folder. To change the mod, change these programs and build it again:

```
python3 gen10e.py build/NEW
```

`build/NEW` then holds the complete mod, ready to copy into the game's `mod` folder. The builder reads Millennium Dawn's own files, so it needs the folders `md203` and `md`:

```
git clone --filter=blob:none --no-checkout https://github.com/MillenniumDawn/Millennium-Dawn md
git -C md sparse-checkout init --cone
git -C md sparse-checkout set common events history interface localisation map resources/documentation
git -C md checkout 4272142e2697522634adc8a17551b785e6b2ed01
git -C md worktree add ../md203 d8398dbf1ee12bea46ab07259643fe9dcac04cc3
```

`md203` is Millennium Dawn 2.0.3, the version the mod is made for. `md` is the 2.1 development snapshot used here. Use a fresh source directory when changing these checkouts because the simulator caches parsed data in local pickle files. Use Python 3.12 on Linux for the tested multiprocessing behavior.

## The builder

| File | What is in it |
| --- | --- |
| `dsl.py` | turns my short notation into Hearts of Iron IV script; the tuning numbers are in `P`, and `data/settings.json` holds the ones of the released version |
| `gen10a.py` | what money, Political Power and factories are worth, and the value of every possible move |
| `gen10b.py` | carrying out a move, leasing, treasury, fuel, reactor fuel |
| `gen10c.py` | the builder and keeping count of the orders |
| `gen10d.py` | switching on and off, updates, the weekly plan, foreign deals |
| `gen10e.py` | buttons, panel, windows, texts |
| `gen10f.py` | moves with the internal factions, workers |
| `gen10g.py`, `resw.py` | the advice for research and special projects |
| `gen10h.py`, `focsafe.py` | the advice for national focuses, and which ones it must never name |
| `gen10i.py` | the advice for weapon sales |
| `gen10k.py` | the green marks in event windows |
| `gen10l.py`, `logtool/` | the record of the game, and the Windows program that keeps it in a folder |
| `vers.py` | names that differ between Millennium Dawn 2.0.3 and 2.1 |
| `gen10m.py`, `natcomp.py` | generate the special decisions, their availability, benefits, costs and cooldowns |
| `natlist.py`, `natpick.py`, `natchoice.json` | identify and review candidates. A nonempty reason excludes a decision. The generator drops unsupported choices as well |
| `natids.json` | stable numbers used in save flags. Append new IDs and preserve all previous numbers |
| `natwatch.py`, `natworth.py`, `mertest.py` | evaluate when choices become available, estimate their economic value and exercise Mercosur membership |
| `readme.py`, `readme15.md` | the readme of the mod and of this page |
| `data/foclist.json`, `data/foclist21.json` | the best order of national focuses for every focus tree, found with `race.py` |
| `base_triggers.txt`, `base_on_actions.txt` | two small parts written by hand |

The tuning numbers can be changed without touching a file: `MDP='{"mode0":1}' python3 gen10e.py build/GROWTH` builds a version that starts with the goal "fastest growth". The tests below need such a version, because nobody presses buttons in them. Without it they play the goal "balanced".

## The simulator

`world.py` runs Millennium Dawn's own economy scripts for one country, without the game. `pdx.py` and `jit.py` read and run the script language. `focusx.py`, `focussim.py` and `focusdata.py` play national focuses and events, `army.py` the upkeep of the army, `fdimodel.py` the foreign investors, `aiplay.py` and `aidec.py` a country played by an imitation of the game's AI.

Construction, trade, fuel and time are imitations of the game's rules, and there are no wars and no elections. So a good result here is not proof that the real game behaves the same.

## Tests

`NEW` and `OLD` stand for folders in `build`. Countries are written as tags with commas between them, or as a file like `data/TM.txt`.

| Command | What it does |
| --- | --- |
| `python3 cmp4.py data/a.jsonl 10 BRA,GER,TUR 1,2 old=OLD:wise:old new=NEW:panel:adv:data/marks.json events` | plays both versions in three countries for 10 years, two games each. `panel:adv:data/marks.json` is a player who does what the panel and the green marks say. Versions before 1.2 give no advice, so there `wise:old` picks good focuses and technologies himself. The final comparison was made this way in all countries |
| `python3 trsum.py old data/a.jsonl years=5,10` | reads that result: growth against `old` in log-%, with its error |
| `python3 survey.py data/s.jsonl 10 data/TALL.txt 1 OLD NEW` | every country in the world, one game each |
| `python3 svshow.py data/s.jsonl OLD NEW` | reads that result |
| `python3 unrestwhy.py NEW GER 1 10` | where the protests in one country come from |
| `python3 refused.py NEW GER,BRA 1 10` | moves that Millennium Dawn refused, and weeks in which the mod was stuck |
| `python3 census.py data/c.json NEW GER,BRA 1 7 root=md` | how often the mod did what; compare it with a run without `root=md` to find moves that no longer work in the newer version |
| `python3 readlog.py SEND_THIS.zip sim build=GROWTH` | reads the record of a real game, lets the simulator play the same country with the same goal, and shows where the two differ |
| `python3 recall.py NEW md203 12 4` | every country with and without the record: it must change nothing |
| `python3 logtest.py` | 24 checks on difficult logs for the Windows program. Needs PowerShell in the folder `pwsh` |
| `python3 check10.py build/NEW` | every name must exist in Millennium Dawn, both in `md203` and in `md` |
| `python3 scopelint.py build/NEW/MD_Auto_Economy` | variables and flags that are read but never written |
| `python3 pricechk.py build/NEW/MD_Auto_Economy 6 60` | every law the mod buys in 60 countries: what it paid and what Millennium Dawn asks (add `md` for the newer version) |
| `python3 smoke.py NEW 30 4` | the mod in every country for 30 weeks: crashes, unknown commands, impossible numbers |
| `python3 wartest.py NEW` | the planned war: presses every button and chooses every answer of the windows, with the year and the war set by hand |
| `python3 warlead.py result.jsonl 16 POL,BRA 1,2 1 0,4,6,8`, `python3 wlana.py result.jsonl` | how many years before a war the goal should change: fastest growth for 0, 4, 6 and 8 years, then army |
| `python3 stress.py off result.txt 2` | with the mod in `build/full`: switching off gives the old settings back (also `up`, `pause`, `long`, `all`) |
| `python3 latechk.py build/NEW/MD_Auto_Economy 10 GER,POL,EST` | what happens if the game refreshes its numbers only the next day |
| `python3 race.py data/r.jsonl NEW 15 1,2 3,1 LISTS` | which order of national focuses is best, in rounds; `flist.py` looks for new orders |
| `python3 fill.py data/f.json data/foclist.json NEW` | puts the other economic focuses of every tree behind the tested list; `vallist.py` makes lists only from the worth of every focus; `readnames.py` and `descscan.py` print the names and descriptions that a person should read before a list is used |
| `python3 focwhy.py BRA 10 NEW data/foclist.json` | one game that follows the list of a country: which focuses were done, and what stops the others |
| `python3 cutall.py data/c.jsonl EST_focus_tree,germany_focus 0,4,8,300 NEW:1 NEW:2` | the same game with only the first 0, 4, 8 or all focuses of a list; a step that makes the economy smaller hides a trap |
| `python3 trapscan.py` | listed focuses that change the number of workers a building needs |
| `python3 mkfoc.py write` | writes the final lists of national focuses: first the order that won in whole games, then the other economic focuses. `trim.py` leaves out what does nothing for the economy, `keepnames.py` keeps those that a person chose, `promo.py`, `promo2.py`, `promo3.py` and `labrun.py` look for a chain that should come first |
| `python3 danger.py`, `python3 useless.py`, `python3 cross21.py data/foclist.json` | listed focuses that have to do with wars, alliances or governments, that help nobody, or that are gone in the newer version |
| `python3 sameplay.py OLD NEW GER,BRA 4` | do two versions play exactly the same? Useful after tidying up |
| `python3 finsum.py data/a.jsonl`, `python3 grp.py old data/a.jsonl`, `python3 wk.py data/a.jsonl old` | other ways to read a result of `cmp4.py`: one table, by size of the economy, country by country |
| `python3 numfill.py write` | the numbers of the final comparison for the readme (`data/numbers.json`) and the table in the release text |
| `python3 panwhy.py SPR 10 NEW` | why the panel names no national focus: what the listed ones wait for |
| `python3 why.py NEW GER 60` | the value of every move the mod looks at, week by week |
| `python3 fcost.py NEW DMI 1 6 marks`, `python3 budget.py NEW DMI 2`, `python3 logs.py NEW DMI 1 6 .`, `python3 lab.py NEW DMI 1 6` | where a small country loses its money, where it goes every year, what the mod did, and its workers |
| `python3 evopt.py data/e.jsonl NEW GER,BRA 1 6`, `python3 evoptsh.py data/e.jsonl` | what every answer to an event is worth years later; `evprice.py` finds answers with a fixed price that small countries cannot pay |


## Reproducing the 1.5 checks

[Read the 1.5 test report](TESTS-1.5.md) for the scope, results and limitations. Build the six starting configurations in a fresh directory. Use the tagged MD files and development commit above.

```sh
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 MDAE_JOBS=2
bash mk.sh TB '{"nat":0,"docks":0}' TG '{"nat":0,"docks":0,"mode0":1}' TA '{"nat":0,"docks":0,"mode0":2}' \
           ZB '{}' ZG '{"mode0":1}' ZA '{"mode0":2}'
```

Run `bash fin15.sh static` for name, variable, war, decision and dockyard checks on both MD snapshots. The other sections are `countries`, `compare`, `updates`, `prices`, `extra` and `cwtools`. Running the script without arguments executes all sections. Avoid rebuilding while a test is running. The script writes to `fin/` and `data/eq15.jsonl`. Inspect the reports with `python3 sum15.py` and `python3 eq15.py`.

For `updates`, extract the old mod directories from the public repository into `build/SB` (1.3, 1864de2), `build/RB` (1.2, 46af6b5), `build/N2` (1.1, 66ec9f8) and `build/K` (1.0, 87b4b29). An original `v06/MD_Auto_Economy` can also be supplied. The separate `legacy` test sets the known pre-1.0 flags and saved reserve directly.

For `cwtools`, install .NET 9, extract the NuGet package CWTools.CLI 0.6.0-alpha to `cw/clipkg`, clone `cwtools/cwtools-hoi4-config` to `cw/config`, and use the `hoi4` branch of `cwtools/cwtools-cache-files` for `cw/cache/hoi4.cwv.bz2`. The comparison uses a partial set of MD definitions. Read the changed diagnostics alongside `check10.py`.

For the six-seed comparisons, use a new output file for each build pair. The settings in `data/mi.json` follow the mod's advice, including a one-time simulated reduction in army size under financial pressure. The country lists for B, G and A are in `compare15.py`.

```sh
for goal in B G A; do
    tags=$(python3 -c "from compare15 import TAGS; print(TAGS['$goal'].replace(' ',','))")
    python3 cmp4.py "data/pairs-$goal.jsonl" 8 "$tags" 971,972,973,974,975,976 \
      "T$goal=T$goal:panel:adv:data/mi.json" "Z$goal=Z$goal:panel:adv:data/mi.json" events "p=$MDAE_JOBS"
    python3 compare15.py "$goal" "data/pairs-$goal.jsonl"
done
```

To check the mix of military factories and dockyards on the same seeds, run `python3 dockn.py`. Package the balanced install with `python3 package15.py build/ZB MD_Auto_Economy_1.5.zip`. The packager verifies the descriptors, filenames, language encoding and contents of the resulting archive.
