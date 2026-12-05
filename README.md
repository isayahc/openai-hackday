# openai-hackday

Explore a place. Understand its constraints. Use Forma to design systems that help people grow food there.

An OpenAI Hackday project at NYU connecting location-based research with the design of physical spaces. The main interface is a globe. Each case study opens into a Forma environment where users can inspect, develop, and compare systems suited to local conditions.

**Status:** The first [Forma space](spaces/faux-cap/v1/README.md) is authored and validated: native CAD, a Rust scene, and attached space/system semantics. A [water-loop planning evaluation](spaces/faux-cap/v1/water-loop/README.md) now combines native Forma network checks with a project-owned daily water budget. The globe interface, hydraulic delivery, crop growth, and wind-protection simulations remain planned.

## Table of contents

- [Installation](#installation)
- [Why I am building this](#why-i-am-building-this)
- [The experience](#the-experience)
- [First case study: Faux Cap, southern Madagascar](#first-case-study-faux-cap-southern-madagascar)
- [Hackday scope](#hackday-scope)
- [Role of Forma and AI](#role-of-forma-and-ai)
- [Evidence and evaluation principles](#evidence-and-evaluation-principles)
- [Beyond the first case study](#beyond-the-first-case-study)
- [Sources](#sources)
- [Climate research](docs/case-study/README.md)
- [Water-loop calculations and evidence](spaces/faux-cap/v1/water-loop/README.md)
- [Forma space v1, semantics, and preview](spaces/faux-cap/v1/README.md)

## Installation

Follow the [installation and local viewing guide](docs/installation.md) for prerequisites, pinned dependencies, service startup, scene loading, the colored viewer, and restart instructions. Linux/WSL2 commands are provided. The current runnable experience is the Forma space; the globe interface is still planned.

## Why I am building this

I came to this hackday interested in the connection between poverty, food access, and sustainability. I want to explore places where drought, difficult soil conditions, extreme climate, or pollution constrain food production, and ask what practical systems could help.

My starting point is the physical environment: what makes it difficult to grow food here, what resources are available, and what could we build within those limits? Understanding a problem should lead into designing and evaluating a response.

I have been building Forma to work with physical assets, spaces, and systems. This project applies that work to a concrete human need. AI can help gather evidence and translate constraints into design requirements; Forma can give those requirements a spatial, inspectable form.

The solution does not have to be a robot. Water storage, irrigation, wind protection, shade, growing beds, and food storage may be the most useful interventions. Automation belongs where it improves the outcome and can be maintained locally.

The aim is to help people reason about feasible infrastructure for food production. A useful design must account for cost, water availability, materials, maintenance, and the people who would use it.

## The experience

### 1. Start on the globe

The globe is the main navigation interface. Users select a location or case-study marker to open a panel containing:

- Local context and the food-production problem.
- Key environmental constraints and supporting sources.
- Known conditions, assumptions, and missing measurements.
- Available project spaces and an **Explore growing space** action.

A location can contain multiple spaces. Madagascar is the first case study within this broader experience.

### 2. Understand the issues

Before generating a design, identify and prioritize the constraints. Research may include rainfall, temperature, wind, soil information, water availability, and evidence of pollution where relevant.

Every finding should retain its source, date, and geographic scope. Regional evidence is useful context; it is not a measurement of an individual plot.

### 3. Enter the Forma space

Open the selected project's 3D environment to inspect the site and proposed systems. Users should be able to see why each component exists, which issue it addresses, and how it connects to the rest of the design.

### 4. Compare and revise

Change a constraint such as budget, available water, plot size, or material availability. Compare candidate designs using explicit calculations and supported simulations, then revise the space.

The intended loop is:

**Location → evidence → prioritized issues → design requirements → Forma space → evaluation → revision.**

## First case study: Faux Cap, southern Madagascar

The first case study focuses on the area around Faux Cap in the Androy region of southern Madagascar. It provides a documented setting where drought, water scarcity, strong winds, and moving sand affect farmland and livelihoods.

WFP documents dune stabilization and vegetation barriers around Faux Cap, including efforts to protect land and support renewed cultivation [1]. FAO describes recurrent drought, strong winds, and silting as agricultural challenges in southern Madagascar [2].

This case study focuses on environmental constraints rather than a war-driven food crisis. Food insecurity still has multiple causes: poverty, infrastructure, resource access, and other social conditions influence what can work. A growing-space design addresses part of that problem.

The initial demonstration will use a **hypothetical 20 × 20 metre plot** in the regional context. It is not a surveyed property or a deployment-ready engineering plan.

### Initial issue-to-system map

| Issue | Evidence or measurements needed | Candidate systems | Evaluation |
| --- | --- | --- | --- |
| Water scarcity | Seasonal rainfall, dependable supply, source capacity | Catchment, storage tanks, pipes, drip irrigation | Water balance, storage duration, unmet demand |
| Wind and moving sand | Wind direction, site exposure, sand movement | Porous windbreaks, protective barriers, vegetation zones | Placement, materials, protected-area estimates where supported |
| Heat and moisture loss | Temperature, solar exposure, crop needs | Shade structures, mulch, protected growing areas | Shade coverage and estimated demand changes |
| Soil limitations | Texture, fertility, infiltration, salinity | Amended beds, composting areas, contained growing systems | Material inputs, drainage requirements, cost |
| Post-harvest losses | Crop type, harvest volume, storage requirements | Drying racks, ventilated storage, suitable cooling | Capacity, energy needs, operating requirements |
| Budget and maintenance limits | Local materials, skills, labor, funding | Modular structures and accessible plumbing | Quantities, estimated cost, repair and maintenance access |

Drought, wind, and sand are documented regional issues. Plot-specific soil properties and other constraints require further investigation. Pollution is an issue the platform should investigate when relevant; it is not an established condition of this demonstration site.

## Hackday scope

Build one complete journey from a globe marker to a useful design comparison:

1. Select the Faux Cap case study on the globe.
2. Read a sourced summary of the main constraints.
3. Open its demonstration plot in Forma.
4. Inspect an initial design combining water storage and distribution, wind protection, and growing beds.
5. Compare a baseline plot with an adapted design.
6. Change an input and see the affected design and calculations update.

The first quantitative priority is a **water budget**. Storage must have a credible replenishment source. The model should show supply assumptions, irrigation demand, losses, and shortages; adding a tank does not create water.

A successful demo makes the relationship between evidence and design visible. A user should be able to explain why a component was added and what tradeoff it introduces.

## Role of Forma and AI

| Component | Intended responsibility |
| --- | --- |
| Globe interface | Location discovery and navigation into project spaces |
| Research workflow | Gather sources, extract relevant conditions, identify uncertainty |
| AI design assistance | Translate evidence and user constraints into proposed requirements and revisions |
| Forma | Represent and edit physical assets, layouts, assemblies, and supported system behavior |
| Evaluation calculations | Compute transparent water and cost estimates using stated inputs and assumptions |

Use Forma as the physical design foundation. Integrate with its existing capabilities rather than introduce competing scene or execution state in this project. Specific APIs and supported simulation capabilities must be verified during implementation.

## Evidence and evaluation principles

- Separate sourced facts, user inputs, assumptions, and calculated outputs.
- Keep units, dates, locations, and calculation assumptions visible.
- Treat missing information as unknown rather than silently inventing values.
- Distinguish a 3D visualization from a physical simulation and an engineering estimate.
- Claim wind, thermal, hydraulic, or crop simulation only where an appropriate model is actually implemented and checked.
- Do not infer plot-level soil safety or water quality from regional web research.
- Evaluate maintenance and resource requirements alongside construction cost.
- Do not present an estimated growing area as a proven yield or number of people fed.

## Beyond the first case study

The same workflow can support other locations with different combinations of heat, drought, soil degradation, contamination, or seasonal extremes. Each location should lead to its own evidence and requirements, with designs adapted accordingly.

Future spaces could include community gardens, nurseries, food-storage facilities, or small production sites. Their value should come from addressing a specific local need with a system people can build, operate, and maintain.

## Sources

1. World Food Programme, [Dune-fixing in Madagascar: A line in the sand for extreme weather](https://www.wfp.org/stories/dune-fixing-madagascar-line-sand-extreme-weather), 17 December 2021. Local context for Faux Cap and dune stabilization; historical evidence, not current site measurements.
2. Food and Agriculture Organization, [Acting early to ensure food security for farmers in southern Madagascar](https://www.fao.org/newsroom/story/Acting-early-to-ensure-food-security-for-farmers-in-southern-Madagascar/), 26 April 2019. Regional context for drought, wind, silting, and agricultural adaptation.

Sources establish the initial case-study context. Site design will require additional current environmental data and explicit assumptions.
