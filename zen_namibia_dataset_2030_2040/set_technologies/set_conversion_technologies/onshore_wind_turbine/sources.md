onshore_wind_turbine
====================

lifetime
--------

Step 1
Assumption: renewable_plant_lifetime = 25 year: placeholder lifetime of photovoltaics and onshore wind; to be replaced with a sourced value

capacity_existing
-----------------

Step 1
Existing 2023 wind fleet per node: plants in renewable_plants.csv at their node; in service until 2050 (vintage 2025).

**Citations**

- **manual_renewable_plants**: ZEN Namibia (2026). Namibia wind and solar plants in operation in 2023. ZEN Namibia.. Note: 2023 operating-plant roster compiled from the project list; profile files are from Renewables.ninja
- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.

capacity_limit
--------------

Step 1
Existing wind fleet per node in 2023; unlimited in later years (assumption) at the nodes with a profile: NAM_COAST, NAM_SOUTH, NAM_HYPHEN, NAM_WALVIS, NAM_NORTH, NAM_CENTRAL; zero elsewhere. Planned projects (not forced) are within this: NAM_HYPHEN 3,750 MW.

**Citations**

- **manual_renewable_plants**: ZEN Namibia (2026). Namibia wind and solar plants in operation in 2023. ZEN Namibia.. Note: 2023 operating-plant roster compiled from the project list; profile files are from Renewables.ninja
- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.
- **manual_planned_projects**: ZEN Namibia (2026). Planned power projects in Namibia. ZEN Namibia, data/raw_data/03-technology/manual_planned_projects/planned_projects.csv.. Note: Compiled from the Namibia Green Industries Reference Pipeline (GH2 Namibia) and project announcements (source column)

capacity_lower_limit
--------------------

Step 1
Existing fleet per node plus committed projects online by each year: Diaz Wind (44 MW at NAM_SOUTH, 2026).

**Citations**

- **manual_renewable_plants**: ZEN Namibia (2026). Namibia wind and solar plants in operation in 2023. ZEN Namibia.. Note: 2023 operating-plant roster compiled from the project list; profile files are from Renewables.ninja
- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **nampower_committed_projects**: NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Commissioned after 2023 or under construction (expansion pipeline sheet)

max_load
--------

Step 1
Hourly output of the wind plants at each node from ERA5 weather at the plant (Open-Meteo archive) and the plant's settings in its Renewables.ninja file (turbine power curve from the Renewables.ninja VWF model with its farm smoothing, hub height; ERA5 10 m and 100 m wind with a power-law shear), weighted by installed capacity; after 2023: the 2023 pattern scaled to the 2014-2023 ERA5 mean and the CMIP6 change; at NAM_SOUTH scaled to a 34.8% annual capacity factor (NamPower P50 yield of the Rosh Pinah wind farm, times the CMIP6 change); at NAM_HYPHEN, NAM_WALVIS (no wind plants), ERA5 wind at 100 m converted with the Vestas V112-3.3 MW power curve of the Renewables.ninja model, smoothed as in that model.

**Citations**

- **manual_renewable_plants**: ZEN Namibia (2026). Namibia wind and solar plants in operation in 2023. ZEN Namibia.. Note: 2023 operating-plant roster compiled from the project list; profile files are from Renewables.ninja
- **era5_profiles**: Hersbach, H., Bell, B., Berrisford, P., et al. (2020). The ERA5 global reanalysis. Quarterly Journal of the Royal Meteorological Society. https://doi.org/10.1002/qj.3803. Note: Hourly 2014-2023 ERA5 irradiance, temperature, wind at 10 and 100 m and precipitation from the Open-Meteo Historical Weather API (models=era5, CC BY 4.0); plant settings from the Renewables.ninja files; turbine power curves from the Renewables.ninja VWF model
- **renewables_ninja**: Pfenninger, S., Staffell, I. (2016). Long-term patterns of European PV output using 30 years of validated hourly reanalysis and satellite data. Energy. https://doi.org/10.1016/j.energy.2016.08.060
- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **cmip6_highresmip**: Haarsma, R. J., Roberts, M. J., Vidale, P. L., et al. (2016). High Resolution Model Intercomparison Project (HighResMIP v1.0) for CMIP6. Geoscientific Model Development. https://doi.org/10.5194/gmd-9-4185-2016. Note: Daily wind_speed_10m_mean, shortwave_radiation_sum and precipitation_sum of CMCC-CM2-VHR4, FGOALS-f3-H, MRI-AGCM3-2-S, EC-Earth3P-HR, MPI-ESM1-2-XR and NICAM16-8S from the Open-Meteo Climate API (CC BY 4.0), averaged per year

opex_specific_fixed
-------------------

Step 1
EU Reference Scenario 2020 fixed O&M of onshore wind in a high resource area (EUR/kW/year: 22 in 2020, 21 in 2030, 20 in 2040), linear between years, not CPI-scaled. Variable O&M zero.

**Citations**

- **eu_reference_2020**: European Commission, E3-Modelling (2021). EU Reference Scenario 2020 - Technology Assumptions for the Power and Heat Sector. European Commission, DG Energy. https://energy.ec.europa.eu/data-and-analysis/energy-modelling/eu-reference-scenario-2020_en. Note: Power&Heat sheet, 'Wind onshore - high resource area, medium height', fixed operation and maintenance costs (EUR/kW, annually)

capex_specific_conversion
-------------------------

Step 1
Capex per MW of Luderitz wind (Cerim, IPP), 50 MW, N$1.4 bn; 2023 Bank of Namibia N$/EUR rate. Held up to 2030; later years scaled by the IEA's projected change from 2030 (WEO 2024, Stated Policies, linear between the table's years, mean over its regions): x0.921 in 2040.

**Citations**

- **nampower_project_costs**: NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Project cost / capacity, nominal N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR
- **iea_weo_2024_cost_projections**: IEA (2024). World Energy Outlook 2024, Annex B: technology costs. International Energy Agency, Paris. https://www.iea.org/reports/world-energy-outlook-2024. Note: Stated Policies Scenario; Tables B.4a and B.5; USD 2023