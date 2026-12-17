from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class ManualRealGDPGrowth(Dataset[pd.Series]):
    """Namibia's real GDP growth by year (NSA, World Bank, IMF; source column)."""

    name = "manual_real_gdp_growth"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Namibia real GDP growth",
            author=["ZEN Namibia"],
            publication="ZEN Namibia, data/raw_data/02-carrier/manual_gdp/real_gdp_growth.csv",
            note="Compiled from the Namibia Statistics Agency, World Bank and IMF (source column)",
            publication_year=2026,
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "manual_gdp" / "real_gdp_growth.csv"

    def _set_data(self) -> pd.Series:
        data = pd.read_csv(self.path)
        growth = pd.to_numeric(data.set_index("year")["growth"], errors="raise")
        if growth.abs().gt(0.5).any() or not growth.index.is_monotonic_increasing:
            raise ValueError("real_gdp_growth.csv needs sorted years and growth as fractions")
        return growth
