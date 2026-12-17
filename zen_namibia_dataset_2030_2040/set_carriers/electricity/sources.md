electricity
===========

demand
------

Step 1
Hourly demand in 2023: PyPSA shape calibrated to NamPower's annual energy and peak (2023). Later years: non-household demand (NamPower reported energy minus household demand) to 2025; after 2025 the large customers by their start and end years, the rest at the NIRP 2022 growth of 2.7%/yr; household demand follows the access scenario. Households: 756,339 (2023 census), growing with the UN WPP population. Existing grid households (46.9% of all): ECB household sales, 2,751 kWh each; constant, or +1%/yr (rising use). New connections: 80% on the grid, reaching the use per grid household over 5 years. Sales x NamPower's demand/sales ratio (1.149) for network losses. Node split per year: large customers at their nodes (start and end years), new connections by node shares, the rest by ECB 2022 distributor sales. Shares 2023: NAM_NORTH 29.0%, NAM_CENTRAL 34.5%, NAM_COAST 27.4%, NAM_SOUTH 9.1%; 2030: NAM_NORTH 27.7%, NAM_CENTRAL 32.3%, NAM_COAST 31.5%, NAM_SOUTH 8.5%; 2040: NAM_NORTH 28.6%, NAM_CENTRAL 34.6%, NAM_COAST 27.8%, NAM_SOUTH 9.1%. Comparison only: bottom-up (GDP^0.45, large customers, households) 5,370 GWh in 2040 (1.5%/yr); Access: constant_access_rate: access constant at 59.5% of households (2023); universal_access_2040: access linear from 59.5% (2023) to 70% in 2030, 100% in 2040 (Mission 300 national energy compact). Use per household: constant_use, rising_use.

**Citations**

- **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **pypsa**: PyPSA (2023). Hourly electricity demand for Namibia. PyPSA.. Note: exact PyPSA model and version still to be documented
- **regional_shares**:
  - **ecb_distribution_sales**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Appendix Tables 6-8, pp. 42-43: domestic, commercial and large power user sales per licensee; rows matched to licensees with Tables 3-5 and 9-11
  - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
  - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
  - **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
- **electricity_access**:
  - **national_energy_compact**: Ministry of Mines and Energy, Namibia (2025). Namibia National Energy Compact (Mission 300). Mission 300 Africa Energy Summit, Dar es Salaam (World Bank and African Development Bank). https://thedocs.worldbank.org/en/doc/8b7f99a2b9e318450063dc9d1009c669-0010012025/original/Namibia-National-Energy-Compact-Mission-300.pdf. Note: 2030 target confirmed by New Era (16 June 2025); 2040 deadline by The Brief (21 January 2025)
  - **un_world_population_prospects**: United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024. United Nations, DESA, Population Division. https://population.un.org/wpp/. Note: Namibia, total population on 1 July, estimates to 2023 and medium-variant projection after; values as republished by statisticstimes.com and worldometers.info
  - **ecb_domestic_consumption**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Table 6 (domestic consumption) and Table 3 (domestic customers)
  - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
  - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_real_gdp_growth**: ZEN Namibia (2026). Namibia real GDP growth. ZEN Namibia, data/raw_data/02-carrier/manual_gdp/real_gdp_growth.csv.. Note: Compiled from the Namibia Statistics Agency, World Bank and IMF (source column)
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **nirp**: Ministry of Mines and Energy, Namibia (2022). NIRP Review and Update 2022: load forecast. National Integrated Resource Plan (NIRP) 2022, as cited in the TMP (2023) least-cost study for Namibia. https://www.internationalrivers.org/wp-content/uploads/sites/86/2023/07/TMP-report-Namibia-2023.pdf. Note: 2.7% per year average growth of electricity demand 2021-2040

availability_import
-------------------

Step 1
Imports only where the interconnectors land: 2030: NAM_SOUTH 575 MW, NAM_NORTH 560 MW; 2040: NAM_SOUTH 575 MW, NAM_NORTH 560 MW. South: the SAPP transfer limit of the South African lines. North: per line, the smaller of its capped contracts and its limit (ZESCO and ZPC on the Zambezi link; Angola on the planned ANNA link, at the same price). None elsewhere.

**Citations**

- **manual_import_contracts**: ZEN Namibia (2026). NamPower electricity import contracts. ZEN Namibia, data/raw_data/02-carrier/manual_import_contracts/import_contracts.csv.. Note: Contract sizes compiled from press reports (Lusaka Times, The Brief, NewsDay, Southern Eye, Republikein, The Namibian; source column); contract prices are not published
- **sapp_transfer_limits**: Southern African Power Pool (2023). SAPP interconnector transfer limits. SAPP Transfer Limits table (sapp.co.zw/transfer-limits). https://www.sapp.co.zw/transfer-limits. Note: Table is undated; applicable limit = lowest of thermal, voltage and stability limits
- **manual_planned_interconnectors**: ZEN Namibia (2026). Planned interconnectors to Namibia. ZEN Namibia, data/raw_data/03-technology/manual_interconnectors/planned_interconnectors.csv.. Note: Compiled from press reports (The Namibian, Green Building Africa)
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

availability_export
-------------------

Step 1
Exports only at NAM_SOUTH (NamPower's exports are SAPP market sales), up to the 575 MW SAPP transfer limit.

**Citations**

- **sapp_transfer_limits**: Southern African Power Pool (2023). SAPP interconnector transfer limits. SAPP Transfer Limits table (sapp.co.zw/transfer-limits). https://www.sapp.co.zw/transfer-limits. Note: Table is undated; applicable limit = lowest of thermal, voltage and stability limits
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

availability_export_yearly
--------------------------

Step 1
Exports at NAM_SOUTH unbounded in 2023 (calibration); in later years capped at NamPower's 2025 exports (539 GWh).

**Citation**

NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook

price_import
------------

Step 1
NAM_SOUTH: SAPP day-ahead monthly price of each hour's time-of-use period (Eskom Megaflex hours), at the ECB monthly USD/EUR rate. NAM_NORTH (ZESCO, ZPC): NamPower's average import price (contract prices unpublished), at the 2023 Bank of Namibia N$/EUR rate.

**Citations**

- **sapp_market_prices**: Southern African Power Pool (2023). SAPP monthly market performance reports 2023. SAPP Market Performance Reports. https://www.sapp.co.zw/market-reports. Note: Monthly average DAM clearing price and monthly average off-peak, standard and peak prices (USc/kWh); hours mapped to periods with Eskom's Megaflex definitions
- **nampower_prices**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR

price_export
------------

Step 1
Exports at NAM_SOUTH: hourly SAPP price, capped at NamPower's average import price so contract imports are not resold.

**Citations**

- **sapp_market_prices**: Southern African Power Pool (2023). SAPP monthly market performance reports 2023. SAPP Market Performance Reports. https://www.sapp.co.zw/market-reports. Note: Monthly average DAM clearing price and monthly average off-peak, standard and peak prices (USc/kWh); hours mapped to periods with Eskom's Megaflex definitions
- **nampower_prices**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR

price_shed_demand
-----------------

Step 1
Assumption: value_of_lost_load = 10000 EUR/MWh: cost of unmet electricity demand, as in ZEN-europe (price_shed_demand of 10,000 EUR/MWh); high enough that the model only leaves demand unmet when supply and imports cannot cover it