from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.energy_system.manual_plant_locations import (
    ManualPlantLocations,
)
from zen_namibia.datasets.datasets.technology.cmip6_highresmip import CMIP6HighResMIP
from zen_namibia.datasets.datasets.technology.era5_profiles import (
    FIRST_YEAR,
    ERA5Profiles,
    PVModel,
)
from zen_namibia.datasets.datasets.technology.manual_renewable_plants import (
    ManualRenewablePlants,
)
from zen_namibia.datasets.datasets.technology.nampower import NamPowerCapacities
from zen_namibia.datasets.datasets.technology.manual_planned_projects import (
    ManualPlannedProjects,
)
from zen_namibia.datasets.datasets.technology.nampower_projects import (
    NamPowerCommittedProjects,
)
from zen_namibia.datasets.datasets.technology.renewables_ninja import (
    STEPS_PER_YEAR,
    RenewablesNinja,
)
from zen_namibia.utils import (
    DATA_YEAR,
    capacity_existing_df,
    existing_vintage,
    model_years,
    profiles_by_year,
    capacity_limit_df,
    capacity_lower_limit_df,
)

# Technology in renewable_plants.csv of each element.
TECHNOLOGY = {"photovoltaics": "solar", "onshore_wind_turbine": "wind"}
# CMIP6 variable whose change scales the weather of each technology.
CLIMATE_VARIABLE = {"solar": "shortwave_radiation_sum", "wind": "wind_speed_10m_mean"}


