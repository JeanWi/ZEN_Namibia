from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class ManualImportContracts(Dataset[pd.DataFrame]):
    """NamPower's bilateral import contracts (ZESCO, ZPC, Eskom, RNT) and SAPP trade;
    ``line_utility`` names the interconnector each capped contract uses."""

    name = "manual_import_contracts"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="NamPower electricity import contracts",
            author=["ZEN Namibia"],
            publication=("ZEN Namibia, data/raw_data/02-carrier/manual_import_contracts/"
                         "import_contracts.csv"),
            publication_year=2026,
            note=("Contract sizes compiled from press reports (Lusaka Times, The Brief, "
                  "NewsDay, Southern Eye, Republikein, The Namibian; source column); "
                  "contract prices are not published"),
        )

    def _set_path(self) -> Path:
        return (self.source_path / "02-carrier" / "manual_import_contracts"
                / "import_contracts.csv")

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        required = {"supplier", "node", "contract_mw", "cap_in_model"}
        missing = required.difference(data.columns)
        if missing:
            raise ValueError("import_contracts.csv is missing columns: "
                             + ", ".join(sorted(missing)))
        flags = data["cap_in_model"].str.strip().str.lower()
        if not flags.isin(["yes", "no"]).all():
            raise ValueError("import_contracts.csv cap_in_model must be yes or no")
        data["cap_in_model"] = flags == "yes"
        data["contract_mw"] = pd.to_numeric(data["contract_mw"], errors="raise")
        capped = data.loc[data["cap_in_model"]]
        if capped["contract_mw"].isna().any() or (capped["contract_mw"] <= 0).any():
            raise ValueError("import_contracts.csv needs a positive contract_mw for capped contracts")
        data["line_utility"] = data["line_utility"].fillna("").astype(str).str.strip()
        if (capped["line_utility"].fillna("") == "").any():
            raise ValueError("import_contracts.csv needs a line_utility for capped contracts")
        return data

    def import_caps_mw(self, year: int) -> pd.Series:
        """Hourly import limit (MW) of the capped contracts started by ``year``, per
        (node, line_utility)."""
        capped = self.data.loc[self.data["cap_in_model"]]
        start = pd.to_numeric(capped["start"], errors="coerce")
        capped = capped.loc[start.isna() | (start <= year)]
        return capped.groupby(["node", "line_utility"])["contract_mw"].sum()
