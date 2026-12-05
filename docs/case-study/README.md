# Case study: Faux Cap, southern Madagascar

Research date: 5 December 2026  
Status: preliminary research for a hypothetical demonstration plot; not a surveyed site or a validated engineering design.

## Purpose and project context

The main application opens on a globe. Selecting the Faux Cap case study reveals local conditions and evidence, then opens a Forma space where users can inspect and revise systems for food production.

This is the first case study, not the geographic limit of the platform. We are investigating how environmental constraints translate into practical infrastructure: water supply and storage, irrigation, wind protection, growing beds, and potentially shade or food storage. Robotics is optional.

The initial space is a hypothetical 20 × 20 metre plot. Its location within the Faux Cap area has not been surveyed or selected for real construction.

## Why this location

Faux Cap is in the Androy region of southern Madagascar. WFP documents windblown sand encroaching on fields and settlements, as well as unreliable cultivation associated with insufficient rainfall [1]. Regional environmental information describes Androy as semi-arid, with irregular rainfall and strong drying winds [2].

This supports a case study centered on environmental barriers to food production. Poverty, infrastructure, maintenance capacity, and access to resources also influence outcomes; physical infrastructure addresses only part of food insecurity.

## Findings and evidence scope

| Factor | Finding | Scope and limitations | Design relevance |
| --- | --- | --- | --- |
| Climate | Semi-arid regional conditions | Androy description, not a plot measurement [2] | Evaluate limited and irregular water availability |
| Annual rainfall | Regional summary reports approximately 400 mm, poorly distributed through the year | Averaging period is not specified in the cited summary; not a Faux Cap station normal [2] | Context only; do not use as a verified tank-sizing input |
| Rainfall timing | Historical southern Androy research describes storm rainfall especially during December–March and substantial variation between years and places | Historical evidence; source refers to observations beginning in 1961 and is not a current climate normal [3] | Test seasonal storage, dry spells, and overflow separately |
| Wind | Persistent drying winds are described regionally; historical coastal research identifies southeasterly trade winds | Qualitative regional evidence; current plot-level wind rose and gust statistics remain unknown [2,3] | Investigate barrier orientation, anchoring, and exposed growing areas |
| Moving sand | Sand has buried fields, homes, and infrastructure around Faux Cap | Direct local reporting, published in 2021 [1] | Include sand protection in the initial site layout |
| Existing response | WFP documents vegetation used to stabilize dunes and reduce wind exposure | Local precedent, not a quantified performance model for our design [1] | Investigate locally suitable vegetation and protective structures |
| Soil and contamination | Plot-specific fertility, texture, salinity, contaminants, and water quality have not been established | Unknown | Require measurements before specifying amendments or treatment |

The historical research in [3] was available through indexed text excerpts; the full PDF could not be opened during this research pass. Treat it as provisional corroboration, not the sole basis for a quantitative design decision.

## Preliminary NASA POWER climate profile

A NASA POWER climatology request was made near Faux Cap at **latitude -25.550, longitude 45.533** [4]. These coordinates are a research query point, not surveyed plot boundaries.

The response identified:
- Period: **January 2001–December 2025**, a 25-year climatology.
- Sources: **MERRA2, POWER**.
- API version: **v2.10.2**.
- Air temperature and humidity height: **2 metres**.
- Wind speed height: **10 metres**.

NASA describes the underlying meteorology as reanalysis combining models and observations [5]. A point API request does not make the data a point measurement. Grid representation and coastal exposure must be considered before using these values for site design.

| Variable | Returned value | Interpretation |
| --- | --- | --- |
| Annual mean air temperature | 23.86 °C | Preliminary gridded estimate |
| Warmest monthly mean temperature | 26.55 °C, January | Monthly mean, not maximum temperature or heatwave extreme |
| Coolest monthly mean temperature | 20.76 °C, July | Monthly mean, not minimum temperature or frost threshold |
| Annual mean relative humidity | 75.57% | Air humidity; does not establish soil moisture or available water |
| Annual mean wind speed at 10 m | 6.71 m/s, approximately 24.2 km/h | Mean wind, not gust speed or structural design load |
| Annual mean precipitation rate | 2.59 mm/day | Approximately 945 mm/year using 365 days; conflicts with regional context |

### Monthly values returned by the API

Precipitation is a monthly mean **daily rate**, not a monthly total.

| Month | Mean air temperature (°C) | Relative humidity (%) | Wind at 10 m (m/s) | Precipitation rate (mm/day) |
| --- | ---: | ---: | ---: | ---: |
| January | 26.55 | 76.94 | 7.28 | 4.61 |
| February | 26.45 | 77.93 | 7.37 | 5.10 |
| March | 25.91 | 79.40 | 7.02 | 4.61 |
| April | 24.40 | 78.65 | 6.49 | 2.83 |
| May | 22.79 | 76.97 | 6.18 | 1.83 |
| June | 21.45 | 75.80 | 6.26 | 1.21 |
| July | 20.76 | 74.51 | 6.28 | 1.15 |
| August | 21.33 | 73.35 | 6.51 | 0.91 |
| September | 22.40 | 71.71 | 6.66 | 1.19 |
| October | 23.71 | 72.61 | 7.02 | 1.65 |
| November | 24.69 | 73.39 | 6.85 | 2.37 |
| December | 26.03 | 75.67 | 6.67 | 3.70 |

