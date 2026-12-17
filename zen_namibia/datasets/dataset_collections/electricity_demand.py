from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.utils.attribute import SourceInformation
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.manual_gdp import ManualRealGDPGrowth
from zen_namibia.datasets.datasets.carrier.nampower import NamPowerDemand
from zen_namibia.datasets.datasets.carrier.nirp import NIRPDemandGrowth
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR, PyPSA
from zen_namibia.datasets.dataset_collections.electricity_access import ElectricityAccess
from zen_namibia.datasets.dataset_collections.regional_demand_shares import RegionalDemandShares
from zen_namibia.scenarios import ACCESS_NAMES, DEFAULT, USE_NAMES, scenarios
from zen_namibia.utils import DATA_YEAR, model_years


class ElectricityDemand(DatasetCollection):
    """Hourly demand: the PyPSA shape scaled to NamPower's annual energy and
    peak. Later years scale it by non-household demand (NamPower, then its
    2023-2025 trend) plus the access scenario's household demand (ElectricityAccess),
    split over the nodes per year (node_energy).
    A bottom-up projection (GDP, large customers, households) is kept for comparison."""

    name = "electricity_demand"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset[Any] | DatasetCollection]:
        return {
            "nampower_demand": NamPowerDemand(self.source_path),
            "pypsa": PyPSA(self.source_path),
            "regional_shares": RegionalDemandShares(self.source_path),
            "electricity_access": ElectricityAccess(self.source_path),
            "manual_real_gdp_growth": ManualRealGDPGrowth(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "nirp": NIRPDemandGrowth(self.source_path),
        }

    def _reported(self) -> pd.Series:
        return self.data["nampower_demand"].data.set_index("year")["energy_consumption_gwh"]

    def gdp_index(self, year: int) -> float:
        """Real GDP relative to the first year of the GDP data."""
        growth = self.data["manual_real_gdp_growth"].data
        long_run = self.data["assumptions"].value("gdp_growth_long_run")
        rates = [growth.get(y, long_run) for y in range(int(growth.index.min()) + 1, year + 1)]
        return float(np.prod([1.0 + r for r in rates]))

    def elasticity(self) -> float:
        """Slope of log demand on log GDP over the reported years (least squares)."""
        reported = self._reported()
        years = [y for y in reported.index if y in self.data["manual_real_gdp_growth"].data.index]
        x = np.log([self.gdp_index(y) for y in years])
        return float(np.polyfit(x, np.log(reported[years].to_numpy(float)), 1)[0])

    def _large(self, year: int) -> pd.Series:
        nodes = self.data["regional_shares"].data["manual_nodes"].domestic_nodes()
        large = self.data["regional_shares"].data["manual_large_customers"].by_node(year)
        return large.reindex(nodes, fill_value=0.0)

    def general_gwh(self, year: int) -> float:
        """Commercial and other demand (not households or large customers): reported
        residual, then GDP x elasticity after the last reported year."""
        reported = self._reported()
        if year < reported.index.min():
            raise ValueError(f"No demand data or projection before {reported.index.min()}")
        last = int(reported.index.max())
        y = min(year, last)
        general = self._non_household(y) - self._large(y).sum()
        return general * (self.gdp_index(year) / self.gdp_index(y)) ** self.elasticity()

    def bottom_up_node_energy(self, year: int, access: str = "const") -> pd.Series:
        """Comparison only: annual demand per node (GWh) from general demand plus existing
        households (distributor shares), new connections (node shares) and large customers."""
        shares = self.data["regional_shares"].distribution_shares()
        access_data = self.data["electricity_access"]
        existing, new = access_data.household_parts(year, access)
        return (shares * (self.general_gwh(year) + existing)
                + access_data.new_connection_shares(list(shares.index)) * new
                + self._large(year))

    def _non_household(self, year: int) -> float:
        """Reported energy minus constant-access household demand (GWh)."""
        return float(self._reported()[year]) - self.data["electricity_access"].household_gwh(
            year, "const")

    def growth_rate(self) -> tuple[float, int]:
        """Growth of non-household demand other than the large customers after the
        last reported year (NIRP 2022), and that year."""
        return self.data["nirp"].annual_growth_rate(), int(self._reported().index.max())

    def _non_household_projected(self, year: int) -> float:
        """Non-household demand (GWh): reported, then the rest at the NIRP growth
        plus the large customers of the year (openings and closures)."""
        rate, last = self.growth_rate()
        if year <= last:
            return self._non_household(year)
        rest = self._non_household(last) - self._large(last).sum()
        return rest * (1.0 + rate) ** (year - last) + self._large(year).sum()

    def energy_gwh(self, year: int, access: str = "const", use: str = "rising") -> float:
        """Annual demand (GWh): non-household (reported, then the trend) plus
        household demand of the access and use scenario."""
        first = int(self._reported().index.min())
        if year < first:
            raise ValueError(f"No demand data or projection before {first}")
        return (self._non_household_projected(year)
                + self.data["electricity_access"].household_gwh(year, access, use))

    def node_energy(self, year: int, access: str = "const", use: str = "rising") -> pd.Series:
        """Annual demand per node (GWh): the national total (energy_gwh) split into
        large customers at their nodes, new household connections by node shares,
        and the rest by distributor sales shares."""
        shares = self.data["regional_shares"].distribution_shares()
        access_data = self.data["electricity_access"]
        large = self._large(year)
        new = access_data.household_parts(year, access, use)[1]
        rest = self.energy_gwh(year, access, use) - large.sum() - new
        return (shares * rest + access_data.new_connection_shares(list(shares.index)) * new
                + large)

    def yearly_variation(self, element: Element, access: str = "const",
                         use: str = "rising") -> pd.DataFrame:
        """Demand per node of each model year relative to the data year."""
        years = model_years(element)
        base = self.node_energy(DATA_YEAR)
        return pd.DataFrame([self.node_energy(y, access, use) / base for y in years],
                            index=pd.Index(years, name="year"))

    def _profile_for_year(self, year: int) -> pd.Series:
        """PyPSA profile scaled to NamPower's energy and peak (flat in other years)."""
        row = self.data["nampower_demand"].demand_in(year)
        average_demand_mw = float(row["demand_mw"])
        energy_consumption_gwh = float(row["energy_consumption_gwh"])
        peak_demand_mw = float(row["peak_demand_mw"])

        pypsa = self.data["pypsa"]
        if year != pypsa.profile_year:
            return pd.Series(np.full(STEPS_PER_YEAR, average_demand_mw),
                             index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))

        demand = pypsa.data["demand_mw"].astype(float).copy()
        # The last two hours are zero: interpolate across the year boundary.
        if demand.iloc[-2:].eq(0).all():
            last_valid, first = demand.iloc[-3], demand.iloc[0]
            demand.iloc[-2] = last_valid + (first - last_valid) / 3
            demand.iloc[-1] = last_valid + 2 * (first - last_valid) / 3
        source_mean = float(demand.mean())
        source_peak = float(demand.max())
        target_mean = energy_consumption_gwh * 1000 / STEPS_PER_YEAR
        if source_peak <= source_mean:
            raise ValueError(f"{year} demand peak must exceed its mean")
        spread_scale = (peak_demand_mw - target_mean) / (source_peak - source_mean)
        demand = (demand - source_mean) * spread_scale + target_mean
        if (demand < 0).any():
            raise ValueError(f"Calibrated {year} demand has negative values")
        return pd.Series(demand.to_numpy(), index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))

    def regional_profiles(self, year: int) -> pd.DataFrame:
        """National profile split over the Namibian nodes by demand share (same
        shape everywhere: no regional load shapes are published)."""
        national = self._profile_for_year(year)
        energy = self.node_energy(year)
        shares = energy / energy.sum()
        return pd.DataFrame({node: national.to_numpy() * share for node, share in shares.items()},
                            index=national.index)

    def get_demand(self, element: Element) -> Attribute:
        """Hourly demand per node in the data year, with yearly and access scaling."""
        profile_year = self.data["pypsa"].profile_year
        rate, last = self.growth_rate()
        access_data = self.data["electricity_access"]
        years = model_years(element)
        bottom_up = self.bottom_up_node_energy(years[-1]).sum()
        bottom_rate = (bottom_up / float(self._reported()[last])) ** (1 / (years[-1] - last)) - 1
        # Every selected scenario is listed, so all run under their names.
        access_scenarios = [
            Scenario(name, yearly_variations_df=self.yearly_variation(element, access, use))
            for name, access, use, _ in scenarios(element)
        ]
        return element.demand.set_data(
            default_value=0.0,
            unit=element.power_unit,
            df=self.regional_profiles(DATA_YEAR),
            yearly_variations_df=self.yearly_variation(element, *DEFAULT[:2]),
            scenarios=access_scenarios,
            source=SourceInformation(
                description=(
                    f"Hourly demand in {DATA_YEAR}: PyPSA shape calibrated to NamPower's "
                    f"annual energy and peak ({profile_year}). Later years: non-household "
                    f"demand (NamPower reported energy minus household demand) to {last}; "
                    f"after {last} the large customers by their start and end years, the "
                    f"rest at the NIRP 2022 growth of {rate:.1%}/yr; household "
                    "demand follows the access scenario. " + access_data.describe_households()
                    + " Node split per year: large customers at their nodes (start and end "
                    "years), new connections by node shares, the rest by ECB 2022 distributor "
                    "sales. Shares " + "; ".join(
                        f"{y}: " + ", ".join(f"{n} {v:.1%}" for n, v in
                                             (e / e.sum()).items())
                        for y, e in ((y, self.node_energy(y)) for y in [DATA_YEAR, *years]))
                    + ". "
                    f"Comparison only: bottom-up (GDP^{self.elasticity():.2f}, large customers, "
                    f"households) {bottom_up:,.0f} GWh in {years[-1]} ({bottom_rate:.1%}/yr); "
                    "Access: " + "; ".join(
                        f"{ACCESS_NAMES[a]}: " + access_data.describe(a)
                        for a in ("const", "100"))
                    + " (Mission 300 national energy compact). Use per household: "
                    + ", ".join(USE_NAMES.values()) + "."
                ),
                metadata=self.metadata,
            ),
        )
