from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets.technology.sapp import border_limits


class ManualPlannedInterconnectors(Dataset[pd.DataFrame]):
    """Planned interconnectors not yet in the SAPP table, with their first year in
    service (source column)."""

    name = "manual_planned_interconnectors"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Planned interconnectors to Namibia",
            author=["ZEN Namibia"],
            publication=("ZEN Namibia, data/raw_data/03-technology/manual_interconnectors/"
                         "planned_interconnectors.csv"),
            publication_year=2026,
            note="Compiled from press reports (The Namibian, Green Building Africa)",
        )

    def _set_path(self) -> Path:
        return (self.source_path / "03-technology" / "manual_interconnectors"
                / "planned_interconnectors.csv")

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        for column in ("model_limit_mw", "in_service_from"):
            data[column] = pd.to_numeric(data[column], errors="raise")
        if (data["model_limit_mw"] <= 0).any():
            raise ValueError("planned_interconnectors.csv has non-positive limits")
        return data

    def node_limits(self, namibian: list[str], year: int) -> pd.Series:
        """`model_limit_mw` per (Namibian node, utility_from) of lines in service by ``year``."""
        return border_limits(self.data.loc[self.data["in_service_from"] <= year], namibian)
