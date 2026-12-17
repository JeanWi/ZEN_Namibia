from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Dataset, MetaData


class IEAWEO2024CostProjections(Dataset[pd.DataFrame]):
    """Projected capital costs (Stated Policies Scenario, USD 2023) of solar PV and
    onshore wind (Table B.4a: United States, EU, China, India), electrolysers
    (Table B.5, upper range, i.e. outside China) and utility-scale batteries
    (Table B.5, global)."""

    name = "iea_weo_2024_cost_projections"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="World Energy Outlook 2024, Annex B: technology costs",
            author=["IEA"],
            publication="International Energy Agency, Paris",
            publication_year=2024,
            url="https://www.iea.org/reports/world-energy-outlook-2024",
            note="Stated Policies Scenario; Tables B.4a and B.5; USD 2023",
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "iea" / "weo_2024_cost_projections.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        required = {"technology", "region", "year", "value", "unit", "source"}
        missing = required.difference(data.columns)
        if missing:
            raise ValueError(f"{self.path.name} is missing columns: {', '.join(sorted(missing))}")
        if data.duplicated(["technology", "region", "year"]).any():
            raise ValueError(f"{self.path.name} has duplicate rows")
        data["value"] = pd.to_numeric(data["value"], errors="raise")
        return data

    def cost(self, technology: str, region: str, year: int) -> float:
        """Capital cost in a year, linear between the table's years."""
        rows = self.data[(self.data["technology"] == technology)
                         & (self.data["region"] == region)].sort_values("year")
        if rows.empty:
            raise KeyError(f"No {technology} costs for {region} in {self.path.name}")
        if not rows["year"].min() <= year <= rows["year"].max():
            raise ValueError(f"{year} is outside the {technology} cost years")
        return float(np.interp(year, rows["year"], rows["value"]))

    def factor(self, technology: str, year: int, base_year: int) -> float:
        """Cost in ``year`` relative to ``base_year``, averaged over the regions."""
        regions = self.data.loc[self.data["technology"] == technology, "region"].unique()
        return float(np.mean([self.cost(technology, r, year) / self.cost(technology, r, base_year)
                              for r in regions]))