These values were transcribed from the successful API response during the research session. The URL is reproducible, but its default climatology period may change in the future. Retain the period above when interpreting this table.

## Unresolved rainfall discrepancy

The regional environmental summary reports roughly **400 mm/year**, while NASA POWER returns an annual mean rate equivalent to approximately **945 mm/year**.

These are different kinds of evidence. They do not establish that either number is the correct rainfall normal for our plot. Possible contributors include spatial coverage, coastal grid representation, averaging period, and dataset methodology. The cause has not been determined.

**Do not silently average the values or select one as ground truth.** Until reconciled:

1. Mark rainfall inputs as provisional.
2. Use explicitly labeled sensitivity scenarios if demonstrating calculations.
3. Do not publish a final storage size, reliable harvest volume, or supported growing area based on these numbers.
4. Obtain a station record or an independently checked rainfall series near Faux Cap.
5. Compare common periods, units, missing observations, and spatial coverage.

Annual precipitation alone also hides the sequence of dry days. Storage sizing requires a time-stepped water balance.

## Implications for the first Forma design

The following are proposed design responses, not demonstrated performance claims.

| Priority | Candidate system | What we need to evaluate |
| --- | --- | --- |
| 1 | Credible water source, storage, and irrigation network | Supply availability, replenishment, storage capacity, losses, crop demand, unmet demand |
| 2 | Wind and sand protection | Site orientation, barrier placement, materials, maintenance, establishment time for vegetation |
| 3 | Growing beds and soil management | Measured soil conditions, drainage, available amendments, water retention, labor |
| 4 | Shade where justified | Seasonal sun exposure, crop needs, ventilation, water demand, wind loading |
| 5 | Food handling and storage | Crop-specific requirements, capacity, operating cost, energy and water use |

A tank is storage, not a water source. A larger growing area is not useful if its irrigation demand cannot be supplied.

The temperature profile supports evaluating exposure and shade, but does not by itself justify an enclosed greenhouse. Humidity values do not establish that atmospheric water harvesting would be practical.

Forma should represent the physical assets, layout, connections, and supported behavior. Separate transparent calculations should provide water and cost estimates. Windbreak effectiveness, thermal behavior, crop growth, and yield must not be presented as physically simulated unless an appropriate model is actually implemented and checked.

## Data needed next

| Data | Why it matters | Current status |
| --- | --- | --- |
| Daily rainfall history and monthly normals | Reconcile rainfall discrepancy; calculate dry spells and collection | Not validated |
| Reference evapotranspiration and crop coefficients | Estimate crop water demand | Not retrieved |
| Wind rose and extreme gusts | Barrier orientation and structural requirements | Not retrieved |
| Solar radiation and site shading | Evaluate shade and solar-powered equipment | Not retrieved |
| Reliable water source and seasonal flow | Establish whether irrigation is feasible | Unknown |
| Water salinity and quality | Assess irrigation suitability and treatment needs | Unknown |
| Soil texture, infiltration, nutrients, and salinity | Select beds and amendments | Unknown |
| Local materials, costs, maintenance skills, and crop preferences | Make the design usable and affordable | Unknown |

No verified pollution measurements were found for the hypothetical plot. Pollution must remain unknown rather than becoming an assumed design constraint.

## Sources

1. **World Food Programme.** [Dune-fixing in Madagascar: A line in the sand for extreme weather](https://www.wfp.org/stories/dune-fixing-madagascar-line-sand-extreme-weather), 17 December 2021. Local reporting on Faux Cap, moving sand, cultivation, and vegetation barriers.
2. **Madagascar environmental information portal / Office National pour l’Environnement.** [TBE — Région Androy](https://www.pnae.mg/tbe/region-androy.html). Regional description of semi-arid conditions, approximately 400 mm rainfall, irregular distribution, and drying winds. Climate averaging period not specified.
3. **Historical research hosted by Madagascar’s academic documentation service.** [L’érosion et les essais de brise-vents](https://madadoc.irenala.edu.mg/documents/11855_for%2013154-2.pdf). Historical southern Androy coastal context; full publication date not verified. Indexed excerpts reviewed, full PDF access unsuccessful.
4. **NASA POWER.** [Climatology API request near Faux Cap](https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M,T2M_MAX,T2M_MIN,PRECTOTCORR,RH2M,WS10M&community=AG&longitude=45.533&latitude=-25.55&format=JSON). Successful response retrieved 5 December 2026; returned period 2001–2025. Only the mean temperature, humidity, wind, and precipitation fields are used above.
5. **NASA POWER.** [Meteorological data methodology](https://power.larc.nasa.gov/docs/methodology/data/sources_meteorology/) and [Climatology API documentation](https://power.larc.nasa.gov/docs/services/api/temporal/climatology/). Dataset interpretation and request format.
6. **FAO.** [Acting early to ensure food security for farmers in southern Madagascar](https://www.fao.org/newsroom/story/Acting-early-to-ensure-food-security-for-farmers-in-southern-Madagascar/), 26 April 2019. Additional regional context for drought, wind, silting, and adaptation.
