anixas_i
========

lifetime
--------

Step 1
Assumption: existing_plant_lifetime = 25 year: placeholder lifetime of the existing coal, HFO and hydro plants (Van Eck, Anixas I, Ruacana); with existing_fleet_in_service_until it sets their vintage; to be replaced with plant data

capacity_existing
-----------------

Step 1
Installed capacity in 2023 (anixas_i_mw in capacities.csv, 22.5 MW) at NAM_COAST, in service until 2050 (vintage 2025).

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
Anixas I net output in the NIRP 2022 (21.5 MW) / NamPower installed capacity (22.5 MW).

**Citations**

- **nampower_capacities**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **nirp_2022**: Ministry of Mines and Energy, Namibia (2022). National Integrated Resource Plan (NIRP) Review and Update 2022 for the Electricity Supply Industry. Ministry of Mines and Energy, Namibia. https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf. Note: Costs based on 2020-2021 data, in N$

opex_specific_variable
----------------------

Step 1
NIRP 2022 variable O&M of Anixas (N$/kWh, 2020-2021 data) less the NIRP's 2020 fuel cost (N$1.39/kWh), CPI-scaled to 2023; 2023 Bank of Namibia N$/EUR rate.

**Citations**

- **nirp_2022**: Ministry of Mines and Energy, Namibia (2022). National Integrated Resource Plan (NIRP) Review and Update 2022 for the Electricity Supply Industry. Ministry of Mines and Energy, Namibia. https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf. Note: Costs based on 2020-2021 data, in N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR

opex_specific_fixed
-------------------

Step 1
NIRP 2022 fixed O&M of Anixas (N$/kW/year, 2020-2021 data), CPI-scaled to 2023; 2023 Bank of Namibia N$/EUR rate.

**Citations**

- **nirp_2022**: Ministry of Mines and Energy, Namibia (2022). National Integrated Resource Plan (NIRP) Review and Update 2022 for the Electricity Supply Industry. Ministry of Mines and Energy, Namibia. https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf. Note: Costs based on 2020-2021 data, in N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR

conversion_factor
-----------------

Step 1
Full-load heat rate of Anixas (8.03 GJ/MWh) / 3.6 GJ/MWh.

**Citation**

Ministry of Mines and Energy, Namibia (2022). National Integrated Resource Plan (NIRP) Review and Update 2022 for the Electricity Supply Industry. Ministry of Mines and Energy, Namibia. https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf. Note: Costs based on 2020-2021 data, in N$