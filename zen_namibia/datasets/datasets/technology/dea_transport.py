from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table


class DEATransport(ItemValues, Dataset[pd.DataFrame]):
    """Overhead AC line capex (EUR/MW/km), fixed O&M share and lifetime from the
    Danish Energy Agency's transport catalogue, via PyPSA technology-data."""

    name = "dea_technology_data_transport"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Technology Data for Energy Transport",
            author=["Danish Energy Agency"],
            publication="Danish Energy Agency; values from PyPSA technology-data costs_2025.csv",
            publication_year=2025,
            url="https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy",
            note="Datasheet 1.6 el trans OH (HVAC overhead), 2025 euros",
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "dea" / "technology_data_transport.csv"

    def _set_data(self) -> pd.DataFrame:
        data = read_item_table(self.path)
        if (data["value"] <= 0).any():
            raise ValueError("technology_data_transport.csv has non-positive values")
        return data
