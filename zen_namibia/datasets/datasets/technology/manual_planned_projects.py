from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class ManualPlannedProjects(Dataset[pd.DataFrame]):
    """Planned (not committed) projects: not forced, but the model must be able to
    build them, so each must lie at a node where its technology is expandable."""

    name = "manual_planned_projects"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Planned power projects in Namibia",
            author=["ZEN Namibia"],
            publication=("ZEN Namibia, data/raw_data/03-technology/manual_planned_projects/"
                         "planned_projects.csv"),
            publication_year=2026,
            note=("Compiled from the Namibia Green Industries Reference Pipeline (GH2 "
                  "Namibia) and project announcements (source column)"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "manual_planned_projects" / "planned_projects.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        if (pd.to_numeric(data["capacity_mw"]) <= 0).any():
            raise ValueError("planned_projects.csv has non-positive capacities")
        return data

    def nodes(self, technology: str) -> dict[str, float]:
        """Planned MW per node of a technology (element name)."""
        rows = self.data.loc[self.data["technology"] == technology]
        return rows.groupby("node")["capacity_mw"].sum().to_dict()
