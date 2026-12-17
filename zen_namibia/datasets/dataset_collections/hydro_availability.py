from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_plant_locations import (
    ManualPlantLocations,
)
from zen_namibia.datasets.datasets.technology.manual_baynes import ManualBaynes
from zen_namibia.datasets.datasets.technology.nampower import NamPowerCapacities
from zen_namibia.datasets.datasets.technology.cmip6_highresmip import CMIP6HighResMIP
from zen_namibia.datasets.datasets.technology.era5_profiles import (
    FIRST_YEAR,
    STEPS_PER_YEAR,
    ERA5Profiles,
)
from zen_namibia.utils import DATA_YEAR, model_years, profiles_by_year


class HydroAvailability(DatasetCollection):
    """Monthly availability of Ruacana from smoothed rainfall near the plant
    (a seasonal proxy for river flow), scaled so its annual upper bound equals
    NamPower's Ruacana generation (FY2022/23). Later years: 2014-2023 mean
    rainfall shape, energy times the CMIP6 rainfall change."""

    name = "hydro_availability"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "era5_profiles": ERA5Profiles(self.source_path),
            "cmip6_highresmip": CMIP6HighResMIP(self.source_path),
            "nampower_capacities": NamPowerCapacities(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_plant_locations": ManualPlantLocations(self.source_path),
            "manual_baynes": ManualBaynes(self.source_path),
        }

    def climate_factor(self, year: int) -> float:
        """CMIP6 rainfall change near Ruacana."""
        era5 = self.data["era5_profiles"]
        lat, lon = era5.location(era5.hydro_site)
        return self.data["cmip6_highresmip"].factor(
            lat, lon, "precipitation_sum", year,
            int(self.data["assumptions"].value("cmip6_half_window_years")))

    def energy_gwh(self, year: int) -> float:
        """Annual hydro energy bound (GWh)."""
        target = self.data["nampower_capacities"].performance("ruacana_generation")
        if year <= DATA_YEAR:
            return target
        elasticity = self.data["assumptions"].value("hydro_rainfall_elasticity")
        return target * self.climate_factor(year) ** elasticity

    def baynes_gwh(self, year: int) -> float:
        """Namibia's share of Baynes' average energy times the CMIP6 rainfall change."""
        return self.data["manual_baynes"].namibia_gwh() * self.climate_factor(year)

    def monthly_max_load(self, reference_year: int, target_gwh: float,
                         capacity_mw: float) -> tuple[np.ndarray, pd.Series]:
        """Max load of each month that gives target_gwh, and the month of every hour."""
        assumptions = self.data["assumptions"]
        rainfall = self.data["era5_profiles"].precipitation(DATA_YEAR)
        months = pd.Series(rainfall.index.month)
        if reference_year <= DATA_YEAR:
            monthly_rainfall = rainfall.groupby(rainfall.index.month).sum()
        else:
            record = self.data["era5_profiles"].precipitation(FIRST_YEAR)
            monthly_rainfall = record.groupby(
                [record.index.year, record.index.month]).sum().groupby(level=1).mean()
        monthly_rainfall = monthly_rainfall.reindex(range(1, 13), fill_value=0.0)
        # Centred rolling mean: runoff lag and basin storage.
        window = int(assumptions.value("hydro_runoff_window"))
        runoff_index = monthly_rainfall.rolling(window=window, center=True, min_periods=1).mean()
        if float(runoff_index.sum()) <= 0:
            raise ValueError("No precipitation in the hydro weather data")
        # Base flow: upstream flow when local rainfall is zero.
        runoff_index = runoff_index + assumptions.value("hydro_base_flow_share") * float(
            monthly_rainfall.mean())

        month_hours = months.value_counts().reindex(range(1, 13), fill_value=0).sort_index()

        def annual_energy(scale: float) -> float:
            fractions = np.minimum(1.0, runoff_index.to_numpy() * scale)
            return float((fractions * month_hours.to_numpy() * capacity_mw).sum() / 1000.0)

        if target_gwh > annual_energy(1e12):
            raise ValueError(f"Hydro energy exceeds what {capacity_mw:g} MW can generate")
        # Bisection for the scale that gives the target energy.
        low, high = 0.0, 1.0
        while annual_energy(high) < target_gwh:
            high *= 2.0
        for _ in range(80):
            middle = (low + high) / 2.0
            if annual_energy(middle) < target_gwh:
                low = middle
            else:
                high = middle
        return np.minimum(1.0, runoff_index.to_numpy() * high), months

    def _max_load_by_year(self, plant: str, years: list[int], target_gwh,
                          capacity_mw: float) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Hourly max load of a plant (profile and yearly variation); target_gwh(year)."""
        node = self.data["manual_plant_locations"].node(plant)
        by_year = {}
        for year in years:
            monthly, months = self.monthly_max_load(year, target_gwh(year), capacity_mw)
            by_year[year] = pd.DataFrame({node: monthly[months.to_numpy() - 1]},
                                         index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))
        return profiles_by_year(by_year)

    def get_max_load(self, element: Element) -> Attribute:
        years = model_years(element)
        capacity = self.data["nampower_capacities"].capacity("ruacana_hydro_mw", DATA_YEAR)
        profile, variation = self._max_load_by_year("ruacana", years, self.energy_gwh, capacity)
        target = self.data["nampower_capacities"].performance("ruacana_generation")
        description = (
            "Monthly availability from ERA5 rainfall near Ruacana (a seasonal proxy for river "
            "flow), centred rolling mean plus a base flow, scaled to NamPower's Ruacana "
            f"generation ({target:,.0f} GWh, FY2022/23)")
        future = [year for year in years if year > DATA_YEAR]
        if future:
            description += (f"; after {DATA_YEAR}: {FIRST_YEAR}-{DATA_YEAR} mean rainfall shape, "
                            "energy times the CMIP6 rainfall change ("
                            + ", ".join(f"{year} {self.energy_gwh(year):,.0f} GWh"
                                        for year in future) + ")")
        keys = ["era5_profiles", "nampower_capacities", "assumptions", "manual_plant_locations"]
        if future:
            keys.append("cmip6_highresmip")
        return element.max_load.set_data(
            default_value=1.0, unit="1", df=profile, yearly_variations_df=variation,
            source=cite(self, description + ".", *keys),
        )

    def get_baynes_max_load(self, element: Element) -> Attribute:
        """Ruacana's monthly Kunene shape, scaled to Namibia's share of Baynes' energy."""
        baynes = self.data["manual_baynes"]
        years = [y for y in model_years(element) if y > DATA_YEAR]
        profile, variation = self._max_load_by_year("baynes", years, self.baynes_gwh,
                                                    baynes.namibia_mw())
        return element.max_load.set_data(
            default_value=1.0, unit="1", df=profile, yearly_variations_df=variation,
            source=cite(self, "Same river as Ruacana: its monthly availability shape (2014-2023 "
                              f"mean rainfall), scaled to Namibia's share of Baynes' average energy "
                              f"({baynes.namibia_gwh():,.0f} GWh) times the CMIP6 rainfall change ("
                              + ", ".join(f"{y} {self.baynes_gwh(y):,.0f} GWh" for y in years)
                              + ").", "manual_baynes", "era5_profiles", "cmip6_highresmip",
                        "assumptions", "manual_plant_locations"),
        )
