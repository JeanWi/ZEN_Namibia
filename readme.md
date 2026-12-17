# ZEN Namibia

ZEN-garden model of the Namibian electricity system, built with zen-creator.
Two runs, both on 1,000 representative hours:

- **planning** (default): 2030 and 2040 with investment, for twelve named
  scenarios: a 2 x 2 of access (constant access rate / universal by 2040) and use
  per household (constant / rising) without hydrogen, and universal access with
  rising use plus hydrogen at 10% or 25% of electricity demand, islanded at the
  coast or grid-connected, or islanded and sold at €3–6/kg
  (`zen_namibia/scenarios.py`; see Scenarios in
  `data/raw_data/README.md`).
- **calibration**: 2023 only, the existing fleet, dispatch only; to compare
  with NamPower's 2023 figures.

All hourly data (demand shape, SAPP prices, weather, wind and solar) and the
existing fleet are for 2023 (`DATA_YEAR` in `zen_namibia/utils.py`); later
years scale the demand. ZEN-garden counts each model year until the next, so
2030 stands for 2030–2039 and 2040 counts once; growth within the decade is
not costed year by year. Solving every year 2023–2040 needs about 20 million
constraints per scenario (Euler, not a 16 GB PC).

Nodes: Namibia in four grid regions (`NAM_NORTH`, `NAM_CENTRAL`, `NAM_COAST`,
`NAM_SOUTH`) joined by NamPower's corridors, two coastal hydrogen sites
(`NAM_HYPHEN` near Lüderitz, `NAM_WALVIS` at Walvis Bay). No neighbour nodes:
imports arrive at `NAM_SOUTH` (South Africa) and `NAM_NORTH` (Zambia, Zimbabwe;
Angola from 2029).

## Setup

- Install conda and create the `ZEN-garden` environment
- Install zen-creator 2.1 or newer and ZEN-garden 3.1 or newer into it
- Install Gurobi (an academic licence is available)

## Workflow

Run from this folder (`ZEN_Namibia/`):

1. `python create_model.py [planning|calibration]` builds the dataset:
   planning into `zen_namibia_dataset_2030_2040/` from
   `data/zen_namibia_config.yaml`, calibration into
   `zen_namibia_dataset_dispatch_2023/` from
   `data/zen_namibia_config_calibration_2023.yaml`.
2. `python run_zen_garden.py [planning|calibration]` solves it into
   `outputs_2030_2040/` or `outputs_dispatch_2023/`.

Configs, dataset and output folders are set in `global_vars.py`.

## Code structure

