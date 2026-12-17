from __future__ import annotations

from math import inf
from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.datasets.datasets.metadata import AssumptionInformation
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR
from zen_namibia.datasets.datasets.technology.nampower_projects import NamPowerCommittedProjects
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.dataset_collections.electricity_demand import ElectricityDemand
from zen_namibia.datasets.dataset_collections.interconnectors import Interconnectors
from zen_namibia.scenarios import (
    DEFAULT, EXPORT_CAP, HYDROGEN_EXPORT_PRICE, HYDROGEN_SHARE, scenarios,
)
from zen_namibia.utils import DATA_YEAR, investment_years, model_years

# Datasets cited by the hydrogen demand and export attributes.
HYDROGEN_KEYS = ("electricity_demand", "assumptions", "manual_nodes", "interconnectors")


class HydrogenDemand(DatasetCollection):
    """Flat green hydrogen demand (MW, LHV): a share of the year's national
    electricity demand (of the scenario's demand case), split equally over the
    coastal hydrogen sites. A free hydrogen link joins the sites, so the model chooses
    where to produce. Electrolysers and hydrogen storage only at the sites;
    islanded or grid-connected per scenario (Interconnectors)."""

    name = "hydrogen_demand"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "electricity_demand": ElectricityDemand(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "interconnectors": Interconnectors(self.source_path),
            "nampower_committed_projects": NamPowerCommittedProjects(self.source_path),
        }

    def sites(self) -> list[str]:
        return self.data["manual_nodes"].hydrogen_nodes()

    def mw_per_mt(self) -> float:
        """Flat demand (MW, LHV) of 1 Mt of hydrogen per year."""
        lhv = self.data["assumptions"].value("hydrogen_lhv")  # kWh/kg = MWh/t
        return 1e6 * lhv / STEPS_PER_YEAR

    def total_mw(self, year: int, access: str, use: str, hydrogen: str) -> float:
        """National flat hydrogen demand (MW, LHV) of a scenario in a model year."""
        share = HYDROGEN_SHARE.get(hydrogen, 0.0)
        if not share or year <= DATA_YEAR:
            return 0.0
        return share * self.data["electricity_demand"].energy_gwh(year, access, use) * 1e3 / STEPS_PER_YEAR

    def mt(self, year: int, access: str, use: str, hydrogen: str) -> float:
        """Hydrogen production (Mt/yr) of a scenario in a model year."""
        return self.total_mw(year, access, use, hydrogen) / self.mw_per_mt()

    def _yearly(self, element: Element, access: str, use: str, hydrogen: str) -> pd.DataFrame:
        """Demand of each model year at every site (MW, as a multiple of 1 MW)."""
        years = model_years(element)
        per_site = [self.total_mw(y, access, use, hydrogen) / len(self.sites()) for y in years]
        return pd.DataFrame({site: per_site for site in self.sites()},
                            index=pd.Index(years, name="year"))

    def get_demand(self, element: Element) -> Attribute:
        sites = self.sites()
        # Every selected scenario is listed, so all run under their names.
        variations = [Scenario(name, yearly_variations_df=self._yearly(element, a, u, h))
                      for name, a, u, h in scenarios(element)]
        years = investment_years(element)
        setups = "; ".join(
            f"{share:.0%}: " + ", ".join(
                f"{self.mt(y, *DEFAULT[:2], h) * 1e3:,.0f} kt in {y}" for y in years)
            for h, share in HYDROGEN_SHARE.items() if h.startswith("island"))
        return element.demand.set_data(
            default_value=0.0,
            unit=element.power_unit,
            df=self._hourly_ones(),
            yearly_variations_df=self._yearly(element, *DEFAULT),
            scenarios=variations,
            source=cite(
                self,
                "Flat demand: hydrogen energy (LHV) of "
                + " or ".join(f"{s:.0%}" for s in sorted(set(HYDROGEN_SHARE.values())))
                + " of the year's national electricity demand (universal access, rising use), "
                "split equally over the "
                f"coastal hydrogen sites {', '.join(sites)}, which a free hydrogen link joins "
                f"(the model chooses where to produce). {setups}; no_hydrogen: none. Island: "
                "wind, solar, storage and electrolysers built at the sites, no grid line; "
                "grid: plus a free line from each site to its grid node.",
                *HYDROGEN_KEYS,
            ),
        )

    def get_technology_capacity_limit(self, element: Element, energy: bool = False) -> Attribute:
        """Electrolysers and hydrogen storage only at the hydrogen site."""
        return self.data["manual_nodes"].get_new_technology_capacity_limit(
            element, where="hydrogen", energy=energy)

    def get_biomass_capacity_limit(self, element: Element) -> Attribute:
        """Any grid region; in the hydrogen scenarios only the committed plants, so
        biomass does not supply the electrolysers."""
        limit = self.data["manual_nodes"].get_new_technology_capacity_limit(element)
        if limit.df is None:
            return limit
        projects = self.data["nampower_committed_projects"]
        committed = limit.df.copy()
        committed.iloc[:, 0] = [projects.committed_by(element.name, year, node=node)
                                for node, year in committed.index]
        return limit.set_data(
            scenarios=[Scenario(name, df=committed)
                       for name, _, _, hydrogen in scenarios(element) if hydrogen != "none"],
            source=AssumptionInformation(
                description="Hydrogen scenarios: biomass capacity limited to the committed "
                            "plants (Otjikoto), so biomass does not supply hydrogen."))

    # ---------- export-price runs ----------

    def _hourly_ones(self) -> pd.DataFrame:
        return pd.DataFrame({site: np.ones(STEPS_PER_YEAR) for site in self.sites()},
                            index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))

    def get_availability_export(self, element: Element) -> Attribute:
        """Export runs: up to the EXPORT_CAP setup's flat output (MW, split over the
        sites); none otherwise."""
        variations = [Scenario(name, yearly_variations_df=self._yearly(element, a, u, EXPORT_CAP))
                      for name, a, u, h in scenarios(element) if h in HYDROGEN_EXPORT_PRICE]
        return element.availability_export.set_data(
            default_value=0.0, unit=element.power_unit, df=self._hourly_ones(),
            yearly_variations_df=self._yearly(element, *DEFAULT[:2], "none"),
            scenarios=variations,
            source=cite(self, "Export runs only: hydrogen export at the sites up to the flat "
                              f"output of the {HYDROGEN_SHARE[EXPORT_CAP]:.0%} "
                              f"{EXPORT_CAP.split('_')[0]} case; none otherwise.", *HYDROGEN_KEYS),
        )

    def get_availability_export_yearly(self, element: Element) -> Attribute:
        """No yearly cap: the hourly cap limits export."""
        return element.availability_export_yearly.set_data(
            default_value=inf, unit=f"{element.power_unit}*h",
            source=cite(self, "No yearly cap; export is limited hourly.", *HYDROGEN_KEYS),
        )

    def get_price_export(self, element: Element) -> Attribute:
        """Export runs: the scenario's price (EUR/kg) as EUR/MWh (LHV)."""
        lhv = self.data["assumptions"].value("hydrogen_lhv")  # MWh/t
        variations = [Scenario(name, df=self._hourly_ones() * HYDROGEN_EXPORT_PRICE[h] * 1e3 / lhv)
                      for name, _, _, h in scenarios(element) if h in HYDROGEN_EXPORT_PRICE]
        return element.price_export.set_data(
            default_value=0.0, unit=f"Euro/({element.power_unit}*h)", df=self._hourly_ones() * 0.0,
            scenarios=variations,
            source=cite(self, "Export runs: assumed export price at the sites, "
                              + ", ".join(f"EUR {v:g}/kg" for v in HYDROGEN_EXPORT_PRICE.values())
                              + " (EUR 30/MWh per EUR/kg at the LHV).", *HYDROGEN_KEYS),
        )

    # ---------- hydrogen link between the sites ----------

    def get_link_capacity_limit(self, element: Element) -> Attribute:
        """Unlimited between the hydrogen sites in the investment years."""
        edges = self.data["interconnectors"].hydrogen_edges()
        later = set(investment_years(element))
        rows = {(edge, year): (inf if year in later else 0.0)
                for edge in edges for year in model_years(element)}
        df = pd.DataFrame({"capacity_limit": list(rows.values())},
                          index=pd.MultiIndex.from_tuples(list(rows), names=["edge", "year"]))
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit, df=df,
            source=cite(self, "Assumption: a virtual, free link between the off-grid hydrogen "
                              "sites, unlimited from the first investment year, so the national "
                              "target can be produced at either site (no cost of shipping or "
                              "piping hydrogen between them).", "manual_nodes"),
        )

    def get_link_distance(self, element: Element) -> Attribute:
        """Great-circle distance between the sites (informative only)."""
        edges = self.data["interconnectors"].hydrogen_edges()
        nodes = self.data["manual_nodes"]
        return element.distance.set_data(
            default_value=0.0, unit="km",
            df=pd.DataFrame({"distance": [nodes.distance_km(*e.split("-")) for e in edges]},
                            index=edges),
            source=cite(self, "Great-circle distance between the hydrogen sites (informative "
                              "only: no losses or costs).", "manual_nodes"),
        )
