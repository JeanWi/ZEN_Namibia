from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, DatasetCollection

from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.ecb_statistical_bulletin import (
    ECBDomesticConsumption,
)
from zen_namibia.datasets.datasets.carrier.mission_300 import NationalEnergyCompact
from zen_namibia.datasets.datasets.carrier.nampower import NamPowerDemand
from zen_namibia.datasets.datasets.carrier.un_wpp import UNWorldPopulationProspects

# Assumption item of each scenario's 2040 access rate ("100": universal, "const": 2023 rate).
TARGET_ITEMS = {"80": "access_target_2040_low", "90": "access_target_2040_mid"}


class ElectricityAccess(DatasetCollection):
    """Household electricity demand of each access scenario.

    Access (share of households with electricity) rises linearly from the 2023
    rate to the compact's 70% in 2030, then to the scenario's 2040 target.
    Households grow with the population (constant household size). Household
    demand at system level (sales x network losses) is:
    - existing grid households (2023): ECB household sales;
    - new connections: households x access minus those with access in 2023; the
      grid share of them ramps up to the use per grid household.
    Use per household: "const" stays at today's; "rising" grows each year.
    Off-grid connections add no grid demand.
    """

    name = "electricity_access"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "national_energy_compact": NationalEnergyCompact(self.source_path),
            "un_world_population_prospects": UNWorldPopulationProspects(self.source_path),
            "ecb_domestic_consumption": ECBDomesticConsumption(self.source_path),
            "nampower_demand": NamPowerDemand(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
        }

    @property
    def _compact(self) -> NationalEnergyCompact:
        return self.data["national_energy_compact"]

    def _assumed(self, item: str) -> float:
        return self.data["assumptions"].value(item)

    def base_year(self) -> int:
        return 2023

    def target(self, access: str) -> float | None:
        """Access rate in the target year, None for constant access."""
        if access == "const":
            return None
        if access == "100":
            return 1.0
        return self._assumed(TARGET_ITEMS[access])

    def milestones(self, access: str) -> list[tuple[int, float]]:
        """(year, access rate) points: 2023, the compact's 2030 target and the
        scenario's target in the universal-access year (only 2023 if constant)."""
        start = (self.base_year(), self._compact.access_rate())
        target = self.target(access)
        if target is None:
            return [start]
        compact_2030 = self._compact.access_target_2030()
        end = (self._compact.universal_access_year(), target)
        if not start[1] <= compact_2030 <= target:
            raise ValueError(f"2030 access target {compact_2030:.0%} must lie between the "
                             f"2023 rate and the {access} target")
        return [start, (2030, compact_2030), end]

    def access_rate(self, year: int, access: str) -> float:
        """Access rate, linear between the milestones and constant outside them."""
        points = self.milestones(access)
        if year <= points[0][0]:
            return points[0][1]
        for (y0, a0), (y1, a1) in zip(points, points[1:]):
            if year <= y1:
                return a0 + (a1 - a0) * (year - y0) / (y1 - y0)
        return points[-1][1]

    def households(self, year: int) -> float:
        """Number of households: the 2023 census, growing with the population."""
        population = self.data["un_world_population_prospects"]
        return (self._assumed("households_2023") * population.population(year)
                / population.population(self.base_year()))

    def new_connections(self, year: int, access: str) -> float:
        """Households with access beyond those with access in the base year."""
        base = self.base_year()
        connected = self.households(base) * self.access_rate(base, access)
        return max(self.households(year) * self.access_rate(year, access) - connected, 0.0)

    def grid_households(self) -> float:
        """Grid-connected households in the base year."""
        return self._assumed("households_2023") * self._compact.grid_access_rate()

    def existing_use_kwh(self) -> float:
        """Use per grid household in the base year: the latest ECB household sales."""
        ecb = self.data["ecb_domestic_consumption"]
        return ecb.consumption_gwh(ecb.latest_year()) * 1e6 / self.grid_households()

    def use_factor(self, year: int, use: str) -> float:
        """Use per grid household relative to today's."""
        if use not in ("const", "rising"):
            raise ValueError(f"Unknown household use '{use}'")
        growth = self._assumed("household_use_growth") if use == "rising" else 0.0
        return (1 + growth) ** (year - self.base_year())

    def new_connection_kwh(self, years_connected: int) -> float:
        """Use of a new grid connection in its n-th year (1 = year of connection), as a
        share of the use per grid household: ramps up to it."""
        return min(years_connected / self._assumed("new_connection_ramp_years"), 1.0)

    def household_parts(self, year: int, access: str,
                        use: str = "rising") -> tuple[float, float]:
        """Demand (GWh, system level) of existing grid households and of new connections."""
        base = self.base_year()
        per_household = self.existing_use_kwh() * self.use_factor(year, use)
        existing = self.grid_households() * per_household
        share = self._assumed("new_connection_grid_share")
        new = per_household * sum(
            (self.new_connections(y, access) - self.new_connections(y - 1, access))
            * share * self.new_connection_kwh(year - y + 1)
            for y in range(base + 1, year + 1))
        losses = self.data["nampower_demand"].loss_factor(base) / 1e6
        return existing * losses, new * losses

    def household_gwh(self, year: int, access: str, use: str = "rising") -> float:
        """Household demand at system level (GWh)."""
        return sum(self.household_parts(year, access, use))

    def new_connection_shares(self, nodes: list[str]) -> pd.Series:
        """Share of new connections at each node (assumptions)."""
        shares = pd.Series({n: self._assumed(f"new_connection_share_{n}") for n in nodes})
        if abs(shares.sum() - 1) > 1e-9:
            raise ValueError("new_connection_share_* must add up to 1")
        return shares

    def describe(self, access: str) -> str:
        start = self._compact.access_rate()
        if access == "const":
            return f"access constant at {start:.1%} of households (2023)"
        path = ", ".join(f"{rate:.0%} in {year}" for year, rate in self.milestones(access)[1:])
        return f"access linear from {start:.1%} (2023) to {path}"

    def describe_households(self) -> str:
        a = self._assumed
        return (f"Households: {a('households_2023'):,.0f} (2023 census), growing with the UN WPP "
                f"population. Existing grid households ({self._compact.grid_access_rate():.1%} "
                f"of all): ECB household sales, {self.existing_use_kwh():,.0f} kWh each; "
                f"constant, or +{a('household_use_growth'):.0%}/yr (rising use). New connections: "
                f"{a('new_connection_grid_share'):.0%} on the grid, reaching the use per grid "
                f"household over {a('new_connection_ramp_years'):.0f} years. Sales x NamPower's demand/sales "
                f"ratio ({self.data['nampower_demand'].loss_factor(self.base_year()):.3f}) "
                "for network losses.")
