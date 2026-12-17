power_line
==========

lifetime
--------

Step 1
Danish Energy Agency lifetime of overhead AC lines.

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheet 1.6 el trans OH (HVAC overhead), 2025 euros

capacity_existing
-----------------

Step 1
Lines in service in 2023: NamPower's corridors at circuits in service x assumed capacity per circuit by voltage (surge impedance loading).

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheet 1.6 el trans OH (HVAC overhead), 2025 euros
- **manual_transmission**: ZEN Namibia (2026). NamPower transmission lines between the model's Namibian nodes. ZEN Namibia, data/raw_data/03-technology/manual_transmission/corridors.csv.. Note: Compiled from NamPower ECC renewal applications (MEFT EIA portal, 2020-2025), World Bank P177328 appraisal (2023), Windhoek Express (2024) and Windhoek Observer (2026)
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

capacity_limit
--------------

Step 1
Lines in service in the data year: NamPower's corridors at circuits in service x assumed capacity per circuit by voltage (surge impedance loading). Expandable without limit in the investment years. Grid-connected hydrogen scenarios: unlimited, free lines from each hydrogen site to its grid node (connection cost not modelled).

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheet 1.6 el trans OH (HVAC overhead), 2025 euros
- **manual_transmission**: ZEN Namibia (2026). NamPower transmission lines between the model's Namibian nodes. ZEN Namibia, data/raw_data/03-technology/manual_transmission/corridors.csv.. Note: Compiled from NamPower ECC renewal applications (MEFT EIA portal, 2020-2025), World Bank P177328 appraisal (2023), Windhoek Express (2024) and Windhoek Observer (2026)
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

capacity_lower_limit
--------------------

Step 1
Lines in service in each later year must be built, incl. those commissioned after the data year: NamPower's corridors at circuits in service x assumed capacity per circuit by voltage (surge impedance loading).

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheet 1.6 el trans OH (HVAC overhead), 2025 euros
- **manual_transmission**: ZEN Namibia (2026). NamPower transmission lines between the model's Namibian nodes. ZEN Namibia, data/raw_data/03-technology/manual_transmission/corridors.csv.. Note: Compiled from NamPower ECC renewal applications (MEFT EIA portal, 2020-2025), World Bank P177328 appraisal (2023), Windhoek Express (2024) and Windhoek Observer (2026)
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

opex_specific_variable
----------------------

Step 1
Assumption: power_line_wheeling_cost = 0.01 EUR/MWh: numerical tie-breaker, not a tariff: without it, flows in both directions or wheeling through Namibia cost nothing and the reported line flows are arbitrary

opex_specific_fixed
-------------------

Step 1
Danish Energy Agency fixed O&M of overhead AC lines (1.5% of capex per year) x line length.

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheet 1.6 el trans OH (HVAC overhead), 2025 euros
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.

capex_per_distance_transport
----------------------------

Step 1
Danish Energy Agency overhead AC line, EUR 750/MW/km (2025 euros, not deflated), charged on each direction built; zero on the hydrogen sites' grid connections.

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheet 1.6 el trans OH (HVAC overhead), 2025 euros

distance
--------

Step 1
Great-circle distance between the node coordinates x 1.25 (assumption: routing detours).

**Citations**

- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.