class RenewableFleet(DatasetCollection):
    """Wind and solar per node: existing plants (renewable_plants.csv plus
    NamPower's Omburu PV unit) with capacity-weighted hourly profiles from ERA5
    weather and each plant's Renewables.ninja settings,
    committed projects, and unlimited new capacity after 2023 at
    nodes with a profile. Nodes without plants (the hydrogen sites) borrow the
    solar profile of the node in nodes.csv (profiles_from); their wind comes
    from ERA5 wind speeds at the site and a turbine power curve. Later years:
    2023 pattern scaled to the 2014-2023 mean and the CMIP6 change."""

    name = "renewable_fleet"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)
        era5 = self.data["era5_profiles"]
        missing = [f for f in self.data["manual_renewable_plants"].data["profile_file"]
                   if f not in era5]
        if missing:
            raise FileNotFoundError("Missing ERA5 weather: " + ", ".join(missing))

    def _get_data(self) -> dict[str, Dataset[Any] | DatasetCollection]:
        return {
            "manual_renewable_plants": ManualRenewablePlants(self.source_path),
            "renewables_ninja": RenewablesNinja(self.source_path),
            "era5_profiles": ERA5Profiles(self.source_path),
            "cmip6_highresmip": CMIP6HighResMIP(self.source_path),
            "nampower_capacities": NamPowerCapacities(self.source_path),
            "nampower_committed_projects": NamPowerCommittedProjects(self.source_path),
            "manual_plant_locations": ManualPlantLocations(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_planned_projects": ManualPlannedProjects(self.source_path),
        }

    def _site_wind_nodes(self, technology: str) -> list[str]:
        """Borrowing nodes whose wind profile comes from ERA5 instead."""
        if technology != "wind":
            return []
        era5 = self.data["era5_profiles"]
        return [n for n in self.data["manual_nodes"].profile_nodes() if n in era5]

    def _plants(self, technology: str, year: int) -> pd.DataFrame:
        """Plants with node, capacity and profile file (solar: plus Omburu PV)."""
        plants = self.data["manual_renewable_plants"].plants(technology)[
            ["plant", "node", "capacity_mw", "profile_file"]].copy()
        if technology == "solar":
            omburu = self.data["nampower_capacities"].capacities_in(year)
            if float(omburu["omburu_pv_mw"]) > 0:
                plants = pd.concat([plants, pd.DataFrame([{
                    "plant": "Omburu PV (NamPower)",
                    "node": self.data["manual_plant_locations"].node("omburu_pv"),
                    "capacity_mw": float(omburu["omburu_pv_mw"]),
                    "profile_file": omburu["omburu_pv_profile_file"]}])], ignore_index=True)
        plants["capacity_mw"] = plants["capacity_mw"].astype(float)
        return plants

    def existing_by_node(self, technology: str, year: int) -> dict[str, float]:
        """Existing capacity per node in a year."""
        plants = self._plants(technology, year)
        return plants.groupby("node", sort=False)["capacity_mw"].sum().to_dict()

    def _existing(self, element: Element) -> tuple[str, dict[str, float]]:
        technology = TECHNOLOGY[element.name]
        return technology, self.existing_by_node(technology, DATA_YEAR)

    def pv_model(self) -> PVModel:
        """PV model constants (assumptions)."""
        a = self.data["assumptions"]
        return PVModel(albedo=a.value("pv_albedo"), noct_c=a.value("pv_noct_c"),
                       temperature_coefficient=a.value("pv_temperature_coefficient"),
                       tracker_limit_deg=a.value("pv_tracker_limit_deg"))

    def climate_factor(self, technology: str, site: str, year: int) -> float:
        """CMIP6 change of irradiance or wind speed at a site."""
        lat, lon = self.data["era5_profiles"].location(site)
        return self.data["cmip6_highresmip"].factor(
            lat, lon, CLIMATE_VARIABLE[technology], year,
            int(self.data["assumptions"].value("cmip6_half_window_years")))

    def site_profile(self, technology: str, site: str, year: int = DATA_YEAR) -> pd.Series:
        """Hourly output of one site in a model year."""
        era5 = self.data["era5_profiles"]
        if year <= DATA_YEAR:
            return era5.capacity_factor(site, self.pv_model())
        return era5.adjusted_capacity_factor(site, self.climate_factor(technology, site, year),
                                             self.pv_model())

    def profiles(self, element: Element, year: int = DATA_YEAR) -> pd.DataFrame:
        """Hourly capacity factor per node: capacity-weighted mean of its plants.
        Rosh Pinah's node is scaled to NamPower's P50 (times the CMIP6 change after
        2023); borrowing nodes copy their source, except hydrogen-site wind; grid-region wind
        without a representative plant uses an ERA5 site (nodes.csv wind_from)."""
        technology = TECHNOLOGY[element.name]
        era5 = self.data["era5_profiles"]
        plants = self._plants(technology, DATA_YEAR)
        if plants.empty or (plants["capacity_mw"] <= 0).any():
            raise ValueError(f"{technology} plants need positive capacities")
        columns = {}
        for node, rows in plants.groupby("node", sort=False):
            weighted = sum(row.capacity_mw * self.site_profile(technology, row.profile_file, year)
                           for row in rows.itertuples()) / rows["capacity_mw"].sum()
            columns[node] = weighted
        if technology == "wind":
            node = self.data["manual_plant_locations"].node("rosh_pinah_wind")
            rows = plants[plants["node"] == node]
            target = self.data["nampower_capacities"].performance("wind_capacity_factor")
            if year > DATA_YEAR:
                # P50 is already long-term: climate change only.
                change = sum(row.capacity_mw * era5.long_term_mean(
                    row.profile_file, self.climate_factor(technology, row.profile_file, year))
                    for row in rows.itertuples()) / sum(
                    row.capacity_mw * era5.long_term_mean(row.profile_file)
                    for row in rows.itertuples())
                target *= change
            columns[node] = (columns[node] * target / float(columns[node].mean())).clip(upper=1.0)
        site_wind = self._site_wind_nodes(technology)
        for node, source in self.data["manual_nodes"].profile_nodes().items():
            columns[node] = (self.site_profile(technology, node, year)
                             if node in site_wind else columns[source])
        if technology == "wind":
            for node, site in self.data["manual_nodes"].wind_sites().items():
                columns[node] = self.site_profile(technology, site, year)
        profiles = pd.DataFrame({n: p.to_numpy() for n, p in columns.items()},
                                index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))
        if len(profiles) != STEPS_PER_YEAR:
            raise ValueError(f"{technology} profiles need 8,760 hourly values")
        return profiles

    def expandable_nodes(self, element: Element) -> list[str]:
        """Nodes with an existing plant, a borrowed profile or (wind) an ERA5 site."""
        nodes = list(self._existing(element)[1]) + list(self.data["manual_nodes"].profile_nodes())
        if TECHNOLOGY[element.name] == "wind":
            nodes += [n for n in self.data["manual_nodes"].wind_sites() if n not in nodes]
        return nodes

    def get_capacity_existing(self, element: Element) -> Attribute:
        """Listed plants as existing capacity in the data year."""
        technology, existing = self._existing(element)
        a = self.data["assumptions"]
        until = a.value("existing_fleet_in_service_until")
        vintage = existing_vintage(element, a.value("renewable_plant_lifetime"), until)
        return element.capacity_existing.set_data(
            default_value=0.0, unit=element.power_unit,
            df=capacity_existing_df(existing, vintage),
            source=cite(self, f"Existing {DATA_YEAR} {technology} fleet per node: plants in "
                              "renewable_plants.csv at their node"
                              + (", plus NamPower's Omburu PV unit (capacities.csv)"
                                 if technology == "solar" else "")
                              + f"; in service until {until:g} (vintage {vintage}).",
                        "manual_renewable_plants", "nampower_capacities", "manual_plant_locations",
                        "assumptions"),
        )

    def get_capacity_limit(self, element: Element) -> Attribute:
        """Existing fleet in the data year; unlimited later at nodes with a profile."""
        technology, existing = self._existing(element)
        nodes = self.expandable_nodes(element)
        planned = self.data["manual_planned_projects"].nodes(element.name)
        missing = sorted(set(planned) - set(nodes))
        if missing:
            raise ValueError(f"Planned {technology} projects at non-expandable nodes: {missing}")
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit,
            df=capacity_limit_df(element, existing, expandable_nodes=nodes),
            source=cite(self, f"Existing {technology} fleet per node in 2023; unlimited in "
                              "later years (assumption) at the nodes with a profile: "
                              f"{', '.join(nodes)}; zero elsewhere. Planned projects (not "
                              "forced) are within this: "
                              + ", ".join(f"{n} {mw:,.0f} MW" for n, mw in planned.items()) + ".",
                        "manual_renewable_plants", "nampower_capacities", "manual_plant_locations",
                        "manual_planned_projects"),
        )

    def get_capacity_lower_limit(self, element: Element) -> Attribute:
        """Existing fleet plus committed projects online by each year."""
        _, existing = self._existing(element)
        projects = self.data["nampower_committed_projects"]
        nodes = projects.nodes(element.name)
        outside = set(nodes).difference(self.expandable_nodes(element))
        if outside:
            raise ValueError(f"{element.name} projects at nodes without a profile: {outside}")

        def committed(node: str, year: int) -> float:
            return projects.committed_by(element.name, year, node=node)

        return element.capacity_lower_limit.set_data(
            default_value=0.0, unit=element.power_unit,
            df=capacity_lower_limit_df(element, existing, committed, nodes),
            source=cite(self, "Existing fleet per node plus committed projects online by each "
                              f"year: {projects.describe(element.name)}.",
                        "manual_renewable_plants", "nampower_capacities",
                        "nampower_committed_projects"),
        )

    def get_max_load(self, element: Element) -> Attribute:
        technology = TECHNOLOGY[element.name]
        years = model_years(element)
        by_year = {year: self.profiles(element, year) for year in years}
        profiles, variation = profiles_by_year(by_year)
        description = (f"Hourly output of the {technology} plants at each node from ERA5 "
                       "weather at the plant (Open-Meteo archive) and the plant's settings in "
                       "its Renewables.ninja file ("
                       + ("single-axis tracking or fixed tilt and orientation, system loss; "
                          "Hay-Davies transposition, NOCT cell temperature, -0.4%/K"
                          if technology == "solar" else
                          "turbine power curve from the Renewables.ninja VWF model with its farm "
                          "smoothing, hub height; ERA5 10 m and 100 m wind with a power-law shear")
                       + "), weighted by installed capacity")
        future = [year for year in years if year > DATA_YEAR]
        if future:
            description += (f"; after {DATA_YEAR}: the {DATA_YEAR} pattern scaled to the "
                            f"{FIRST_YEAR}-{DATA_YEAR} ERA5 mean and the CMIP6 change")
        if technology == "wind":
            node = self.data["manual_plant_locations"].node("rosh_pinah_wind")
            target = self.data["nampower_capacities"].performance("wind_capacity_factor")
            description += (f"; at {node} scaled to a {target:.1%} annual capacity factor "
                            "(NamPower P50 yield of the Rosh Pinah wind farm"
                            + (", times the CMIP6 change" if future else "")
                            + ")")
        site_wind = self._site_wind_nodes(technology)
        borrowed = {n: s for n, s in self.data["manual_nodes"].profile_nodes().items()
                    if n not in site_wind}
        if borrowed:
            description += "; " + ", ".join(f"{n} uses the profile of {src}"
                                            for n, src in borrowed.items())
        if site_wind:
            era5 = self.data["era5_profiles"]
            description += (f"; at {', '.join(site_wind)} (no wind plants), ERA5 wind at "
                            f"{era5.site_hub_height_m:g} m converted with the {era5.site_turbine} "
                            "power curve of the Renewables.ninja model, smoothed as in that model")
        keys = ["manual_renewable_plants", "era5_profiles", "renewables_ninja",
                "nampower_capacities", "manual_plant_locations", "manual_nodes", "assumptions"]
        if future:
            keys.append("cmip6_highresmip")
        return element.max_load.set_data(
            default_value=float(profiles.to_numpy().mean()), unit="1", df=profiles,
            yearly_variations_df=variation,
            source=cite(self, description + ".", *keys),
        )
