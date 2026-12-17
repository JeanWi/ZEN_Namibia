from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Dataset, MetaData


class EUReference2020WindOM(Dataset[pd.DataFrame]):
    """Fixed O&M of onshore wind (EUR/kW/year) in 2020, 2030, 2040 and 2050 from
    the EU Reference Scenario 2020 technology assumptions, 'high resource area,
    medium height'."""

    name = "eu_reference_2020"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title=("EU Reference Scenario 2020 - Technology Assumptions for the Power "
                   "and Heat Sector"),
            author=["European Commission", "E3-Modelling"],
            publication="European Commission, DG Energy",
            publication_year=2021,
            url=("https://energy.ec.europa.eu/data-and-analysis/energy-modelling/"
                 "eu-reference-scenario-2020_en"),
            note=("Power&Heat sheet, 'Wind onshore - high resource area, medium height', "
                  "fixed operation and maintenance costs (EUR/kW, annually)"),
        )

    def _set_path(self) -> Path:
        return (self.source_path / "03-technology" / "eu_reference_2020"
                / "wind_onshore_fixed_om.csv")

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        if not {"year", "value", "unit"}.issubset(data.columns):
            raise ValueError(f"{self.path.name} needs year, value and unit columns")
        if set(data["unit"]) != {"EUR/kW/year"}:
            raise ValueError(f"{self.path.name} values must be in EUR/kW/year")
        data["value"] = pd.to_numeric(data["value"], errors="raise")
        if (data["value"] <= 0).any() or not data["year"].is_monotonic_increasing:
            raise ValueError(f"{self.path.name} needs positive values by increasing year")
        return data

    def fixed_om(self, year: int) -> float:
        """EUR/kW/year in a year, linear between the published years."""
        return float(np.interp(year, self.data["year"], self.data["value"]))
