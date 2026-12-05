# Water-loop evidence v1

**We now calculate collection, finite tank storage, conditional distribution and unmet irrigation demand over time. This does not establish that the physical garden works.**

OpenForma validates the declared fluidic network and its supplied nominal flows. A separate, project-owned Python calculator performs the daily water budget because the existing native fluidic model explicitly excludes reservoir accumulation and transient operation. There is no new scene-state engine, no invented machine motion, and no claim that this calculator is an existing Forma runtime capability.

## Contents

- [Results](#results)
- [Assumptions](#assumptions)
- [Calculation and event order](#calculation-and-event-order)
- [Native Forma checks](#native-forma-checks)
- [Scene and semantic bindings](#scene-and-semantic-bindings)
- [Run it](#run-it)
- [Evidence boundaries](#evidence-boundaries)
- [Sources](#sources)

## Results

The six bed interiors total 25.74 m². Under the declared **5 mm/day ETo**, **Kc = 1**, zero effective bed rainfall, and **90% irrigation efficiency**, net irrigation demand is **128.7 L/day**, requiring **143 L/day** from the tank.

| Synthetic scenario | Duration | First shortage | End storage | Result |
| --- | ---: | ---: | ---: | --- |
| 1,000 L initially, no rain or refill | 30 days | Day 7 | 0 L | 2,961 L cumulative unmet net demand |
| 200 L initially, conditional 150 L/day refill | 30 days | None | 410 L | All declared daily demand met, conditional on assumed supply and delivery |
| Empty tank; 20 mm roof rainfall on days 1 and 15 | 30 days | Day 2 | 0 L | 384 L collected; 3,515.4 L cumulative unmet net demand |
| 1,950 L initially; 100 mm storm on day 1 | 2 days | None | 1,714 L | 910 L overflows before irrigation |
| Full tank, only 10 irrigation minutes/day | 3 days | Day 1 | 1,946 L | Delivery constraint causes 112.5 L/day unmet net demand despite stored water |
| Empty tank, no input | 2 days | Day 1 | 0 L | Zero delivery; all demand unmet |

![Storage and unmet demand](water-budget.png)

These are deliberately specified test scenarios, not historical weather reconstructions, forecasts, or measured trials. The 150 L/day external water source has not been identified locally. A scenario with no shortage does not establish a feasible water source or crop yield.

## Assumptions

All assumptions live in [scenarios.json](scenarios.json):

- 2,000 L usable tank capacity and 12 m² catchment area match the existing scene's declared design metrics.
- Collection fraction 0.8, irrigation efficiency 0.9, and zero covered-tank losses are hypothetical inputs. Zero storage loss can be changed for sensitivity runs.
- ETo and Kc are supplied rather than estimated from local weather or a selected crop. Kc includes soil evaporation; no separate soil evaporation is subtracted.
- Effective rainfall on beds is explicitly zero in the shipped scenarios to isolate roof collection. This is conservative for exposed beds during rain, not a claim that rain cannot reach them.
- There is no soil-moisture carryover. Each day is a same-day net irrigation budget, not a prediction of plant stress, wilting, death, or yield.
- Nominal delivery is 0.3 L/min per bed. Most scenarios allow 120 irrigation minutes/day. The calculator limits delivery by both available inventory and those declared branch rates.
- The network's hypothetical straight rectangular conduits are calculation inputs, not detailed pipe bores extracted from the schematic CAD routes.
- The unresolved regional-versus-gridded annual rainfall discrepancy is not silently resolved or used as a daily weather series.

## Calculation and event order

For each scenario day, in this order:

1. Capture roof water: rainfall (mm) × catchment area (m²) × collection fraction = litres.
2. Add declared external supply. Overflow is any volume above usable tank capacity.
3. Remove the declared fractional storage loss from the remaining tank water.
4. For each bed, calculate net demand: max(0, ETo × Kc − effective rainfall) × growing area. One mm over one m² equals one litre.
5. Divide net demand by irrigation efficiency to obtain the gross requested volume.
6. Limit each request by nominal branch flow × available irrigation minutes. If total eligible delivery exceeds tank inventory, share available water proportionally among eligible requests.
7. Subtract gross withdrawals, report net delivery and irrigation losses, and retain unmet demand separately for each bed.

Every day checks: **starting storage + captured rain + external supply = ending storage + overflow + storage loss + gross irrigation**. The report also separates shortages caused by the delivery window from those caused by tank inventory. Inputs and core calculations use decimal arithmetic; JSON summaries use floating-point numbers and may show insignificant display rounding.

The ordering assumes supply arrives before that day's irrigation. Intraday rainfall, tank filling, pressure changes, and overflow timing are not resolved.

## Native Forma checks

[network.json](network.json) uses OpenForma's existing `FluidicSystem`: tank supply → header junction → six bed outlets. [network-requirements.json](network-requirements.json) independently requires all six paths, seven channel segments, and the nominal target rates.

The native checker verifies connectivity, internal nominal flow conservation, declared pressure-drop budgets, and fluid-property scope. Native laminar estimates return Reynolds numbers of 1,500 for the feed and approximately 667 for the branches; estimated straight-channel losses are approximately 0.027 kPa and 0.350–0.701 kPa respectively.

These are estimates at prescribed flows. They do **not** solve branch balancing or prove that the tank has sufficient elevation/head. The 10 kPa per-channel differential-pressure budget is a declared test bound, not a pump rating. Fittings, emitters, filters, minor losses, real pipe shapes, inlet conditions, and actual pressure supply remain unresolved.

## Scene and semantic bindings

The evaluator pins the exact `scene.json` SHA-256 and checks that tank, shelter, bed, and growing-medium IDs exist. Growing area is checked against the pinned asset dimensions. Capacity and catchment area must agree with the scene's semantic metrics. Each bed outlet maps to a named native fluidic channel.

The scene embeds an `evaluations.water_budget` record and both water and growing systems link to it. The existing colors, geometry, and placements are unchanged. `semantics.json` remains an exact export of the embedded record. Editing geometry requires reviewing inputs and explicitly repinning the scene; a mismatch fails instead of silently using stale dimensions.

Files:

- [scenarios.json](scenarios.json): inputs and assumptions.
- [network.json](network.json): native Forma fluidic declaration.
- [network-requirements.json](network-requirements.json): required paths and flows.
- [results.json](results.json): native validation, channel estimates, daily per-bed evidence, and summary results.
- [water-budget.png](water-budget.png): plot of saved numerical results.

## Run it

Use Python 3.12, from the repository root. A separate environment keeps this analysis dependency from changing the older preview pinned for the native asset-job adapter in the installation guide.

```bash
python3 -m venv .venv-water
.venv-water/bin/python -m pip install 'https://github.com/Mapped-Assembly/OpenForma/archive/a6256c2386ef33f5e87fa159b10af553f209f91d.zip'
.venv-water/bin/python tools/water_budget.py spaces/faux-cap/v1/water-loop/scenarios.json --output spaces/faux-cap/v1/water-loop/results.json
.venv-water/bin/python -m unittest discover -s tests -v
```

Optional plot regeneration:

```bash
.venv-water/bin/python -m pip install matplotlib
.venv-water/bin/python tools/plot_water_budget.py spaces/faux-cap/v1/water-loop/results.json --output spaces/faux-cap/v1/water-loop/water-budget.png
```

The tested source modules are also present in the pinned OpenForma main revision above. The analysis does not require starting the scene service or generating new CAD. Valid scenarios with shortages produce reports and exit zero; malformed declarations, stale scene bindings, or invalid native networks fail. Inspect `meets_declared_demand` to distinguish scenario success from successful execution of the calculator.

## Evidence boundaries

| Capability | Status |
| --- | --- |
| Declarative input and exact scene references | Implemented and checked |
| Nominal fluidic path and flow validation | Executed through OpenForma |
| Daily storage, collection, overflow, delivery limits and shortages | Calculated using explicit project-owned planning model |
| Actual hydraulic delivery | Not demonstrated |
| Collection fittings and hydraulic CAD redesign | Not implemented in this step |
| Soil moisture, crop growth and yield | Not simulated |
| Wind/sand protection performance | Not simulated |
| Measured real-world performance | No physical trials |

Ten regression tests cover analytical checks, conservation and tank bounds across all scenarios, overflow, inadequate delivery despite a full tank, effective rainfall, storage losses, invalid inputs, a broken native branch, stale scene pins, and complete native/scene integration.

## Sources

- [FAO water-harvesting design relationship](https://www.fao.org/4/u3160e/u3160e06.htm): area, rainfall, runoff, and efficiency relationship. Its field-catchment examples do not validate our hypothetical roof coefficient.
- [FAO-56 crop coefficient method](https://www.fao.org/4/X0490E/x0490e0b.htm): ETc = Kc × ETo under standard conditions. Our supplied ETo/Kc values are test assumptions.
- [OpenForma fluidic scope and formulas](https://github.com/Mapped-Assembly/OpenForma/blob/a6256c2386ef33f5e87fa159b10af553f209f91d/docs/fluidics.md): nominal networks and laminar rectangular-channel estimates; reservoir transients are explicitly out of scope.
