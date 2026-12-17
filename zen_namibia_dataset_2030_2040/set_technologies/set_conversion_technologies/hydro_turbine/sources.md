hydro_turbine
=============

lifetime
--------

Step 1
Assumption: existing_plant_lifetime = 25 year: placeholder lifetime of the existing coal, HFO and hydro plants (Van Eck, Anixas I, Ruacana); with existing_fleet_in_service_until it sets their vintage; to be replaced with plant data

capacity_existing
-----------------

Step 1
Installed capacity in 2023 (ruacana_hydro_mw in capacities.csv, 347 MW) at NAM_NORTH, in service until 2050 (vintage 2025).

**Citations**

- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.

capacity_limit
--------------

Step 1
Installed capacity until 2050 (not expandable, not rebuilt); zero at other nodes.

**Citations**

- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.

max_load
--------

Step 1
Monthly availability from ERA5 rainfall near Ruacana (a seasonal proxy for river flow), centred rolling mean plus a base flow, scaled to NamPower's Ruacana generation (1,323 GWh, FY2022/23); after 2023: 2014-2023 mean rainfall shape, energy times the CMIP6 rainfall change (2030 1,408 GWh, 2040 1,228 GWh).

**Citations**

- **era5_profiles**: Hersbach, H., Bell, B., Berrisford, P., et al. (2020). The ERA5 global reanalysis. Quarterly Journal of the Royal Meteorological Society. https://doi.org/10.1002/qj.3803. Note: Hourly 2014-2023 ERA5 irradiance, temperature, wind at 10 and 100 m and precipitation from the Open-Meteo Historical Weather API (models=era5, CC BY 4.0); plant settings from the Renewables.ninja files; turbine power curves from the Renewables.ninja VWF model
- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.
- **cmip6_highresmip**: Haarsma, R. J., Roberts, M. J., Vidale, P. L., et al. (2016). High Resolution Model Intercomparison Project (HighResMIP v1.0) for CMIP6. Geoscientific Model Development. https://doi.org/10.5194/gmd-9-4185-2016. Note: Daily wind_speed_10m_mean, shortwave_radiation_sum and precipitation_sum of CMCC-CM2-VHR4, FGOALS-f3-H, MRI-AGCM3-2-S, EC-Earth3P-HR, MPI-ESM1-2-XR and NICAM16-8S from the Open-Meteo Climate API (CC BY 4.0), averaged per year

opex_specific_fixed
-------------------

Step 1
NIRP 2022 fixed O&M of Ruacana (N$/kW/year, 2020-2021 data), CPI-scaled to 2023; 2023 Bank of Namibia N$/EUR rate.

**Citations**

- **nirp_2022**: Ministry of Mines and Energy, Namibia (2022). National Integrated Resource Plan (NIRP) Review and Update 2022 for the Electricity Supply Industry. Ministry of Mines and Energy, Namibia. https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf. Note: Costs based on 2020-2021 data, in N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR