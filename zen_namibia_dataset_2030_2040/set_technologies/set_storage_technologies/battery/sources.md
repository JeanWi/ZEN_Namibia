battery
=======

lifetime
--------

Step 1
Assumption: battery_lifetime = 15 year: lithium-ion battery lifetime

capacity_limit
--------------

Step 1
Assumption: not built in the reference year (the calibrated 2023 fleet); unlimited in later years at NAM_NORTH, NAM_CENTRAL, NAM_COAST, NAM_SOUTH, NAM_HYPHEN, NAM_WALVIS; zero elsewhere.

capacity_lower_limit
--------------------

Step 1
Committed projects online by each year: Omburu BESS (51 MW at NAM_COAST, 2026).

**Citation**

NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Commissioned after 2023 or under construction (expansion pipeline sheet)

opex_specific_fixed
-------------------

Step 1
Assumed share of capex per year (assumptions) x capex.

**Citations**

- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **nampower_project_costs**: NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Project cost / capacity, nominal N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR

efficiency_charge
-----------------

Step 1
Square root of the round-trip efficiency (battery_round_trip_efficiency = 0.9 1: typical lithium-ion round-trip efficiency)

efficiency_discharge
--------------------

Step 1
Square root of the round-trip efficiency (battery_round_trip_efficiency = 0.9 1: typical lithium-ion round-trip efficiency)

capex_specific_storage
----------------------

Step 1
Capex per MW of Omburu BESS, 51 MW / 51 MWh, N$500 m (1-hour battery); 2023 Bank of Namibia N$/EUR rate. Whole 1-hour cost split 53.5% power, 46.5% energy (DEA ratio, assumptions). Held up to 2030; later years scaled by the IEA's projected change from 2030 (WEO 2024, Stated Policies, linear between the table's years, mean over its regions): x0.838 in 2040.

**Citations**

- **nampower_project_costs**: NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Project cost / capacity, nominal N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **iea_weo_2024_cost_projections**: IEA (2024). World Energy Outlook 2024, Annex B: technology costs. International Energy Agency, Paris. https://www.iea.org/reports/world-energy-outlook-2024. Note: Stated Policies Scenario; Tables B.4a and B.5; USD 2023

capex_specific_storage_energy
-----------------------------

Step 1
Capex per MWh of storage of Omburu BESS, 51 MW / 51 MWh, N$500 m (1-hour battery); 2023 Bank of Namibia N$/EUR rate. Whole 1-hour cost split 53.5% power, 46.5% energy (DEA ratio, assumptions). Held up to 2030; later years scaled by the IEA's projected change from 2030 (WEO 2024, Stated Policies, linear between the table's years, mean over its regions): x0.838 in 2040.

**Citations**

- **nampower_project_costs**: NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Project cost / capacity, nominal N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **iea_weo_2024_cost_projections**: IEA (2024). World Energy Outlook 2024, Annex B: technology costs. International Energy Agency, Paris. https://www.iea.org/reports/world-energy-outlook-2024. Note: Stated Policies Scenario; Tables B.4a and B.5; USD 2023

capacity_limit_energy
---------------------

Step 1
Assumption: not built in the reference year (the calibrated 2023 fleet); unlimited in later years at NAM_NORTH, NAM_CENTRAL, NAM_COAST, NAM_SOUTH, NAM_HYPHEN, NAM_WALVIS; zero elsewhere.

capacity_lower_limit_energy
---------------------------

Step 1
Committed projects online by each year: Omburu BESS (51 MW at NAM_COAST, 2026).

**Citation**

NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Commissioned after 2023 or under construction (expansion pipeline sheet)

opex_specific_fixed_energy
--------------------------

Step 1
Assumed share of capex per year (assumptions) x capex per MWh.

**Citations**

- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **nampower_project_costs**: NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Project cost / capacity, nominal N$
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR

energy_to_power_ratio_min
-------------------------

Step 1
Duration of the committed projects: Omburu BESS (51 MW at NAM_COAST, 2026).

**Citation**

NamPower, Electricity Control Board (2026). Namibia Power Plants 2023 & Expansion Pipeline. Project workbook compiled from NamPower Integrated Annual Reports 2022-2025 and the Electricity Control Board licence register.. Note: Commissioned after 2023 or under construction (expansion pipeline sheet)

energy_to_power_ratio_max
-------------------------

Step 1
Assumption: battery_max_duration = 8 h: longest lithium-ion battery the model may build (energy-to-power ratio); the shortest is Omburu's 1 h