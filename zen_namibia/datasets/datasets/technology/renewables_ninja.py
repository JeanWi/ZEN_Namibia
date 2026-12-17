from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.utils import STEPS_PER_YEAR


class RenewablesNinja(Dataset[dict[str, pd.Series]]):
    """Renewables.ninja hourly 2023 wind and solar output per site, as a
    fraction of simulated capacity, keyed by file name (``pv_*.csv``,
    ``wind_*.csv``)."""

    name = "renewables_ninja"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title=(
                "Long-term patterns of European PV output using 30 years of "
                "validated hourly reanalysis and satellite data"
            ),
            author=["Pfenninger, S.", "Staffell, I."],
            publication="Energy",
            publication_year=2016,
            url="https://www.renewables.ninja",
            doi="10.1016/j.energy.2016.08.060",
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "renewables_ninja"

    def _set_data(self) -> dict[str, pd.Series]:
        profiles = {
            profile_path.name: _load_hourly_profile(profile_path)
            for pattern in ("pv_*.csv", "wind_*.csv")
            for profile_path in sorted(self.path.glob(pattern))
        }
        if not profiles:
            raise FileNotFoundError(f"No Renewables.ninja profiles in {self.path}")
        return profiles


def ninja_metadata(path: Path) -> dict:
    """Header of a Renewables.ninja file (units and simulation parameters)."""
    with path.open(encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("# {"):
                return json.loads(line[2:])
    raise ValueError(f"No Renewables.ninja simulation metadata in {path.name}")


def ninja_params(path: Path) -> dict:
    """Simulation parameters (site, PV system or turbine) of a Renewables.ninja file."""
    return ninja_metadata(path)["params"]


def _load_hourly_profile(profile_path: Path) -> pd.Series:
    """Read and validate one 2023 Renewables.ninja hourly power profile."""
    metadata = ninja_metadata(profile_path)
    params = metadata.get("params", {})
    if params.get("date_from") != "2023-01-01" or params.get("date_to") != "2023-12-31":
        raise ValueError(f"{profile_path.name} must cover calendar year 2023")
    if params.get("local_time") not in {False, "false", "False", 0}:
        raise ValueError(f"{profile_path.name} must use UTC timestamps")
    if str(metadata.get("units", {}).get("electricity", "")).lower() != "kw":
        raise ValueError(f"{profile_path.name} electricity values must be in kW")
    simulated_capacity_kw = float(params.get("capacity", 0))
    if simulated_capacity_kw <= 0:
        raise ValueError(f"{profile_path.name} has invalid simulated capacity")

    data = pd.read_csv(profile_path, comment="#", parse_dates=["time"])
    if not {"time", "electricity"}.issubset(data.columns):
        raise ValueError(
            f"{profile_path.name} must include time and electricity columns"
        )
    expected_time = pd.date_range("2023-01-01 00:00", periods=STEPS_PER_YEAR, freq="h")
    if len(data) != len(expected_time) or not pd.DatetimeIndex(data["time"]).equals(
        expected_time
    ):
        raise ValueError(
            f"{profile_path.name} must contain consecutive hourly UTC data for 2023"
        )
    power_kw = pd.to_numeric(data["electricity"], errors="raise")
    if power_kw.isna().any() or (power_kw < 0).any():
        raise ValueError(f"{profile_path.name} has missing or negative generation")
    availability = power_kw / simulated_capacity_kw
    if (availability > 1.001).any():
        raise ValueError(f"{profile_path.name} exceeds its simulated capacity")
    return availability.clip(lower=0.0, upper=1.0).reset_index(drop=True)
