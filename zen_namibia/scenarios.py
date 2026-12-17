"""Scenarios: electricity access x household use, plus hydrogen, each with a readable name.

Demand (2 x 2, no hydrogen):
    access  const   the 2023 access rate (59.5%) is held as households grow
            100     70% in 2030 (Mission 300), universal access in 2040
                    (80 and 90 are defined but not run)
    use     const   use per grid household stays at today's
            rising  it grows each year (household_use_growth)

Hydrogen, on universal access with rising use: production at the two coastal sites
(NAM_HYPHEN near Luderitz, NAM_WALVIS at Walvis Bay), whose energy (LHV) is 10% or
25% of the year's national electricity demand; a free hydrogen link joins the sites.
    island  wind, solar, batteries, electrolysers and hydrogen storage are all
            built at the sites; no line to the grid
    grid    as island, plus an unlimited, free line from each site to its grid
            node (Luderitz-South, Walvis Bay-Coast)
    export  island, no fixed demand: hydrogen sells at the sites at a fixed price
            (EUR/kg) up to the 25% case's flat output; the model chooses how much
            to produce (a supply curve)
In the hydrogen scenarios biomass is limited to the committed plants, so it does
not supply the electrolysers.
"""
from __future__ import annotations

from zen_creator import Element

from zen_namibia.utils import investment_years

# (access, use, hydrogen) of the base model data (not run under its own name).
DEFAULT = ("100", "rising", "none")
SELECTED = (
    ("const", "const", "none"),
    ("const", "rising", "none"),
    ("100", "const", "none"),
    ("100", "rising", "none"),
    ("100", "rising", "island_10"),
    ("100", "rising", "grid_10"),
    ("100", "rising", "island_25"),
    ("100", "rising", "grid_25"),
    ("100", "rising", "export_3"),
    ("100", "rising", "export_4"),
    ("100", "rising", "export_5"),
    ("100", "rising", "export_6"),
)
ACCESS_NAMES = {"const": "constant_access_rate",
                "80": "access_80pct_by_2040", "90": "access_90pct_by_2040",
                "100": "universal_access_2040"}
USE_NAMES = {"const": "constant_use", "rising": "rising_use"}
# Hydrogen energy (LHV) as a share of the year's national electricity demand.
HYDROGEN_SHARE = {"island_10": 0.10, "grid_10": 0.10, "island_25": 0.25, "grid_25": 0.25}
HYDROGEN_NAMES = {"none": "no_hydrogen",
                  "island_10": "hydrogen_10pct_island", "grid_10": "hydrogen_10pct_grid",
                  "island_25": "hydrogen_25pct_island", "grid_25": "hydrogen_25pct_grid",
                  "export_3": "hydrogen_export_3eur", "export_4": "hydrogen_export_4eur",
                  "export_5": "hydrogen_export_5eur", "export_6": "hydrogen_export_6eur"}
# Export price (EUR/kg) of the island export runs; export capped at this setup's output.
HYDROGEN_EXPORT_PRICE = {"export_3": 3.0, "export_4": 4.0, "export_5": 5.0, "export_6": 6.0}
EXPORT_CAP = "island_25"
# Hydrogen setups whose sites are connected to the grid.
GRID_CONNECTED = ("grid_10", "grid_25")


def scenario_name(access: str, use: str, hydrogen: str) -> str:
    """E.g. universal_access_2040_rising_use_hydrogen_25pct_grid."""
    return f"{ACCESS_NAMES[access]}_{USE_NAMES[use]}_{HYDROGEN_NAMES[hydrogen]}"


def scenarios(element: Element) -> list[tuple[str, str, str, str]]:
    """(name, access, use, hydrogen) of the selected scenarios; empty in a
    calibration run."""
    if not investment_years(element):
        return []
    return [(scenario_name(a, u, h), a, u, h) for a, u, h in SELECTED]
