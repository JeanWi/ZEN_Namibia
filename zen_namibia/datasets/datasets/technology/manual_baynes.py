from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table


class ManualBaynes(ItemValues, Dataset[pd.DataFrame]):
    """Baynes hydropower project on the Kunene (Namibia-Angola): capacity, energy,
    cost, Namibia's share and commissioning year."""

    name = "manual_baynes"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Baynes Hydropower Project",
            author=["ZEN Namibia"],
            publication="ZEN Namibia, data/raw_data/03-technology/manual_baynes/baynes_project.csv",
            publication_year=2026,
            url="https://au-pida.org/prospectus/project.php?id=90",
            note=("Compiled from the AU-PIDA investment prospectus, NamPower (Windhoek "
                  "Express), Power Technology and Global Energy Monitor (source column)"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "manual_baynes" / "baynes_project.csv"

    def _set_data(self) -> pd.DataFrame:
        data = read_item_table(self.path)
        if (data["value"] <= 0).any():
            raise ValueError("baynes_project.csv has non-positive values")
        return data

    def namibia_mw(self) -> float:
        return self.value("capacity_total_mw") * self.value("namibia_share")

    def namibia_gwh(self) -> float:
        return self.value("energy_total_gwh") * self.value("namibia_share")

    def usd_per_mw(self) -> float:
        return self.value("capex_total_usd") / self.value("capacity_total_mw")
