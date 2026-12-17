baynes_hydro_turbine
====================

lifetime
--------

Step 1
Assumption: baynes_lifetime = 50 year: economic lifetime of a new large hydropower dam (IRENA Renewable Power Generation Costs: 40-80 years for large hydro; 50 is conservative)

capacity_limit
--------------

Step 1
Namibia's share (440.5 MW) at NAM_NORTH from the first model year after commissioning (2032).

**Citations**

- **manual_baynes**: ZEN Namibia (2026). Baynes Hydropower Project. ZEN Namibia, data/raw_data/03-technology/manual_baynes/baynes_project.csv. https://au-pida.org/prospectus/project.php?id=90. Note: Compiled from the AU-PIDA investment prospectus, NamPower (Windhoek Express), Power Technology and Global Energy Monitor (source column)
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.

capacity_lower_limit
--------------------

Step 1
Committed: Namibia's share (440.5 MW) from the first model year after commissioning (2032).

**Citations**

- **manual_baynes**: ZEN Namibia (2026). Baynes Hydropower Project. ZEN Namibia, data/raw_data/03-technology/manual_baynes/baynes_project.csv. https://au-pida.org/prospectus/project.php?id=90. Note: Compiled from the AU-PIDA investment prospectus, NamPower (Windhoek Express), Power Technology and Global Energy Monitor (source column)
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.

max_load
--------

Step 1
Same river as Ruacana: its monthly availability shape (2014-2023 mean rainfall), scaled to Namibia's share of Baynes' average energy (805 GWh) times the CMIP6 rainfall change (2030 857 GWh, 2040 747 GWh).

**Citations**

- **manual_baynes**: ZEN Namibia (2026). Baynes Hydropower Project. ZEN Namibia, data/raw_data/03-technology/manual_baynes/baynes_project.csv. https://au-pida.org/prospectus/project.php?id=90. Note: Compiled from the AU-PIDA investment prospectus, NamPower (Windhoek Express), Power Technology and Global Energy Monitor (source column)
- **era5_profiles**: Hersbach, H., Bell, B., Berrisford, P., et al. (2020). The ERA5 global reanalysis. Quarterly Journal of the Royal Meteorological Society. https://doi.org/10.1002/qj.3803. Note: Hourly 2014-2023 ERA5 irradiance, temperature, wind at 10 and 100 m and precipitation from the Open-Meteo Historical Weather API (models=era5, CC BY 4.0); plant settings from the Renewables.ninja files; turbine power curves from the Renewables.ninja VWF model
- **cmip6_highresmip**: Haarsma, R. J., Roberts, M. J., Vidale, P. L., et al. (2016). High Resolution Model Intercomparison Project (HighResMIP v1.0) for CMIP6. Geoscientific Model Development. https://doi.org/10.5194/gmd-9-4185-2016. Note: Daily wind_speed_10m_mean, shortwave_radiation_sum and precipitation_sum of CMCC-CM2-VHR4, FGOALS-f3-H, MRI-AGCM3-2-S, EC-Earth3P-HR, MPI-ESM1-2-XR and NICAM16-8S from the Open-Meteo Climate API (CC BY 4.0), averaged per year
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_plant_locations**: ZEN Namibia (2026). Location of NamPower's power stations. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/plant_locations.csv.

opex_specific_fixed
-------------------

Step 1
2% of capex per year (assumptions).

**Citations**

- **manual_baynes**: ZEN Namibia (2026). Baynes Hydropower Project. ZEN Namibia, data/raw_data/03-technology/manual_baynes/baynes_project.csv. https://au-pida.org/prospectus/project.php?id=90. Note: Compiled from the AU-PIDA investment prospectus, NamPower (Windhoek Express), Power Technology and Global Energy Monitor (source column)
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.

capex_specific_conversion
-------------------------

Step 1
USD 1.512 bn / 881 MW, 2023 ECB USD/EUR rate.

**Citations**

- **manual_baynes**: ZEN Namibia (2026). Baynes Hydropower Project. ZEN Namibia, data/raw_data/03-technology/manual_baynes/baynes_project.csv. https://au-pida.org/prospectus/project.php?id=90. Note: Compiled from the AU-PIDA investment prospectus, NamPower (Windhoek Express), Power Technology and Global Energy Monitor (source column)
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR