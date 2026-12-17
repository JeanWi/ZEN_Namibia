from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets.technology.era5_profiles import FIRST_YEAR
from zen_namibia.utils import DATA_YEAR

BASE_YEARS = (FIRST_YEAR, DATA_YEAR)  # as the ERA5 record


class CMIP6HighResMIP(Dataset[pd.DataFrame]):
    """CMIP6 HighResMIP annual means (six models), used as changes against 2014-2023."""

    name = "cmip6_highresmip"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title=("High Resolution Model Intercomparison Project (HighResMIP v1.0) "
                   "for CMIP6"),
            author=["Haarsma, R. J.", "Roberts, M. J.", "Vidale, P. L.", "et al."],
            publication="Geoscientific Model Development",
            publication_year=2016,
            url="https://open-meteo.com/en/docs/climate-api",
            doi="10.5194/gmd-9-4185-2016",
            note=("Daily wind_speed_10m_mean, shortwave_radiation_sum and precipitation_sum "
                  "of CMCC-CM2-VHR4, FGOALS-f3-H, MRI-AGCM3-2-S, EC-Earth3P-HR, MPI-ESM1-2-XR "
                  "and NICAM16-8S from the Open-Meteo Climate API (CC BY 4.0), averaged per "
                  "year"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "cmip6" / "annual_means.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path, comment="#")
        required = {"point", "lat", "lon", "variable", "model", "year", "value"}
        if not required.issubset(data.columns):
            raise ValueError(f"{self.path.name} needs columns {sorted(required)}")
        data["value"] = pd.to_numeric(data["value"], errors="raise")
        return data

    def factor(self, lat: float, lon: float, variable: str, year: int,
               half_window: int) -> float:
        """Multi-model mean ratio of ``year`` +/- ``half_window`` to 2014-2023 at the
        nearest point."""
        if year <= BASE_YEARS[1]:
            return 1.0
        rows = self.data[(self.data["variable"] == variable)
                         & (self.data["point"] == self.nearest_point(lat, lon, variable))]
        ratios = []
        for _, model in rows.groupby("model"):
            series = model.set_index("year")["value"]
            base = series.loc[BASE_YEARS[0]:BASE_YEARS[1]]
            future = series.loc[year - half_window:year + half_window]
            if len(base) != BASE_YEARS[1] - BASE_YEARS[0] + 1 or len(future) != 2 * half_window + 1:
                raise ValueError(f"CMIP6 {variable} lacks years for {year}")
            ratios.append(float(future.mean() / base.mean()))
        return float(np.mean(ratios))

    def nearest_point(self, lat: float, lon: float, variable: str) -> str:
        """Nearest point with ``variable``."""
        rows = self.data[self.data["variable"] == variable].drop_duplicates("point")
        if rows.empty:
            raise KeyError(f"No CMIP6 data for {variable}")
        distance = np.hypot(rows["lat"] - lat, (rows["lon"] - lon) * np.cos(np.radians(lat)))
        return str(rows.loc[distance.idxmin(), "point"])
