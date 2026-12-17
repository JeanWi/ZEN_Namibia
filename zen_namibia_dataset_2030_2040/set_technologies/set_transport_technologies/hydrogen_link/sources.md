hydrogen_link
=============

lifetime
--------

Step 1
Assumption: hydrogen_link_lifetime = 30 year: lifetime of the virtual link between the off-grid hydrogen sites (no cost, so irrelevant)

capacity_limit
--------------

Step 1
Assumption: a virtual, free link between the off-grid hydrogen sites, unlimited from the first investment year, so the national target can be produced at either site (no cost of shipping or piping hydrogen between them).

**Citations**

- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

opex_specific_variable
----------------------

Step 1
Assumption: hydrogen_link_cost = 0.01 EUR/MWh: negligible cost per MWh on the virtual link between the off-grid hydrogen sites, only to stop the solver from shipping hydrogen in loops (as the power_line wheeling cost)

distance
--------

Step 1
Great-circle distance between the hydrogen sites (informative only: no losses or costs).

**Citations**

- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town