The code follows the ZEN-europe conventions
([extending guide](https://zen-europe.readthedocs.io/en/latest/files/developer_guide/extending.html)):
raw file → dataset (one source) → dataset collection (combines sources) →
element. Every attribute is set with `set_data(..., source=...)`, so each
element folder of the built dataset has a `sources.md`.

- `data/raw_data/`: raw inputs in `<category>/<source>/` folders; files,
  sources and assumptions are described in `data/raw_data/README.md`.
- `zen_namibia/datasets/datasets/`: one class per source, in
  `energy_system/`, `carrier/`, `technology/`, `financial/` and
  `assumptions/` (all own assumptions, from
  `05-assumptions/zen_namibia_assumptions.csv`).
- `zen_namibia/datasets/dataset_collections/`: combine sources for electricity
  demand, access and trade, regional demand shares, fuel prices, technology
  costs, hydrogen demand and technology costs, the renewable and thermal
  fleets, hydro availability, interconnectors and currency conversion.
- `zen_namibia/elements/`: carriers, technologies and the energy system. Each
  `_set_<attribute>()` only chooses a dataset, collection or assumption.
- `zen_namibia/scenarios.py`: scenario names and the selected runs;
  `zen_namibia/utils.py`: model years and capacity tables.
- `create_model.py` builds the dataset, `run_zen_garden.py` solves it,
  `global_vars.py` holds the shared paths.

## Model in brief

Details and sources are in `data/raw_data/README.md`.

- The 2023 fleet is existing capacity, in service until 2050 (no retirement
  dates are published; entered as built in 2050 minus its lifetime, since
  ZEN-garden drops a plant from a 10-year step it does not last). Van Eck
  retires in the 2030s (licence extended about 10 years in 2021): it runs in
  2030 and is gone, not rebuilt, in 2040. Committed
  projects and new lines are minimum capacities from their first year. Later
  years allow investment.
- Demand: the 2023 hourly profile scaled to each year's total, which is
  non-household demand (NamPower's energy up to 2025; then large customers by
  their start and end years, the rest +2.7%/yr, NIRP 2022) plus household demand of the access scenario (today's grid
  households, plus new connections from the census and the UN population);
  split over the regions each year: large customers (mines, desalination) at
  their region with start and end years, new connections 70% in the North,
  the rest by distributor sales. Shares North/Central/Coast/South: 29/35/27/9%
  (2023), 28/32/32/9% (2030), 29/35/28/9% (2040); same hourly shape everywhere. A bottom-up
  projection (GDP, large customers, households: 5,055 GWh in 2040) is kept
  for comparison only.
- Weather: all wind, solar and hydro profiles come from ERA5 2023 hourly
  weather (Open-Meteo archive) at each existing plant, with the plant's
  settings from its Renewables.ninja file (tracking, tilt, turbine, hub
  height); hydro from ERA5 rainfall near Ruacana. 2030 and 2040 keep the 2023
  hourly pattern, scaled to the 2014–2023 mean and the CMIP6 climate change.
- New PV and wind at every Namibian node (wind at North and Central from
  ERA5 at the node, capacity factor 21% and 15%); engines and biomass at
  any grid region; batteries at any Namibian node; electrolysers and hydrogen
  storage only at the hydrogen sites. These have no electricity demand and
  no grid line; `NAM_HYPHEN` borrows the South's solar profile,
  `NAM_WALVIS` the Coast's. Their wind is hourly ERA5 wind at 100 m
  through a Vestas V112-3.3 MW power curve (capacity factor 41% at
  Lüderitz, 23% at Walvis Bay, also used for new Coast wind).
- Baynes hydro (Kunene, with Angola): committed from 2040 (commissioning 2032–2035),
  Namibia's half (440.5 MW, 805 GWh/yr) at USD 1,716/kW; Ruacana's
  seasonal shape, scaled to its energy and the CMIP6 rainfall change.
- Planned projects (`planned_projects.csv`: TeraSun Arandis PV, Hyphen, Zhero
  and HopHydro renewables) are not forced; the build checks that each lies at
  a node where its technology can expand.
- Hydrogen: flat demand of 10% or 25% of electricity demand (16–62 kt/yr;
  the strategy's 1–5 Mt/yr is no longer modelled), half at each site; a free virtual
  `hydrogen_link` joins the sites, so the model chooses where to produce and
  sizes each site's wind, solar, batteries, electrolysers and storage freely.
  Export runs: no demand; hydrogen sells at the sites at €3, 4, 5 or 6/kg, up
  to the 25% case's flat output (152 MW in 2030, 237 MW in 2040), so the model
  chooses how much to produce.
- Costs: capex of solar PV, onshore wind, batteries and electrolysers is
  held to 2030 and falls by 2040 with the IEA's World Energy Outlook 2024
  projections (Stated Policies): PV -16%, wind -8%, electrolysers -15%,
  batteries -16%. Batteries (1–8 h) split capex 53.5% power, 46.5% energy;
  engine variable O&M is the NIRP's less its fuel part (€9.5/MWh).
- Corridors between regions carry circuits x an assumed capacity per voltage;
  from 2030 they can be expanded at €750/MW/km (Danish Energy Agency) over
  1.25 x the great-circle distance, each direction paid separately.
- Trade: imports at `NAM_SOUTH` (SAPP day-ahead price by time of use, up to
  575 MW) and `NAM_NORTH` (ZESCO and ZPC contracts at NamPower's average import
  price, up to 260 MW, plus 300 MW from Angola over the planned ANNA link from
  2029, at the same price); exports only at `NAM_SOUTH`, capped at that price so
  contract imports cannot be resold.
- Costs: NamPower prices and coal price; Anixas I HFO price estimated from the
  NIRP 2020 price and INSEE market prices; NIRP O&M scaled to 2023 with CPI;
  PV O&M from IRENA, wind O&M from the EU Reference Scenario 2020 (21 EUR/kW/yr
  in 2030, 20 in 2040), not CPI-scaled. Fuel supply is unbounded.
- Reported costs: capex only for capacity built after 2023 (committed
  projects and the model's own build); the 2023 plants and lines pay O&M and
  fuel. ZEN-garden also charges capex on existing capacity, a constant that
  changes no decision; `scripts/scenario_plots.py` removes it.
- Natural gas is not included until sourced 2023 capacity and fuel data exist.

## Running on ETH Euler

1. On a login node, clone the repository and run `bash euler/setup_env.sh` once; it creates `~/venvs/zen_namibia`.
2. If a module in `euler/modules.sh` is missing, check `module avail python` / `module avail gurobi` and edit that file.
3. From the repository root, submit `sbatch euler/run.sbatch` (planning) or `sbatch euler/run.sbatch calibration`. The job builds and solves (8 cores, 64 GB, 24 h).
4. Follow with `squeue -u $USER`; logs are in `euler/logs/`. Copy `outputs_2030_2040/` back with `scp -r` or commit it from Euler.

## Troubleshooting

- If Python exits with Windows exception `0xc06d007f` inside `numpy.linalg`, reinstall NumPy in the `ZEN-garden` environment (`conda install --force-reinstall numpy`).
