from __future__ import annotations

from math import inf
from pathlib import Path

import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.technology.dea_transport import DEATransport
from zen_namibia.datasets.datasets.technology.manual_transmission import ManualTransmission
from zen_namibia.datasets.datasets.technology.sapp import edge_name
from zen_namibia.scenarios import GRID_CONNECTED, scenarios
from zen_namibia.utils import DATA_YEAR, investment_years, model_years


class Interconnectors(DatasetCollection):
    """Power lines between the Namibian nodes, one capacity per direction:

    - NamPower's corridors: circuits x assumed capacity per circuit by voltage;
      later lines (Auas-Gerus 2024, second Auas-Kokerboom 2028) from their year;
      expandable in the investment years at the DEA overhead line cost per MW-km,
      over the great-circle distance x a length factor;
    - hydrogen sites to their grid node: only in the grid-connected hydrogen
      scenarios, unlimited and free.
    Cross-border trade is at the nodes (ElectricityTrade), not on lines.
    """

    name = "interconnectors"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)
        nodes = set(self.data["manual_nodes"].nodes())
        used = set(self.data["manual_transmission"].data[["node_from", "node_to"]]
                   .to_numpy().ravel())
        if used - nodes:
            raise ValueError(f"Lines use nodes not in nodes.csv: {sorted(used - nodes)}")

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "dea_technology_data_transport": DEATransport(self.source_path),
            "manual_transmission": ManualTransmission(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
        }

    def internal_capacities(self, year: int) -> pd.Series:
        """MW per directed internal edge from the lines in service in a year."""
        lines = self.data["manual_transmission"].lines_online(year)
        assumptions = self.data["assumptions"]
        capacity = {}
        for line in lines.itertuples():
            mw = line.circuits * assumptions.value(f"line_capacity_{line.voltage_kv}kv")
            for a, b in ((line.node_from, line.node_to), (line.node_to, line.node_from)):
                capacity[edge_name(a, b)] = capacity.get(edge_name(a, b), 0.0) + mw
        return pd.Series(capacity, dtype=float)

    def capacities(self, year: int) -> pd.Series:
        """Capacity per directed edge in a year."""
        return self.internal_capacities(year).rename_axis("edge")

    def _edges(self, element: Element) -> pd.Index:
        """Edges with capacity in the last model year."""
        return self.capacities(max(model_years(element))).index

    def hydrogen_edges(self) -> pd.Index:
        """Both directions between each pair of off-grid hydrogen sites (hydrogen_link
        only; the power_line has no capacity on them)."""
        sites = self.data["manual_nodes"].hydrogen_nodes()
        return pd.Index([edge_name(a, b) for a in sites for b in sites if a != b], name="edge")

    def grid_connection_edges(self) -> pd.Index:
        """Both directions between each hydrogen site and its grid node (power_line,
        only in the grid-connected hydrogen scenarios)."""
        nodes = self.data["manual_nodes"]
        grid = nodes.profile_nodes()
        return pd.Index([e for site in nodes.hydrogen_nodes()
                         for e in (edge_name(site, grid[site]), edge_name(grid[site], site))],
                        name="edge")

    def get_set_edges(self, element: Element) -> Attribute:
        """One directed edge per direction of each line, the hydrogen links and the
        hydrogen sites' grid connections."""
        edges = (self._edges(element).append(self.hydrogen_edges())
                 .append(self.grid_connection_edges()))
        return element.set_edges.set_data(
            df=pd.DataFrame([edge.split("-") for edge in edges],
                            columns=["node_from", "node_to"], index=edges),
            source=cite(self, "One edge per direction of each NamPower corridor, between the "
                              "hydrogen sites (hydrogen link only) and from each site to its "
                              "grid node (grid-connected scenario only).", "manual_transmission",
                        "manual_nodes"),
        )

    def _per_year(self, element: Element, name: str, years: list[int]) -> pd.DataFrame:
        edges = self._edges(element)
        rows = {(edge, year): self.capacities(year).get(edge, 0.0)
                for edge in edges for year in years}
        return pd.DataFrame(
            {name: list(rows.values())},
            index=pd.MultiIndex.from_tuples(list(rows), names=["edge", "year"]),
        )

    def _description(self, what: str) -> str:
        return (f"{what}: NamPower's corridors at circuits in service x assumed capacity per "
                "circuit by voltage (surge impedance loading).")

    def get_capacity_existing(self, element: Element) -> Attribute:
        reference_year = DATA_YEAR
        capacities = self.capacities(reference_year)
        capacities = capacities[capacities > 0]
        df = pd.DataFrame(
            {"capacity_existing": capacities.to_numpy()},
            index=pd.MultiIndex.from_tuples(
                [(edge, reference_year) for edge in capacities.index],
                names=["edge", "year_construction"]),
        )
        return element.capacity_existing.set_data(
            default_value=0.0, unit=element.power_unit, df=df,
            source=cite(self, self._description(f"Lines in service in {reference_year}")),
        )

    def get_capacity_limit(self, element: Element) -> Attribute:
        """Lines in service in the data year; unlimited corridors in the investment
        years; in the grid-connected hydrogen scenarios, also unlimited lines from
        the hydrogen sites to the grid."""
        df = self._per_year(element, "capacity_limit", model_years(element))
        later = investment_years(element)
        df.loc[df.index.get_level_values("year").isin(later), "capacity_limit"] = inf
        connections = pd.DataFrame(
            {"capacity_limit": inf},
            index=pd.MultiIndex.from_product([self.grid_connection_edges(), later],
                                             names=["edge", "year"]))
        grid = [Scenario(name, df=pd.concat([df, connections]))
                for name, _, _, h in scenarios(element) if h in GRID_CONNECTED]
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit, df=df, scenarios=grid,
            source=cite(self, self._description("Lines in service in the data year")
                        + " Expandable without limit in the investment years. Grid-connected "
                          "hydrogen scenarios: unlimited, free lines from each hydrogen site to "
                          "its grid node (connection cost not modelled)."),
        )

    def length_km(self, edge: str) -> float:
        """Line length: great-circle distance between the node coordinates x the
        length factor (assumptions)."""
        return (self.data["manual_nodes"].distance_km(*edge.split("-"))
                * self.data["assumptions"].value("line_length_factor"))

    def _all_edges(self, element: Element) -> pd.Index:
        return self._edges(element).append(self.grid_connection_edges())

    def _per_edge(self, element: Element, name: str, value) -> pd.DataFrame:
        """value(edge) on each edge; zero on the hydrogen sites' (free) grid connections."""
        free = set(self.grid_connection_edges())
        edges = self._all_edges(element)
        return pd.DataFrame({name: [0.0 if e in free else value(e) for e in edges]}, index=edges)

    def get_capex_per_distance(self, element: Element) -> Attribute:
        """DEA overhead line capex per MW-km on each direction of the corridors;
        zero on the hydrogen sites' grid connections."""
        dea = self.data["dea_technology_data_transport"]
        capex = dea.value("hvac_overhead_capex")
        return element.capex_per_distance_transport.set_data(
            default_value=capex, unit=f"Euro/({element.power_unit}*km)",
            df=self._per_edge(element, "capex_per_distance_transport", lambda e: capex),
            source=cite(self, f"Danish Energy Agency overhead AC line, EUR {capex:,.0f}/MW/km "
                              "(2025 euros, not deflated), charged on each direction built; "
                              "zero on the hydrogen sites' grid connections.",
                        "dea_technology_data_transport"),
        )

    def get_opex_specific_fixed(self, element: Element) -> Attribute:
        """DEA fixed O&M share x capex per MW of each edge."""
        dea = self.data["dea_technology_data_transport"]
        per_km = dea.value("hvac_overhead_fixed_om") * dea.value("hvac_overhead_capex")
        return element.opex_specific_fixed.set_data(
            default_value=0.0, unit=f"Euro/{element.power_unit}",
            df=self._per_edge(element, "opex_specific_fixed",
                              lambda e: per_km * self.length_km(e)),
            source=cite(self, "Danish Energy Agency fixed O&M of overhead AC lines "
                              f"({dea.value('hvac_overhead_fixed_om'):.1%} of capex per year) x "
                              "line length.", "dea_technology_data_transport", "assumptions"),
        )

    def get_lifetime(self, element: Element) -> Attribute:
        dea = self.data["dea_technology_data_transport"]
        return element.lifetime.set_data(
            default_value=int(dea.value("hvac_overhead_lifetime")), unit="1",
            source=cite(self, "Danish Energy Agency lifetime of overhead AC lines.",
                        "dea_technology_data_transport"))

    def get_capacity_lower_limit(self, element: Element) -> Attribute:
        """Lines commissioned after the data year are built by their year."""
        later = investment_years(element)
        attr = element.capacity_lower_limit
        if not later:
            return attr
        return attr.set_data(
            default_value=0.0, unit=element.power_unit,
            df=self._per_year(element, "capacity_lower_limit", later),
            source=cite(self, self._description(
                "Lines in service in each later year must be built, incl. those "
                "commissioned after the data year")),
        )

    def get_distance(self, element: Element) -> Attribute:
        """Line length per edge (length_km), for the capex per MW-km."""
        edges = self._all_edges(element)
        factor = self.data["assumptions"].value("line_length_factor")
        return element.distance.set_data(
            default_value=0.0, unit="km",
            df=pd.DataFrame({"distance": [self.length_km(e) for e in edges]}, index=edges),
            source=cite(self, f"Great-circle distance between the node coordinates x {factor} "
                              "(assumption: routing detours).", "manual_nodes", "assumptions"),
        )
