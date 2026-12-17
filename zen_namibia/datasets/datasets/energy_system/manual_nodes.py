from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, Element, MetaData
from zen_creator.datasets.datasets.metadata import AssumptionInformation, SourceInformation

from zen_namibia.utils import capacity_limit_df

EARTH_RADIUS_KM = 6371.0
ROLES = {"domestic", "hydrogen_export"}
TRADE = {"", "sapp_market", "contract"}


class ManualNodes(Dataset[pd.DataFrame]):
    """The model's nodes: four Namibian regions and the coastal hydrogen sites.

    Domestic nodes hold demand and plants; hydrogen_export nodes are the
    hydrogen sites. ``trade`` marks where electricity is imported: sapp_market
    (SAPP price, also exports) and contract (ZESCO, ZPC). ``profiles_from`` names the node
    whose wind and solar profiles a node without plants uses; ``wind_from`` the ERA5
    site whose wind a grid region without a representative wind plant uses. Coordinates (a
    main town per region) give line distances only. "NA" is not used as a node
    name: pandas reads it as missing.
    """

    name = "manual_nodes"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="ZEN Namibia nodes",
            author=["ZEN Namibia"],
            publication="ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv",
            publication_year=2026,
            note="Namibian nodes group the administrative regions; coordinates of a main town",
        )

    def _set_path(self) -> Path:
        return self.source_path / "01-energy_system" / "manual_nodes" / "nodes.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path, keep_default_na=False)
        required = {"node", "lon", "lat", "role", "profiles_from", "wind_from", "trade"}
        missing = required.difference(data.columns)
        if missing:
            raise ValueError(f"nodes.csv is missing columns: {', '.join(sorted(missing))}")
        if data["node"].duplicated().any() or data["node"].str.contains("-").any():
            raise ValueError("nodes.csv needs unique node names without '-'")
        if not set(data["role"]).issubset(ROLES):
            raise ValueError(f"nodes.csv role must be one of {sorted(ROLES)}")
        if not set(data["trade"]).issubset(TRADE):
            raise ValueError(f"nodes.csv trade must be one of {sorted(TRADE)}")
        if (data["trade"] == "sapp_market").sum() != 1 or (data["role"] == "domestic").sum() < 1:
            raise ValueError("nodes.csv needs one sapp_market node and at least one domestic node")
        if not data.loc[data["trade"] != "", "role"].eq("domestic").all():
            raise ValueError("nodes.csv trade nodes must be domestic")
        if (data["role"] == "hydrogen_export").sum() < 1:
            raise ValueError("nodes.csv needs at least one hydrogen_export node")
        sources = set(data["profiles_from"]) - {""}
        if not sources.issubset(data.loc[data["role"] == "domestic", "node"]):
            raise ValueError("nodes.csv profiles_from must name domestic nodes")
        for column in ("lon", "lat"):
            data[column] = pd.to_numeric(data[column], errors="raise")
        return data.set_index("node")

    def nodes(self) -> pd.Index:
        return self.data.index

    def domestic_nodes(self) -> list[str]:
        """The Namibian grid regions, which hold the electricity demand."""
        return list(self.data.index[self.data["role"] == "domestic"])

    def namibian_nodes(self) -> list[str]:
        """The grid regions plus the off-grid hydrogen sites."""
        return self.domestic_nodes() + self.hydrogen_nodes()

    def profile_nodes(self) -> dict[str, str]:
        """Nodes without plants of their own -> node whose wind and solar profiles they use."""
        rows = self.data.loc[self.data["profiles_from"] != "", "profiles_from"]
        return rows.to_dict()

    def wind_sites(self) -> dict[str, str]:
        """Grid regions -> ERA5 site whose wind they use (no representative plant)."""
        return self.data.loc[self.data["wind_from"] != "", "wind_from"].to_dict()

    def sapp_market_node(self) -> str:
        """Node where Namibia trades at the SAPP market price (SAPP market and Eskom)."""
        return str(self.data.index[self.data["trade"] == "sapp_market"][0])

    def contract_nodes(self) -> list[str]:
        """Nodes where contract imports (ZESCO, ZPC) arrive."""
        return list(self.data.index[self.data["trade"] == "contract"])

    def hydrogen_nodes(self) -> list[str]:
        """The off-grid hydrogen sites (export ports), e.g. Luderitz and Walvis Bay."""
        return list(self.data.index[self.data["role"] == "hydrogen_export"])

    def distance_km(self, node_from: str, node_to: str) -> float:
        """Great-circle distance between two node coordinates."""
        lon1, lat1, lon2, lat2 = np.radians([
            self.data.lon[node_from], self.data.lat[node_from],
            self.data.lon[node_to], self.data.lat[node_to],
        ])
        a = (np.sin((lat2 - lat1) / 2) ** 2
             + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
        return float(2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a)))

    def get_set_nodes(self, element: Element) -> Attribute:
        # A node missing from the config's set_nodes would silently make its
        # data apply to every node.
        configured = list(element.config.system.set_nodes)
        if sorted(configured) != sorted(self.nodes()):
            raise ValueError(
                f"set_nodes in the config {configured} must match nodes.csv {list(self.nodes())}")
        return element.set_nodes.set_data(
            df=self.data[["lon", "lat"]],
            source=SourceInformation(
                description="Four Namibian regions (North, Central, Coast, South) and the "
                            "coastal hydrogen sites (near Luderitz and at Walvis Bay).",
                metadata=self.metadata,
            ),
        )

    def new_technology_nodes(self, where: str) -> list[str]:
        """Nodes where a new technology may be built: 'grid' (the domestic
        regions), 'hydrogen' (the off-grid hydrogen sites) or 'namibia' (both)."""
        return {"grid": self.domestic_nodes(), "hydrogen": self.hydrogen_nodes(),
                "namibia": self.namibian_nodes()}[where]

    def new_technology_limit_df(self, element: Element, nodes: list[str],
                                energy: bool = False) -> pd.DataFrame:
        name = "capacity_limit_energy" if energy else "capacity_limit"
        return capacity_limit_df(element, {}, expandable_nodes=nodes, name=name)

    def get_new_technology_capacity_limit(
        self, element: Element, where: str = "grid", energy: bool = False,
        scenarios: list | None = None, extra_nodes: list[str] | None = None,
    ) -> Attribute:
        """Capacity limit of a technology new to Namibia: zero in the reference
        year, unlimited later at the ``where`` nodes (see new_technology_nodes)
        and ``extra_nodes``, zero elsewhere."""
        name = "capacity_limit_energy" if energy else "capacity_limit"
        nodes = list(dict.fromkeys(self.new_technology_nodes(where) + list(extra_nodes or [])))
        return getattr(element, name).set_data(
            default_value=0.0,
            unit=f"{element.power_unit}*h" if energy else element.power_unit,
            df=self.new_technology_limit_df(element, nodes, energy),
            scenarios=scenarios,
            source=AssumptionInformation(
                description=(
                    "Assumption: not built in the reference year (the calibrated 2023 fleet); "
                    f"unlimited in later years at {', '.join(nodes)}; zero elsewhere."
                ),
                metadata=self.metadata,
            ),
        )
