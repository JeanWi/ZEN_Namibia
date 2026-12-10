## Setup
- Use zen-creator 2.1.0 or newer: `pip install --upgrade zen-creator`

## Current scope
Details and sources: `data/raw_data/README.md`.

- **Model:** hourly, cost-driven; 2023 (calibrated fleet, no new capacity) and 2030 (investment allowed), 8% discount rate.
- **Investment (2030):** PV, onshore wind, engines, biomass, batteries; capex from NamPower projects (`03-technology/expansion/`); committed projects (Anixas II, Rosh Pinah PV, Omburu BESS, Otjikoto biomass, Diaz wind, ...) fixed; coal, hydro, Anixas I and lines not expandable.
- **Green hydrogen (2030):** Hyphen Phase 1, 175 kt H2/yr (666 MW flat) from 2028; grid-connected electrolysers (69%, $1,350/kW) and compressed storage ($700/kg) sized by the model (`03-technology/hydrogen/`).
- **Wind:** Renewables.ninja profile scaled to a 34.8% capacity factor (NamPower Rosh Pinah P50).
- **Demand growth:** later years scale 2023 demand: NamPower actuals to 2025, then NIRP 2.7%/yr (4,938 GWh in 2030, 6,445 GWh in 2040). Set `optimized_years` / `interval_between_years` to use it.
- **Nodes:** Namibia (demand and plants); South Africa, Zambia, Zimbabwe (trade only).
- **Lines:** South Africa 575 MW, Zambia 300 MW, Kariba (Zambia–Zimbabwe) 428 MW.
- **Imports:** South Africa at the SAPP time-of-use price (monthly off-peak/standard/peak, Eskom hours, €20–229/MWh); ZESCO (180 MW) and ZPC (80 MW) contracts at €95/MWh.
- **Exports:** via South Africa only, hourly SAPP price capped at €95/MWh; after 2023 capped at 539 GWh/yr (NamPower 2025 exports).
- **Costs:** coal, estimated HFO price, NIRP and IRENA O&M, in 2023 euros.

## Current results
2023 + 2030 with hydrogen: objective €1.70 bn (results in `outputs_dispatch_2023/`). 2030: PV 3,658 MW, wind 366 MW, electrolyser 1,958 MW, hydrogen storage 7,389 MWh; imports 2,558 GWh, of which ~2,281 GWh while electrolysers run (no-imports-for-hydrogen rule not yet enforced); exports 539 GWh (at cap). Table below is the earlier 2023-only run (objective €197.88M).

| Item | Model (GWh) | NamPower (GWh) |
|---|---|---|
| Van Eck | 55.9 | 44.3 |
| Anixas I | 0 | 5–6 |
| Imports SA / Zambia / Zimbabwe | 1,578 / 459 / 143 | 676 / 1,478 / 330 |
| Exports | 11.6 | 198 |
| Ruacana hydro | 1,323 | 1,323 |
| PV / wind | 480.1 / 27.9 | not reported |

## Next steps
1. **Anixas I:** never runs (€400/MWh vs SAPP peak ≤ €229/MWh); it runs in real shortages, which the model lacks (SA imports unlimited up to the line). Also confirm SAPP's time-of-use hours (Eskom's assumed).
2. **Exports:** model exports only domestic surplus (11.6 GWh). NamPower's 198 GWh (FY2022/23) is mostly contract imports it could not use, resold to SAPP, which the model does not represent. For future years: revisit the €95/MWh export price cap and SAPP export limits.
3. **Zambia link:** 300 MW confirmed (IAR 2023 p. 22). The ZLI carried 1,396 GWh in FY2022/23, but the model routes only 603 GWh via Zambia (contracts at €95/MWh lose to off-peak SAPP via South Africa).
4. **Costs:** actual HFO price; check NIRP O&M; ZESCO and ZPC contract prices; IPP contract prices for PV and wind.
5. **Demand growth:** check 2.7% in the NIRP 2022 itself (Ch. 3, App. A2).
6. **Hydrogen:** rerun and read results; check the no-imports-for-hydrogen rule (compare 2030 imports with a run without hydrogen, add an import cap if they rise); verify the 69% electrolyser efficiency (IEA); add ammonia synthesis and desalination electricity; existing PV/wind are charged capex in 2023 (+€15.5M).
7. **Later:** line losses; Angola and Botswana links.


## Jans comments

### Structural comments


### Model comments
- Anixas I and new engine have a (too) large variable O&M, excluding fuel
- NAM_COAST and NAM_WALVIS has super small wind capacity factors (average 8%), this looks too small.
- For battery systems, I would suggest to split capex into an energy component and a power component.
- I would reconsider the imports from Zambia, Zimbabwe and SA: Either just allow for electricity imports at NAM_SOUTH and NAM_NORTH (easy fix), or model ZMB, ZWE and ZAF direclty with the respective fleet (this would be more difficult to implement, and might not be in the scope of your thesis). Having both ZMB and ZWE is redundant.
- As far as I see it, electricity lines cannot be expanded in the future, this should be fixed.
- The demand increase from constant access to universal access looks super small (1.559 vs. 1.51), is this correct?

### Scneario comments

- **Modelling electricity access and demand growth:** I suggest four scenarios to model electricity access and demand growth (you can organize them in a 2x2 matrix):
  - **Scenario 1:** Constant access to electricity (no new connections) and constant demand per capita
  - **Scenario 2:** Constant access to electricity (no new connections) and increasing demand per capita
  - **Scenario 3:** Increasing access to electricity (new connections) and constant demand per capita
  - **Scenario 4:** Increasing access to electricity (new connections) and increasing demand per capita
- Also make sure that you increase the demand at the right node (e.g. weighting by population).
- As far as I see it, the each household added to the grid adds 600 kWh. I would suggest to increase this value to todays average per capita.
- You can postprocess the cost per additional connection and add it to the total costs
- 
- **Hydrogen scenarios**
  - I suggest to significantly reduce the demand for hydrogen for now. Sorry to the people who are planning to produce that much, but these values are super unrealistic in my opinion. 
  - Have a scenario with a H2 demand e.g. in the range of 10-25% of electricity demand.
  - If time permits, we can then check the supply curve of hydrogen in the system (e.g. running the model for different hydrogen export prices without a fixed demand).
  - Keep the island mode and the grid connected mode.