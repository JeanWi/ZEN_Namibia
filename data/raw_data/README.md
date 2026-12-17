# Namibia energy model data

Raw data and assumptions of ZEN Namibia.

## Input files

The folders follow ZEN-europe: `<category>/<source>/`. Each source has its own
dataset class in `zen_namibia/datasets/datasets/`; dataset collections combine
them. All own modelling assumptions are in
`05-assumptions/zen_namibia_assumptions.csv`.

| Folder | Files | Content |
| --- | --- | --- |
| `01-energy_system/manual_nodes/` | `nodes.csv` | model nodes: four Namibian regions (North, Central, Coast, South), two coastal hydrogen sites (`NAM_HYPHEN`, Hyphen's site near Lüderitz; `NAM_WALVIS`, Walvis Bay); role (domestic, hydrogen export), trade (where imports arrive: SAPP market at `NAM_SOUTH`, contracts at `NAM_NORTH`), the node whose wind and solar profiles a node without plants borrows (`profiles_from`), the ERA5 site whose wind a grid region without a wind plant uses (`wind_from`), coordinates of a main town |
| | `plant_locations.csv` | node of NamPower's existing plants (Van Eck, Anixas I, Ruacana, Omburu PV) and of the Rosh Pinah wind reference site |
| `02-carrier/mission_300/` | `national_energy_compact.csv` | electricity access 59.5% of households in 2023 (46.9% grid, 12.6% off-grid), 70% target for 2030, universal access by 2040 (Mission 300 national energy compact, 2025) |
| `02-carrier/un_wpp/` | `population_namibia_2024.csv` | Namibia's population 2020–2050, UN World Population Prospects 2024 (medium variant); households grow with it |
| `02-carrier/nampower/` | `demand.csv` | annual energy use, average and peak demand, sales (energy use / sales grosses household sales up for network losses) |
| | `imports_exports.csv` | observed annual imports by origin and exports (GWh), and imports over the Zambezi Link Interconnector (`imports_zli_gwh`, FY2022/23 only: 1,396.2 GWh, NamPower IAR 2023 p. 84), retained for comparison |
| | `prices.csv` | NamPower average import price and Van Eck coal price (FY2022/23) |
| `02-carrier/ecb/` | `distribution_sales_2022.csv` | ECB Statistical Bulletin 2022: end-user sales per distribution licensee (GWh), with the node of its supply area |
| `02-carrier/ecb/` | `domestic_consumption.csv` | ECB Statistical Bulletin 2022, Tables 6 and 3: household (domestic) electricity use (MWh) and domestic customers, 2011-2022; the latest year sets the use of today's grid households |
| `02-carrier/manual_large_customers/` | `large_customers.csv` | electricity use of the largest customers (mines, desalination), with node, start and end year and source per row |
| `02-carrier/manual_import_contracts/` | `import_contracts.csv` | NamPower's import contracts (ZESCO 180 MW, ZPC 80 MW, Eskom 100 MW firm + 300 MW non-firm, Angola 300 MW from 2029; press reports), with the line each uses (`line_utility`) with 2023 imports and sources |
| `02-carrier/manual_gdp/` | `real_gdp_growth.csv` | Namibia real GDP growth 2019–2026 (NSA, World Bank, IMF); 3%/yr after (assumption) |
| `02-carrier/sapp/` | `dam_prices_2023.csv` | SAPP day-ahead market prices 2023 (USc/kWh): monthly average and monthly off-peak, standard and peak averages |
| `02-carrier/insee/` | `hfo_prices.csv` | HFO NW Europe 380 cst FOB market price, 2020 and 2023 (EUR/t) |
| `02-carrier/namibia_hydrogen_strategy/` | `production_targets.csv` | hydrogen production targets of Namibia's Green Hydrogen and Derivatives Strategy (2022): 1–2 Mt/yr by 2030, 5–7 Mt/yr by 2040, 10–15 Mt/yr by 2050 (context only, not used) |
| `02-carrier/nirp/` | `demand_growth.csv` | NIRP 2022 average annual demand growth 2021–2040 (2.7%); comparison only |
| `02-carrier/pypsa/` | `hourly_demand_2023.csv` | hourly 2023 demand shape |
| `03-technology/nampower/` | `capacities.csv` | installed plant capacities per year (MW) |
| | `plant_performance.csv` | Rosh Pinah wind P50 capacity factor (34.8%), Ruacana generation FY2022/23 (1,323 GWh) |
| `03-technology/nampower_projects/` | `investment_costs.csv` | capex of NamPower's recent projects (N$/kW, N$/kWh) and design lifetimes |
| | `committed_projects.csv` | projects commissioned after 2023 or under construction |
| `03-technology/nampower_otjikoto/` | `fact_sheet.csv` | Otjikoto biomass plant efficiency, wood-chip energy content and price |
| `03-technology/nirp/` | `nirp_2022.csv` | NIRP 2022: Van Eck and Anixas heat rates, Anixas net capacity, Van Eck/Anixas/Ruacana O&M, 2020 delivered HFO price |
| `03-technology/irena/` | `renewable_power_generation_costs_2023.csv` | utility PV fixed O&M (IRENA 2024) |
| | `planning_and_prospects_africa_2021.csv` | onshore wind fixed O&M (IRENA 2021); no longer used, replaced by `eu_reference_2020/` |
| `03-technology/eu_reference_2020/` | `wind_onshore_fixed_om.csv` | onshore wind fixed O&M, high resource area: 22, 21, 20, 20 EUR/kW/year in 2020, 2030, 2040, 2050 (EU Reference Scenario 2020 technology assumptions) |
| `03-technology/iea/` | `global_hydrogen_review_2024.csv` | 2030 electrolyser capex |
| `03-technology/iea/` | `weo_2024_cost_projections.csv` | IEA World Energy Outlook 2024 (Annex B, Stated Policies, USD 2023) capital cost projections: solar PV and onshore wind (Table B.4a: US, EU, China, India; 2023, 2030, 2050), electrolysers (Table B.5, upper range = outside China) and utility-scale batteries (Table B.5); 2023, 2030, 2035, 2050 |
| | `future_of_hydrogen_2019.csv` | electrolyser efficiency and fixed O&M share |
| `03-technology/us_doe/` | `hydrogen_storage_targets.csv` | compressed hydrogen tank capex target |
| `03-technology/rozzi_2024/` | `compressor_costs.csv` | hydrogen compressor capex |
| `03-technology/renewables_ninja/` | `pv_<site>.csv`, `wind_<site>.csv` | Renewables.ninja (MERRA-2) hourly 2023 output of each wind and solar site; only the plant settings in the file headers are used (site, tracking, tilt, orientation, system loss, turbine, hub height) |
| `03-technology/era5/` | `pv_<site>.csv`, `wind_<site>.csv`, `site_<node>.csv`, `weather_ruacana_2023.csv` | ERA5 hourly weather of the 2023 reference year at the same sites, the two hydrogen sites, the North and Central nodes (wind) and near Ruacana (Open-Meteo Historical Weather API, CC BY 4.0): irradiance and temperature, wind at 10 and 100 m, precipitation |
| `03-technology/era5_historical/` | `cells/<lat>_<lon>.csv.gz`, `sites.csv` | the same ERA5 weather for 2014–2022 (Ruacana from July 2013), one file per ERA5 grid cell, and the grid cell of each site; used with 2023 for the long-term mean of the future years |
| `03-technology/cmip6/` | `annual_means.csv` | annual means of daily CMIP6 HighResMIP data of six climate models (Open-Meteo Climate API, CC BY 4.0) for 2014–2023 and 2028–2042: shortwave radiation at the four regions and Lüderitz, 10 m wind speed at Walvis Bay and Lüderitz, precipitation near Ruacana |
| `03-technology/era5_wind/` | `power_curves.csv` | Vestas V112-3.3 MW, Vestas V100-1.8 MW and Windmaster WM28-300 power curves from the Renewables.ninja VWF model |
| | `weather_ruacana_2023.csv` | hourly 2023 weather near Ruacana, for hydro availability |
| `03-technology/manual_transmission/` | `corridors.csv` | NamPower lines between the Namibian nodes: voltage, circuits, commissioning year (Auas-Gerus 2024, second Auas-Kokerboom 2028), source per line |
| `03-technology/manual_planned_projects/` | `planned_projects.csv` | planned, not committed projects (TeraSun Arandis 81 MW PV; Hyphen, Zhero and HopHydro hydrogen renewables): not forced, but must lie where the model can build their technology |
| `03-technology/manual_baynes/` | `baynes_project.csv` | Baynes hydropower project (Namibia–Angola, Kunene): 881 MW, 1,610 GWh/yr, USD 1.512 bn, 50:50 share, commissioning 2032 (AU-PIDA prospectus 2025, NamPower, Global Energy Monitor) |
| `03-technology/dea/` | `technology_data_transport.csv` | Danish Energy Agency overhead AC line capex (€750/MW/km), fixed O&M (1.5%/yr) and lifetime (40 years), via PyPSA technology-data |
| `03-technology/manual_interconnectors/` | `planned_interconnectors.csv` | interconnectors not in the SAPP table, from their first year in service: Angola (ANNA) 300 MW from 2029 (press reports) |
| `03-technology/sapp/` | `interconnectors.csv` | SAPP transfer limits of the cross-border lines (MW), summed per Namibian node as import limits (Zambia–Zimbabwe Kariba listed, not used); the Botswana distribution links have `in_model` = no |
| `03-technology/manual_renewable_plants/` | `renewable_plants.csv` | active 2023 wind and solar roster, capacities, profiles, and project categories |
| `04-monetary/bank_of_namibia/` | `bank_of_namibia.csv` | N$/EUR 2020 and 2023, all-items CPI 2020 and 2023 |
| `04-monetary/ecb/` | `usd_per_eur_annual.csv`, `usd_per_eur_monthly.csv` | ECB USD/EUR reference rates: 2020 and 2023 averages, 2023 monthly |
| `05-assumptions/` | `zen_namibia_assumptions.csv` | all own modelling assumptions, each with a reason: discount rate, value of lost load, O&M shares, lifetimes, the 2023 fleet in service until 2050, battery and hydrogen storage efficiency, HFO and hydrogen energy content, hydro smoothing, line capacity per voltage, wheeling cost, NamPower Distribution's Central share, 2040 access targets of the 80% and 90% scenarios, households in 2023 (census), use and grid share of new connections, growth of use per household |

## Scenarios

Twelve named scenarios are run (`SELECTED` in `zen_namibia/scenarios.py`); the
unnamed base model (universal access, rising use, no hydrogen) is not run
(`run_default_scenario: false`). Demand is a 2 x 2 of access and use per
household, without hydrogen; hydrogen is added to universal access with rising use.

| Scenario | Access | Use | Hydrogen |
| --- | --- | --- | --- |
| `constant_access_rate_constant_use_no_hydrogen` | `const` | `const` | `none` |
| `constant_access_rate_rising_use_no_hydrogen` | `const` | `rising` | `none` |
| `universal_access_2040_constant_use_no_hydrogen` | `100` | `const` | `none` |
| `universal_access_2040_rising_use_no_hydrogen` | `100` | `rising` | `none` |
| `universal_access_2040_rising_use_hydrogen_10pct_island` | `100` | `rising` | 10%, island |
| `universal_access_2040_rising_use_hydrogen_10pct_grid` | `100` | `rising` | 10%, grid |
| `universal_access_2040_rising_use_hydrogen_25pct_island` | `100` | `rising` | 25%, island |
| `universal_access_2040_rising_use_hydrogen_25pct_grid` | `100` | `rising` | 25%, grid |
| `universal_access_2040_rising_use_hydrogen_export_{3,4,5,6}eur` | `100` | `rising` | export at €3–6/kg, island |

- **Access** `const`: the 2023 access rate (59.5%) is held as households grow;
  `100`: 70% in 2030 (Mission 300 compact), universal in 2040. (`80` and `90`
  remain defined but are not run.) The earlier no-new-connections runs are
  archived in `ZEN_Namibia_reconciled/outputs/scenarios_no_new_connections`.
- **Use** per grid household: `const` stays at today's; `rising` +1%/yr.
- **Hydrogen:** energy (LHV) of 10% or 25% of the year's national electricity
  demand, made at the coastal sites (Lüderitz, Walvis Bay); electrolysers and
  hydrogen storage only there. **island:** wind, solar and batteries built at
  the sites, no line to the grid. **grid:** plus an unlimited, free line from
  each site to its grid node (Lüderitz–South, Walvis Bay–Coast; connection
  cost not modelled). In all hydrogen runs biomass is limited to the committed
  Otjikoto plant, so biomass does not supply hydrogen. The extra cost over
  `universal_access_2040_rising_use_no_hydrogen` is the cost of hydrogen.
- **Export** (island, no demand): hydrogen sells at the sites at €3, 4, 5 or
  6/kg (€30/MWh LHV per €/kg), up to the 25% case's flat output (150 MW, 39 kt
  in 2030; 201 MW, 53 kt in 2040; assumption, since site wind and solar are
  unlimited). The model chooses how much to produce: a supply curve.

