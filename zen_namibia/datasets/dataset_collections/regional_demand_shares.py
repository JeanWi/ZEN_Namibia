from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, DatasetCollection

from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.ecb_statistical_bulletin import ECBDistributionSales
from zen_namibia.datasets.datasets.carrier.manual_large_customers import ManualLargeCustomers
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes


class RegionalDemandShares(DatasetCollection):
    """Share of Namibia's electricity demand at each Namibian node: distributor
    sales (ECB 2022) plus the largest mines. NamPower Distribution's sales are
    split between Central and South by assumption. The uncovered ~15% (losses,
    customers without published use) follows the same split, so the South share
    is probably a lower bound."""

    name = "regional_demand_shares"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "ecb_distribution_sales": ECBDistributionSales(self.source_path),
            "manual_large_customers": ManualLargeCustomers(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
        }

    def _check(self, energy: pd.Series) -> pd.Series:
        nodes = self.data["manual_nodes"].domestic_nodes()
        unknown = set(energy.index).difference(nodes)
        if unknown:
            raise ValueError(f"Demand at non-Namibian nodes: {unknown}")
        return energy.reindex(nodes, fill_value=0.0)

    def distribution_shares(self) -> pd.Series:
        """Node shares of distributor sales (households, commerce, smaller industry)."""
        sales = self.data["ecb_distribution_sales"].data
        unassigned = sales.loc[sales["node"] == "", "sales_gwh"].sum()
        central = self.data["assumptions"].value("nampower_distribution_central_share")
        energy = sales.loc[sales["node"] != ""].groupby("node")["sales_gwh"].sum().add(
            pd.Series({"NAM_CENTRAL": central * unassigned,
                       "NAM_SOUTH": (1 - central) * unassigned}), fill_value=0.0)
        energy = self._check(energy)
        return energy / energy.sum()
