from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

LIMIT_COLUMNS = [
    "interconnector",
    "node_from",
    "node_to",
    "voltage_kv",
    "number_of_lines",
    "applicable_transfer_limit_mw",
    "model_limit_mw",
]


def edge_name(node_from: str, node_to: str) -> str:
    """ZEN-garden names a directed edge `<node_from>-<node_to>`."""
    return f"{node_from}-{node_to}"


class SAPPTransferLimits(Dataset[pd.DataFrame]):
    """SAPP transfer limits of the cross-border lines in the model (MW)."""

    name = "sapp_transfer_limits"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="SAPP interconnector transfer limits",
            author=["Southern African Power Pool"],
            publication="SAPP Transfer Limits table (sapp.co.zw/transfer-limits)",
            publication_year=2023,
            url="https://www.sapp.co.zw/transfer-limits",
            note="Table is undated; applicable limit = lowest of thermal, voltage and stability limits",
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "sapp" / "interconnectors.csv"

    def _set_data(self) -> pd.DataFrame:
        """Interconnectors with `in_model` = yes; the others are documentation only."""
        raw = pd.read_csv(self.path)
        missing = set(LIMIT_COLUMNS + ["in_model"]).difference(raw.columns)
        if missing:
            raise ValueError("interconnectors.csv is missing columns: "
                             + ", ".join(sorted(missing)))
        if raw["interconnector"].duplicated().any():
            raise ValueError("interconnectors.csv has duplicate interconnectors")
        flags = raw["in_model"].str.strip().str.lower()
        if not flags.isin(["yes", "no"]).all():
            raise ValueError("interconnectors.csv in_model must be yes or no")
        data = raw.loc[flags == "yes"].copy()
        for column in ["applicable_transfer_limit_mw", "model_limit_mw"]:
            data[column] = pd.to_numeric(data[column], errors="raise")
        if data[LIMIT_COLUMNS].isna().any().any():
            raise ValueError("interconnectors.csv has blank values in a modeled interconnector")
        if (data[["applicable_transfer_limit_mw", "model_limit_mw"]] <= 0).any().any():
            raise ValueError("interconnectors.csv has non-positive transfer limits")
        if (data["node_from"] == data["node_to"]).any():
            raise ValueError("interconnectors.csv has a line starting and ending at the same node")
        return data

    def node_limits(self, namibian: list[str]) -> pd.Series:
        """`model_limit_mw` of the lines between a Namibian node and a neighbour, per
        (Namibian node, utility_from); lines between two neighbours are left out."""
        return border_limits(self.data, namibian)


def border_limits(data: pd.DataFrame, namibian: list[str]) -> pd.Series:
    """`model_limit_mw` per (Namibian node, utility_from) of lines crossing the border."""
    inside_to = data["node_to"].isin(namibian) & ~data["node_from"].isin(namibian)
    inside_from = data["node_from"].isin(namibian) & ~data["node_to"].isin(namibian)
    border = inside_to | inside_from
    nodes = data["node_to"].where(inside_to, data["node_from"])[border].rename("node")
    return data.loc[border, "model_limit_mw"].groupby(
        [nodes, data.loc[border, "utility_from"].rename("line_utility")]).sum()