Demand is split into non-household and household demand
(`ElectricityDemand`, `ElectricityAccess`):

- Non-household (mines, industry, commerce; about 73% in 2025): NamPower's
  reported energy minus household demand to 2025; after 2025 the large
  customers by their start and end years (`large_customers.csv`) and the rest
  +2.7%/yr (NIRP 2022). The 2023–2025 trend (3.8%/yr) was not used: two years,
  mostly one new mine.
- Existing grid households: 46.9% of the 756,339 census households (2023),
  using the ECB 2022 household sales (976 GWh, about 2,750 kWh each), +1%/yr
  per household. ECB use per domestic customer fell 1.4%/yr in 2011–2022, as
  new customers are small users.
- New connections: households (growing with the UN WPP population) x access,
  minus those with access in 2023. 80% are on the grid (the Geospatial
  Least-Cost Electrification Plan's split, as reported), 20% off-grid and add
  no grid demand. A new grid home ramps up over five years to today's
  average use per grid household (2,751 kWh/yr, ECB household sales 2022).
- Household sales are grossed up for network losses by NamPower's 2023
  energy use / sales (1.149).

| 2040 demand (GWh) | Households | Total |
| --- | --- | --- |
| constant access rate, constant use | 1,462 | 5,754 |
| constant access rate, rising use | 1,731 | 6,023 |
| universal access, constant use | 2,321 | 6,613 |
| universal access, rising use | 2,749 | 7,041 |

Universal access connects about 561,000 households by 2040, between the
electrification plan's 432,000 and the 600,000 of NDP6 (200,000 by 2030) plus
the 2040 programme. Connection costs (grid and off-grid) are not included.

| Hydrogen (universal access, rising use) | 2030 | 2040 |
| --- | --- | --- |
| 10% of electricity demand | 16 kt | 25 kt |
| 25% of electricity demand | 40 kt | 62 kt |

Hydrogen is a flat demand (33.33 kWh/kg) at two
coastal sites, `NAM_HYPHEN` near Lüderitz and `NAM_WALVIS` at Walvis Bay,
half at each. A virtual hydrogen link with no limit and a negligible cost (`hydrogen_link`)
joins the two, so the model chooses where to
produce; the cost of shipping or piping hydrogen between the ports is not
modelled. Islanded, the sites have no line to the grid and no imports, so they
are supplied only by wind, solar, batteries, electrolysers and hydrogen storage
built there, all sized freely by the model (no project is forced); grid-connected,
they can also draw from (and feed) the grid. They have
no plants of their own: `NAM_HYPHEN` uses the South's solar profile,
`NAM_WALVIS` the Coast's. Their wind comes from hourly ERA5 wind speed
at 100 m at each site (`era5/site_<node>.csv`), converted with the Vestas V112-3.3 MW
power curve of the Renewables.ninja model and that model's farm smoothing
(Gaussian, standard deviation 0.6 + 0.2·v m/s). This gives annual capacity
factors in 2023 of 41.1% at Lüderitz (7.5 m/s mean) and 23.1% at Walvis Bay
(5.4 m/s). No bias correction is applied; ERA5's grid is about 30 km, so
local speed-ups along the coast are not captured. New wind at `NAM_COAST` uses the Walvis Bay profile too: its only plant,
Miles 7, is a 300 kW small turbine (about 6%). North and Central have no wind plant; their wind uses ERA5 at
the node coordinates (Oshakati 21%, Windhoek 15%, 2030) with the same turbine.
There is no limit on land.

## How the model is set up

The demand profile has 8,760 hourly values. The two missing year-end values were filled, then the profile was scaled to NamPower's 2023 figures: 4,055 GWh and a 632 MW peak. Each later year multiplies the whole profile by its annual energy relative to 2023, so energy and peak grow together: NamPower's reported energy up to 2025 (`demand.csv`), then non-household demand grows at its 2023–2025 trend (4.0% per year). This gives 5,096 GWh in 2030 and 7,144 GWh in 2040 at constant access, above the draft NIRP 2022 forecast (2.7% per year: 4,989 and 6,511 GWh; `nirp/demand_growth.csv`, kept for comparison). A bottom-up projection is also kept for comparison only: general demand grows with real GDP (elasticity 0.45, 2019–2025; `gdp/real_gdp_growth.csv`), large customers start and stop in their listed years (`large_customers.csv`), and households follow access; it gives 4,794 GWh in 2030 and 5,055 GWh in 2040 (1.0% per year). Green hydrogen is a separate carrier, not part of this demand.

The model uses the supplied 2023 roster: 347 MW hydro, 120 MW coal nameplate (96 MW available at Van Eck), 22.5 MW installed Anixas I (21.5 MW net output limit), 6.22 MW wind, and 193.339 MW solar including NamPower's 20 MW Omburu plant. The 23 rows in `renewable_plants.csv` are the active 2023 roster; project categories are retained where supplied. Solar plants outside that roster remain in `renewable_plants_future_expansion.csv` and are not included in the model. Wind and solar availability changes hourly. Each plant's output is computed from ERA5 2023 weather at the plant (`era5/`) with the plant's settings from its Renewables.ninja file, and combined per node weighted by plant capacity. Solar: sun position, single-axis tracking or fixed tilt (Renewables.ninja convention: azimuth 180 faces the equator), Hay–Davies transposition of ERA5 direct and diffuse irradiance, albedo 0.2, NOCT cell temperature, -0.4%/K and the plant's system loss. Wind: ERA5 wind at 10 and 100 m extrapolated to hub height with the hourly shear exponent, through the turbine's power curve with the Renewables.ninja farm smoothing. The ERA5 solar output is on average 5.5% above the Renewables.ninja (MERRA-2) profiles, with the same hourly shape (correlation 0.95–0.99); no measured plant output is available to say which is closer. The capacity factors in the roster are the means of the Renewables.ninja profiles, not measurements.

The model has six nodes (`nodes.csv`): Namibia in four regions (`NAM_NORTH`, `NAM_CENTRAL`, `NAM_COAST`, `NAM_SOUTH`) and two coastal hydrogen sites (`NAM_HYPHEN` near Lüderitz, `NAM_WALVIS` at Walvis Bay); there are no neighbour nodes. The four regions hold all electricity demand and existing plants. Each year's national demand is split per region: large customers at their region (`large_customers.csv`, with start and end years: Tumas, Etango and a second desalination plant at the Coast from 2028–2030; Otjikoto in the North ends 2032, Rossing at the Coast 2036), new household connections by `new_connection_share_*` (70% North, 20% Central, 5% Coast, 5% South; assumption), and the rest by ECB Statistical Bulletin 2022 end-user sales per distributor (NamPower Distribution's 191 GWh split equally between Central and South by assumption). Shares North/Central/Coast/South: 29.0/34.5/27.4/9.1% in 2023, 27.7/32.3/31.5/8.5% in 2030, 28.6/34.6/27.8/9.1% in 2040 (constant access). Every region has the same hourly shape, because no regional load shapes are published, and losses and customers without published use follow the distributor split, so the South share is probably a lower bound. NamPower's corridors between the regions (`manual_transmission/corridors.csv`) are North–Coast (Ruacana–Omburu 330 kV, Gerus–Omburu 220 kV: 490 MW), Central–Coast (three 220 kV lines from Van Eck: 390 MW), Central–South (Auas–Kokerboom 400 kV and Auas–Hardap 2 x 220 kV: 810 MW; a second Auas–Kokerboom 400 kV from 2028: 1,360 MW) and North–Central (Auas–Gerus 400 kV, in service from April 2024: 550 MW). NamPower does not publish transfer limits, so each circuit carries its surge impedance loading (400 kV 550 MW, 330 kV 360 MW, 220 kV 130 MW; assumptions file). The two 132 kV lines to Lüderitz lie inside the South node and are not modelled. From 2030 every corridor can be expanded in either direction at the Danish Energy Agency's overhead AC line cost (€750/MW/km, 2025 euros; 1.5%/yr fixed O&M; 40 years; `dea/technology_data_transport.csv`) over the great-circle distance between the node coordinates x 1.25 (PyPSA-Eur's length factor). Each direction is built and paid for separately, so a line used both ways is counted twice (an upper bound). The hydrogen sites are nodes of their own (`NAM_HYPHEN`, `NAM_WALVIS`) with no line to the grid when islanded and a free line to their grid node when grid-connected (see Scenarios). Electricity is imported where the interconnectors land, without neighbour nodes (Jan's simplification): at `NAM_SOUTH` (Kokerboom) from South Africa, up to the SAPP applicable transfer limit of 575 MW (Aggeneis–Kokerboom 220 kV, 195 MW, plus Aries–Kokerboom 400 kV, 380 MW), and at `NAM_NORTH` (Gerus) from Zambia, up to 260 MW: the ZESCO (180 MW) and ZPC (80 MW, Zimbabwe, reaching Namibia through Zambia) contracts, within the 300 MW Zambezi Link Interconnector (Caprivi Link HVDC; NamPower IAR 2023 p. 22; SAPP gives 180 MW). Zambia and Zimbabwe are therefore one import point. Exports leave only at `NAM_SOUTH` (NamPower's exports are SAPP sales), up to 575 MW. The ZLI carried 1,396 GWh in FY2022/23, less than the ZESCO (1,478 GWh) and ZPC (330 GWh) deliveries combined, so about 412 GWh of contract energy most likely came through South Africa. Angola is added from 2029 over the planned 166 km 400 kV Kunene–Cahama (ANNA) link, commissioning 2029: 300 MW of firm power at `NAM_NORTH` (The Namibian, April 2026; other reports give up to 500 MW), priced like the other North contracts because no price is published. Botswana is not modeled: only small distribution-level links (BPC 0.4 GWh in 2023). Line losses are not modeled; a negligible €0.01/MWh wheeling cost only stops the solver from routing power in loops. Imports at `NAM_SOUTH` (SAPP market and Eskom) cost the 2023 SAPP day-ahead market price by time of use. Hourly SAPP prices are not public (only to SAPP members or by paid subscription), so each hour gets its month's average off-peak, standard or peak price from the SAPP monthly reports, from €20.30/MWh (June off-peak) to €228.53/MWh (November peak); USc/kWh is converted with the ECB monthly USD/EUR rate. January's peak price (9.6 USc/kWh) is quoted in the February report. SAPP does not define the time-of-use hours, so Eskom's Megaflex periods in force in 2023 are assumed: on weekdays, peak 07–10 and 18–20 and standard 06–07, 10–18 and 20–22 from September to May, and peak 06–09 and 17–19 and standard 09–17 and 19–22 from June to August; on Saturdays, standard 07–12 and 18–20; all other hours, Sundays and public holidays (treated as normal days) are off-peak. With these hours the monthly means fall within 3% of SAPP's published monthly average prices (yearly mean €86.56/MWh vs €86.16/MWh). The May and June reports note evening peaks of 16 and 14.2 USc/kWh, above the monthly peak average; these are not modeled. Imports at `NAM_NORTH` (ZESCO and ZPC contracts) cost NamPower's average import price (N$1,895/MWh, €94.97/MWh), because per-contract prices are not published. Exports earn the hourly SAPP price, capped at that contract import price: ZEN-garden has no standard constraint limiting exports to Namibia's own surplus, and the cap stops the model from buying contract power and reselling it into SAPP in hours when the market price is higher. The average export price in `prices.csv` (N$859.25/MWh) is kept for comparison only. The model therefore exports only Namibia's own surplus (11.6 GWh in 2023, from Ruacana and solar at midday in the wet months). NamPower's reported exports (198 GWh in FY2022/23, 540 GWh in FY2023/24) are mostly contract imports it could not use, which it sold "on a portfolio basis" because of lower than expected demand (NamPower Integrated Annual Report 2023, p. 142); this resale, driven by minimum volumes in the ZESCO contracts that are not published, is not modeled. The contract sizes are in `import_contracts.csv`: ZESCO 180 MW firm (100 MW from 2020 plus 80 MW from 2022) and ZPC 80 MW (15-year PPA from 2015). Eskom's 100 MW firm plus 300 MW non-firm contract is not capped separately, because Eskom and SAPP market trade share `NAM_SOUTH`, limited by the 575 MW SAPP transfer limit. Contracts are dispatchable within these caps at a flat price, with no take-or-pay volumes, so they are used only when SAPP is dearer. In 2023 ZESCO actually ran at 94% of its contract and ZPC at 47%. Contract sizes come from press reports (Lusaka Times and The Brief 2023; NewsDay 2014; Republikein 2024); contract prices are not published.

Hydro availability follows a seasonal profile based on ERA5 precipitation near Ruacana (`era5/weather_ruacana_2023.csv`). The weather point does not measure river flow. The profile is calibrated to a 1,323 GWh annual upper limit from NamPower's fiscal-year 2023 report, so treat it as an assumption for calendar 2023, not measured monthly generation. In 2030 and 2040 the shape follows the 2014–2023 mean rainfall and the energy the CMIP6 rainfall change (1,408 GWh in 2030, 1,228 GWh in 2040). Local long-term rainfall is not used for the energy: 2022/23 was dry near Ruacana (0.64 × the mean), yet Ruacana had a normal year, as the Kunene's water comes from Angola.

### Future weather (2030 and 2040)

2023 stays the reference year. For 2030 and 2040 each site keeps its 2023 hourly pattern, with irradiance or wind speed scaled so that its output equals the 2014–2023 ERA5 mean (`era5_historical/`) times the CMIP6 HighResMIP change for that decade (`cmip6/`, multi-model mean). The South's wind keeps its 34.8% P50 times the CMIP6 change. The effects are small: 2023 solar output was −0.5% to +1.6% off the 10-year mean and coastal wind 1–5% below it, and the CMIP6 changes are under 1% for sunlight and wind.

Capex of solar PV, onshore wind, batteries and electrolysers falls after 2030 with the IEA's projections (`weo_2024_cost_projections.csv`): each cost as sourced applies up to 2030, and 2040 is scaled by the IEA's change from 2030 to 2040 (linear between the table's years, mean over its regions): solar PV x0.844, onshore wind x0.921, electrolysers x0.851, batteries x0.838. The IEA has no projection for Africa, so the mean over the US, EU, China and India is used for PV and wind. Hydrogen tanks and compressors, other plants and all fixed O&M keep their costs. Batteries (1–8 h) split Omburu's cost 53.5% power, 46.5% energy, the Danish Energy Agency's ratio (assumptions).

Renewable plants have fixed O&M only; their variable O&M is taken as zero. Onshore wind uses the EU Reference Scenario 2020 value for a high resource area (21 EUR/kW/year in 2030, 20 in 2040, linear between the published years, not CPI-scaled). IRENA's 2021 Africa planning value (USD 68/kW/year, about 4.5% of capex per year) was used before; it made wind at Lüderitz cost about 54 EUR/MWh against 42 now. The European value was chosen because IRENA's 2023 report could not be downloaded; it is a European figure and may be low for Namibia. Ruacana uses the NIRP 2022 Table 5 fixed cost of N$1,020/kW-year (2020–2021 data), scaled to 2023 with CPI: N$1,213,698/MW-year, €60,827/MW-year. As a cross-check, N$1,020/kW-year is about US$62.1/kW-year at the 2020 rate of 16.43 N$/USD, close to IRENA's Africa planning value for large hydropower (>100 MW) of US$65/kW-year; both are about 3% a year of IRENA's US$2,167/kW installed cost. PV and onshore wind fixed O&M are technology costs in USD and are not scaled with Namibian CPI, because they have fallen over time (IRENA: utility PV O&M median −5% in 2023; onshore wind full-service contract prices −74% from 2010 to 2023). PV uses IRENA's *Renewable Power Generation Costs in 2023* average all-in O&M cost for utility-scale PV of US$6.2/kW-year (global survey, 2023 USD). Onshore wind uses IRENA's *Planning and Prospects for Renewable Power: Africa* (2021) value of US$68/kW-year (2020 USD, as used in the TMP (2023) least-cost study for Namibia), unscaled as a 2023 value; it lies within IRENA's 2023 country range of US$20/kW-year (Brazil) to US$100/kW-year (Japan), with Germany at US$53.1/kW-year, and the 2023 report has no African value. Both are converted at the ECB 2023 average of 1.0813 USD/EUR: €5,734/MW-year (PV) and €62,889/MW-year (wind). Fixed O&M does not change dispatch, because the fleet is fixed; it adds about €22.6M a year to total cost. Most PV and wind plants are IPPs, so NamPower actually pays them a contract price per kWh, which is not public; the IRENA O&M values are a technology benchmark, not that payment.

## Important limitations

Van Eck is modeled with 120 MW nameplate and 96 MW available capacity. Its annual generation is not capped at the 44.3 GWh reported for FY2023/24 because that is not a calendar-2023 value. The 2023 baseline uses NamPower's FY2022/23 coal price of N$2,227/t; the FY2023/24 value of N$2,246/t is retained in `prices.csv` for comparison and is not used for calendar 2023. Fuel and O&M are separate: coal consumption is represented by the 15.81 GJ/MWh heat rate (equivalent to about 0.58 t/MWh), while Van Eck variable and fixed O&M use the NIRP 2022 values, based on 2020–2021 data, of N$1.445/kWh (N$1,445/MWh) and N$1,692/kW-year (N$1,692,000/MW-year). The model scales these and the Anixas O&M values from 2020 to 2023 prices with the Bank of Namibia all-items CPI (167.3/140.6 = 1.1899; Quarterly Bulletin, March 2026, file `march 2026.indb`), giving N$1,719/MWh and N$2,013,312/MW-year for Van Eck, then converts them to euros at the 2023 average rate of 19.9534 N$/EUR, calculated from the twelve monthly period-average exchange rates published by the Bank of Namibia in its December 2024 Quarterly Bulletin, Table IV.J, page 147. At N$2,227/t, fuel is approximately N$1,292/MWh; adding 2023-price variable O&M gives approximately N$3,011/MWh before fixed O&M. Fixed O&M is a fleet-year cost and variable O&M is charged per generated MWh. These NIRP values reflect 2020–2021 data, not calendar 2023, and are not verified actual Van Eck expenditure.

Anixas I is represented separately as an HFO plant: the model retains NamPower's 22.5 MW installed capacity and caps net output at the NIRP's 21.5 MW. Its 8.03 GJ/MWh full-load heat rate is paired with an estimated 2023 delivered HFO price of about N$306.5/GJ. The NIRP 2020 delivered price (N$173.10/GJ) is split into the 2020 NW Europe HFO 380 cst FOB market price (EUR 188.89/t, INSEE series 010751333; N$87.32/GJ at 40.6 GJ/t and the Bank of Namibia 2020 average rate of 18.7695 N$/EUR, the mean of the 12 monthly averages) and a delivery cost of N$85.78/GJ. The 2023 price is the 2023 FOB price (EUR 416.05/t, N$204.47/GJ) plus the delivery cost scaled to 2023 with CPI (N$102.06/GJ). This is an estimate, not NamPower's actual 2023 procurement price. Anixas fixed O&M of N$1,517/kW-year (N$1,805,079/MW-year at 2023 prices) is included. Anixas variable O&M is the NIRP's N$1.55/kWh per unit less the fuel it appears to include (8.03 GJ/MWh × N$173.10/GJ = N$1.39/kWh): N$0.16/kWh, about €9.5/MWh at 2023 prices; new engines use the same. NamPower reports Anixas generation of 6.350 GWh in FY2022/23 and 5.237 GWh in FY2023/24; these fiscal-year totals are comparison points, not calendar-2023 dispatch. Combined fuel subsidies are not used as Anixas fuel costs. The hourly generation mix is a model result, not recorded plant dispatch.

## Sources

Demand, capacities, imports, exports, and Anixas generation are based on the baseline workbook, PyPSA demand data, and NamPower reports and statistics for 2019–2025. Van Eck and Anixas technical and O&M values (based on 2020–2021 data) and the 2020 delivered HFO price are from the [Namibia NIRP Review and Update (2022)](https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf). SAPP market prices are from the monthly [SAPP Market Performance Reports](https://www.sapp.co.zw/market-reports) for January to December 2023, and USD/EUR rates from the ECB euro reference rates (series EXR.M.USD.EUR.SP00.A). Interconnector transfer limits are from the [SAPP Transfer Limits table](https://www.sapp.co.zw/transfer-limits) (undated). Renewable fixed O&M benchmarks are from IRENA, *Planning and Prospects for Renewable Power: Africa* (2021), as tabulated in the [TMP (2023) least-cost study for Namibia](https://www.internationalrivers.org/wp-content/uploads/sites/86/2023/07/TMP-report-Namibia-2023.pdf), Table 2. HFO market prices are from INSEE series 010751333 (heavy fuel oil NW Europe 380 cst FOB). The 2020 and 2023 N$/EUR rates (means of monthly averages) are from the Bank of Namibia (bon.com.na; 2023 from the December 2024 Quarterly Bulletin, Table IV.J, page 147). The CPI used to scale NIRP costs to 2023 is from the Bank of Namibia Quarterly Bulletin, March 2026 (file `march 2026.indb`). Anixas FY2022/23 and FY2023/24 sent-out energy is reported in NamPower's Integrated Annual Report 2024 (the earlier nampower.com.na link to the PDF no longer works). Wind and solar profiles are from Renewables.ninja under the CC BY 4.0 license; files were renamed to `pv_<site>.csv` and `wind_<site>.csv`, retaining their original attribution headers. Hydro weather is from Renewables.ninja. The source PDFs are not stored in this repository.
