# Auto Economy 1.5 test report

**These results come from a simulator.** No game has been run in Hearts of Iron IV. The simulator executes Millennium Dawn's economic scripts for one country at a time. It approximates trade, construction, fuel, military upkeep, Political Power and other countries. It does not play wars or elections. War tests set or schedule the relevant conditions.

## Eight-year comparisons with 1.4

Each pair starts in 2000 and uses the same country, goal and seed. Both builds follow the panel's advice and the event recommendations. The test player can reduce the army once if the financial warning is severe. This is a simulated player action. Auto Economy cannot disband your units.

| Goal | Countries | Pairs | Year 8 GDP change | Standard error | Games with a collapse warning, 1.4 → 1.5 | Defaults, 1.4 → 1.5 |
|---|---:|---:|---:|---:|---:|---:|
| Balanced | 28 | 168 | +1.49% | 0.64 | 0 → 0 | 0 → 0 |
| Fastest growth | 12 | 72 | +3.72% | 1.30 | 2 → 5 | 0 → 0 |
| Army | 18 | 108 | +1.99% | 0.69 | 0 → 0 | 0 → 0 |

The [348 paired results](data/pairs15.csv) include final GDP in billions and warning and default counts. Each country has six seeds, 971–976. GDP change is the geometric mean of the 1.5 to 1.4 ratios. The standard error is measured in log percentage points across country means. The samples emphasize countries with economic decisions and navies. They cannot predict the effect in every country.

- **Balanced** improved most in Japan and Iran. Uzbekistan and Syria fell by roughly 5% and 4%. The effect of a particular change can vary from seed to seed.
- **Fastest growth** gave the biggest GDP increase and more financial warnings. The total time under warning rose from 203 to 245 days across the sample. Italy, Ukraine and Australia had additional warnings lasting 7–21 days per run. In China both versions spent 196 days under warning on seed 973.
- **Army** changes the mix of construction. Across six Brazilian runs, mean dockyards rose from 2.83 to 6.83 and military factories fell from 35.50 to 31.17. Japan averaged 14 dockyards in both versions. The comparison does not measure combat performance.

## What changed in testing

- In the unfinished build, Armenia spent 75 Political Power on a project that pays out randomly after 500 days. A default followed much later on seed 974. The new rule delays projects with random rewards over a year away when the budget is in deficit and the debt service estimate reaches 20% of income. On that seed, final GDP went from 256.52 to 397.46 billion and the default disappeared. The six final Armenia runs had no warnings. This is a regression test on a known case, so it gives limited evidence about other countries.
- Queued dockyards now count toward future employment every week until completion. Direct tests cover pausing, the small-navy option, the target ratio, coastal placement and freeing the worker estimate on completion.
- The generator guards renamed reactor technologies even when their old names appear in graphics paths. It only includes decisions on the reviewed list. The generated scripts contain 296 unique special decisions. The two other candidates on the list did not compile into moves. Existing save IDs were preserved.

## Scope

Mercosur membership requests are included. Their expected return is an estimate. The earlier tests found that adopting the euro reduced GDP by about 1.7% in 43 simulated accessions. Joining the EU and adopting the euro stay with the player. The builder skips new battery parks because of their cost and nuclear plants because of low estimated returns per construction point. It can still buy fuel for existing reactors. Decisions unique to the 2.1 development version await separate measurements.

## Release checks

| Check | Outcome |
|---|---|
| All 231 countries, all three goals | 693 smoke runs of 30 weeks and 1,386 longer runs across both MD snapshots. No crashes or out-of-range values |
| Planned war in 2007 | 462 country runs and 606 checks of the war controls across the three goals and both MD snapshots |
| Long runs | Eight countries per goal for 35 years, 24 completed |
| Law prices | All 5,299 observed charges matched the game's price within the test tolerance |
| Updating saves | Eight countries per release from 1.0 through 1.4 reached 1.5. For older saves, eight synthetic tests exercised the legacy flags and reserve. The original 0.6 build was unavailable |
| Settings and recorder | 48 switch-off cases restored the settings and preserved the game's own timer. The 12 existing pause cases matched 1.4. Both snapshots passed the new pause and dockyard tests. All 24 PowerShell recorder checks passed on Linux |
| Short comparisons | 144 games, 72 pairs. Sixteen pairs changed, confined to eight countries with relevant decisions or naval construction |
| Mercosur | Colombia and Venezuela each requested associate and full membership once in the five-year scenario |
| Script checks | No missing names or variable scope failures. CWTools reported no additional errors over the 1.4 baseline. It still reports existing errors and additional warnings and informational messages, including references outside the partial MD overlay |

The release build was checked again after removing an unreachable battery charge from Japan's Shikoku project estimate. The estimate preserves its 7.5 billion cost and leaves the payment switch untouched. All 18 Japanese replays and the full country rerun matched the earlier economic results.

### Limits and remaining issues

- The 35-year tests recorded 36 days without fuel in China, 34 in India and 25 in the United States.
- Construction counts sometimes differ from the simulated queue. Poland showed this for 14 weeks and Ethiopia for 25 weeks, also present in 1.4. Other simulator warnings include requests above the available oil supply and building orders at capacity.
- The simulator cannot execute every game command or trigger. Examples include some diplomatic and political conditions. A successful run confirms that the simulation completed within its checks. An in-game test on a copied save is still needed.
- In a separate five-year test across all 231 countries without the simulated player's interventions, 14 countries recorded a bankruptcy warning, default or collapse. Six had at least one default and four suffered a collapse. Replaying these 14 cases on 1.4 produced the same financial incident counts, including Armenia's settled default in this scenario. The six-seed comparisons above use a different scenario.

## How to reproduce the checks

See the [source instructions](README.md) for commands. The pinned Millennium Dawn inputs are [2.0.3](https://github.com/MillenniumDawn/Millennium-Dawn/tree/d8398dbf1ee12bea46ab07259643fe9dcac04cc3) and the [2.1 development snapshot](https://github.com/MillenniumDawn/Millennium-Dawn/tree/4272142e2697522634adc8a17551b785e6b2ed01). A development snapshot may change before release. The balanced 1.4 comparison uses the same gameplay scripts as the published 1.4 build. Growth and army use the corresponding starting goal.
