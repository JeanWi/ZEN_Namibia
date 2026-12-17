hfo
===

availability_import
-------------------

Step 1
Assumption: the fuel can be bought without a volume limit.

price_import
------------

Step 1
Estimated 2023 delivered HFO price for Anixas: 2023 INSEE market price plus the NIRP 2020 delivery cost (delivered minus 2020 INSEE price), CPI-scaled to 2023; Bank of Namibia N$/EUR rates.

**Citations**

- **nirp_2022**: Ministry of Mines and Energy, Namibia (2022). National Integrated Resource Plan (NIRP) Review and Update 2022 for the Electricity Supply Industry. Ministry of Mines and Energy, Namibia. https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf. Note: Costs based on 2020-2021 data, in N$
- **insee**: INSEE (2024). Heavy fuel oil, NW Europe, 380 cst 3.5% S, cargo FOB. INSEE, series 010751333. https://www.insee.fr/en/statistiques/serie/010751333. Note: Annual averages of the 12 monthly values
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR