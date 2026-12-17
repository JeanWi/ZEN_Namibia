from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets.technology.era5_wind import (
    POWER_CURVES,
    turbine_output,
)
from zen_namibia.datasets.datasets.technology.renewables_ninja import ninja_params
from zen_namibia.utils import DATA_YEAR, STEPS_PER_YEAR

FIRST_YEAR = 2014  # start of the long-term record
# Weather scaled for future years.
SCALED = {
    "pv": ["shortwave_radiation", "direct_normal_irradiance", "diffuse_radiation"],
    "wind": ["wind_speed_10m", "wind_speed_100m"],
}
SOLAR_CONSTANT = 1367.0  # W/m2


def solar_position(time: pd.DatetimeIndex, lat: float, lon: float
                   ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Zenith and azimuth (degrees, azimuth clockwise from north) and
    extraterrestrial normal irradiance (W/m2) at UTC times (NOAA approximation)."""
    doy = time.dayofyear.to_numpy()
    hour = (time.hour + time.minute / 60.0).to_numpy()
    g = 2 * np.pi / 365.0 * (doy - 1 + (hour - 12) / 24.0)
    eqtime = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g)
                       - 0.014615 * np.cos(2 * g) - 0.040849 * np.sin(2 * g))
    decl = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g)
            - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g)
            - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    hour_angle = np.radians((hour * 60.0 + eqtime + 4.0 * lon) / 4.0 - 180.0)
    phi = np.radians(lat)
    cos_zen = np.sin(phi) * np.sin(decl) + np.cos(phi) * np.cos(decl) * np.cos(hour_angle)
    zenith = np.degrees(np.arccos(np.clip(cos_zen, -1, 1)))
    azimuth = (np.degrees(np.arctan2(np.sin(hour_angle),
                                     np.cos(hour_angle) * np.sin(phi)
                                     - np.tan(decl) * np.cos(phi))) + 180.0) % 360.0
    e0 = SOLAR_CONSTANT * (1.00011 + 0.034221 * np.cos(g) + 0.00128 * np.sin(g)
                           + 0.000719 * np.cos(2 * g) + 0.000077 * np.sin(2 * g))
    return zenith, azimuth, e0


def _unit(azimuth_deg: float, elevation_deg: float) -> np.ndarray:
    """East-north-up unit vector from azimuth (clockwise from north) and elevation."""
    az, el = np.radians(azimuth_deg), np.radians(elevation_deg)
    return np.array([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)])


@dataclass(frozen=True)
class PVModel:
    """PV model constants (assumptions, typical crystalline-silicon values)."""

    albedo: float  # ground reflectance
    noct_c: float  # nominal operating cell temperature, degC
    temperature_coefficient: float  # power change per K above 25 degC
    tracker_limit_deg: float  # maximum rotation of single-axis trackers


def pv_output(weather: pd.DataFrame, lat: float, lon: float, tracking: bool,
              tilt: float, azim: float, system_loss: float, model: PVModel) -> np.ndarray:
    """Hourly PV output as a fraction of capacity, with the Renewables.ninja
    (GSEE) orientation convention: ``azim`` 180 faces the equator, 0 the pole.
    Fixed panels are tilted by ``tilt`` towards that direction. Single-axis
    trackers rotate about an axis tilted by ``tilt``, its raised end away from
    that direction, to face the sun (no backtracking, at most the tracker limit).
    Hay-Davies transposition of ERA5 direct and diffuse irradiance, NOCT cell
    temperature, a linear temperature coefficient and the plant's system loss."""
    time = pd.DatetimeIndex(weather["time"]) + pd.Timedelta(minutes=30)  # mid-hour
    zenith, sun_az, e0 = solar_position(time, lat, lon)
    zr, ar = np.radians(zenith), np.radians(sun_az)
    sun = np.stack([np.sin(zr) * np.sin(ar), np.sin(zr) * np.cos(ar), np.cos(zr)])
    facing = ((0.0 if lat < 0 else 180.0) + azim - 180.0) % 360.0
    # Panel normal at rest: tilted by ``tilt`` towards ``facing``.
    normal0 = _unit(facing, 90.0 - tilt)
    if tracking:
        axis = _unit(facing + 180.0, tilt)  # perpendicular to normal0
        side = np.cross(axis, normal0)
        rotation = np.arctan2(side @ sun, normal0 @ sun)
        limit = np.radians(model.tracker_limit_deg)
        rotation = np.clip(rotation, -limit, limit)
        normal = (normal0[:, None] * np.cos(rotation) + side[:, None] * np.sin(rotation))
    else:
        normal = np.repeat(normal0[:, None], len(zenith), axis=1)
    cos_aoi = (normal * sun).sum(axis=0)
    br = np.arccos(np.clip(normal[2], -1.0, 1.0))
    up = zenith < 88.0
    dni = np.where(up, weather["direct_normal_irradiance"].to_numpy(float), 0.0)
    dhi = np.where(up, weather["diffuse_radiation"].to_numpy(float), 0.0)
    ghi = np.where(up, weather["shortwave_radiation"].to_numpy(float), 0.0)
    anisotropy = np.clip(dni / e0, 0.0, 1.0)
    rb = np.maximum(cos_aoi, 0.0) / np.maximum(np.cos(zr), np.cos(np.radians(88.0)))
    sky = dhi * (anisotropy * rb + (1 - anisotropy) * (1 + np.cos(br)) / 2)
    ground = ghi * model.albedo * (1 - np.cos(br)) / 2
    poa = np.maximum(dni * np.maximum(cos_aoi, 0.0) + sky + ground, 0.0)
    noct_rise = (model.noct_c - 20.0) / 800.0  # K per W/m2
    cell = weather["temperature_2m"].to_numpy(float) + noct_rise * poa
    power = poa / 1000.0 * (1 + model.temperature_coefficient * (cell - 25.0)) * (1 - system_loss)
    return np.clip(power, 0.0, 1.0)


def hub_wind_speed(weather: pd.DataFrame, height: float) -> np.ndarray:
    """Wind speed at hub height from ERA5 10 m and 100 m speeds: power law with
    the hourly shear exponent of the two levels (0 to 0.5; 1/7 in calm hours)."""
    v10 = weather["wind_speed_10m"].to_numpy(float)
    v100 = weather["wind_speed_100m"].to_numpy(float)
    valid = (v10 > 0.5) & (v100 > 0.5)
    alpha = np.where(valid, np.log(np.where(valid, v100 / np.where(valid, v10, 1), 1))
                     / np.log(10.0), 1 / 7)
    alpha = np.clip(alpha, 0.0, 0.5)
    return v100 * (height / 100.0) ** alpha


class ERA5Profiles(Dataset[dict]):
    """ERA5 weather per site: 2023 in era5/, 2014-2022 in era5_historical/.
    Output uses each Renewables.ninja file's plant settings (hydrogen sites: a
    V112 at 100 m)."""

    name = "era5_profiles"
    site_turbine = "Vestas V112-3.3 MW"
    site_curve = "Vestas.V112.3300"
    site_hub_height_m = 100.0
    hydro_site = "weather_ruacana_2023.csv"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="The ERA5 global reanalysis",
            author=["Hersbach, H.", "Bell, B.", "Berrisford, P.", "et al."],
            publication="Quarterly Journal of the Royal Meteorological Society",
            publication_year=2020,
            url="https://open-meteo.com/en/docs/historical-weather-api",
            doi="10.1002/qj.3803",
            note=(
                "Hourly 2014-2023 ERA5 irradiance, temperature, wind at 10 and 100 m and "
                "precipitation from the Open-Meteo Historical Weather API (models=era5, "
                "CC BY 4.0); plant settings from the Renewables.ninja files; turbine power "
                "curves from the Renewables.ninja VWF model"
            ),
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "era5"

    @property
    def historical_path(self) -> Path:
        return self.source_path / "03-technology" / "era5_historical"

    def _set_data(self) -> dict:
        reference = {}
        expected = pd.date_range(f"{DATA_YEAR}-01-01 00:00", periods=STEPS_PER_YEAR, freq="h")
        for path in sorted(self.path.glob("*.csv")):
            weather = pd.read_csv(path, comment="#", parse_dates=["time"]).set_index("time")
            if not weather.index.equals(expected):
                raise ValueError(f"{path.name} must hold hourly UTC data for {DATA_YEAR}")
            if weather.isna().any().any():
                raise ValueError(f"{path.name} has missing values")
            site = path.stem[len("site_"):] if path.name.startswith("site_") else path.name
            reference[site] = weather
        if not reference:
            raise FileNotFoundError(f"No ERA5 weather files in {self.path}")
        sites = pd.read_csv(self.historical_path / "sites.csv", comment="#").set_index("site")
        if sites.index.duplicated().any() or set(sites.index) != set(reference):
            raise ValueError("era5_historical/sites.csv must list each site of era5/ once")
        end = pd.Timestamp(f"{DATA_YEAR - 1}-12-31 23:00")
        history = {}
        for lat, lon in sites[["lat", "lon"]].drop_duplicates().itertuples(index=False):
            cell = _cell_name(lat, lon)
            data = pd.read_csv(self.historical_path / "cells" / f"{cell}.csv.gz", comment="#",
                               parse_dates=["time"]).set_index("time")
            if (data.index[0] > pd.Timestamp(f"{FIRST_YEAR}-01-01")
                    or not data.index.equals(pd.date_range(data.index[0], end, freq="h"))):
                raise ValueError(f"ERA5 cell {cell} must be hourly UTC from {FIRST_YEAR} "
                                 f"to {DATA_YEAR - 1}")
            if data.isna().any().any():
                raise ValueError(f"ERA5 cell {cell} has missing values")
            history[cell] = data
        # zen-creator allows only data frames, so flat keys.
        return {"sites": sites,
                **{f"{DATA_YEAR}:{site}": data for site, data in reference.items()},
                **{f"history:{cell}": data for cell, data in history.items()}}

    def _reference(self, site: str) -> pd.DataFrame:
        return self.data[f"{DATA_YEAR}:{site}"]

    def _history(self, site: str) -> pd.DataFrame:
        return self.data[f"history:{_cell_name(*self.location(site))}"]

    def __contains__(self, site: str) -> bool:
        return f"{DATA_YEAR}:{site}" in self.data

    def location(self, site: str) -> tuple[float, float]:
        """Latitude and longitude of the ERA5 grid cell of a site."""
        if site not in self:
            raise FileNotFoundError(f"No ERA5 weather for {site} in {self.path}")
        row = self.data["sites"].loc[site]
        return float(row["lat"]), float(row["lon"])

    def weather(self, site: str, first_year: int = FIRST_YEAR,
                last_year: int = DATA_YEAR) -> pd.DataFrame:
        """Hourly weather of a site in whole calendar years."""
        if site not in self:
            raise FileNotFoundError(f"No ERA5 weather for {site} in {self.path}")
        reference = self._reference(site)
        parts = []
        if first_year < DATA_YEAR:
            history = self._history(site)
            parts.append(history.loc[f"{first_year}-01-01":f"{last_year}-12-31 23:00",
                                     reference.columns])
        if last_year >= DATA_YEAR:
            parts.append(reference)
        return pd.concat(parts)

    @property
    def _ninja_path(self) -> Path:
        return self.source_path / "03-technology" / "renewables_ninja"

    @lru_cache(maxsize=None)
    def _settings(self, site: str) -> dict:
        """Renewables.ninja plant settings, or the hydrogen-site turbine."""
        if site.startswith(("pv_", "wind_")):
            params = ninja_params(self._ninja_path / site)
            params["kind"] = site.split("_")[0]
            return params
        lat, lon = self.location(site)
        return {"kind": "wind", "lat": lat, "lon": lon,
                "turbine": self.site_curve, "height": self.site_hub_height_m}

    def output(self, site: str, factor: float = 1.0, first_year: int = DATA_YEAR,
               last_year: int = DATA_YEAR, pv: PVModel | None = None) -> np.ndarray:
        """Hourly output (0-1), irradiance or wind speed times ``factor``; PV sites
        need the PV model constants ``pv``."""
        params = self._settings(site)
        weather = self.weather(site, first_year, last_year).copy()
        weather[SCALED[params["kind"]]] *= factor
        weather = weather.reset_index()
        if params["kind"] == "pv":
            if pv is None:
                raise ValueError(f"{site}: PV output needs the PV model constants")
            return pv_output(weather, float(params["lat"]), float(params["lon"]),
                             tracking=str(params["tracking"]) != "0",
                             tilt=float(params.get("tilt", 0)),
                             azim=float(params.get("azim", 180)),
                             system_loss=float(params.get("system_loss", 0.1)), model=pv)
        turbine = str(params["turbine"]).replace(" ", ".")
        return turbine_output(hub_wind_speed(weather, float(params["height"])),
                              self.source_path / POWER_CURVES, turbine)

    def capacity_factor(self, site: str, pv: PVModel | None = None) -> pd.Series:
        """Hourly 2023 output (0-1)."""
        values = self.output(site, pv=pv)
        if len(values) != STEPS_PER_YEAR:
            raise ValueError(f"{site}: {DATA_YEAR} must have {STEPS_PER_YEAR} hours")
        return pd.Series(values)

    @lru_cache(maxsize=None)
    def annual_capacity_factors(self, site: str, factor: float = 1.0,
                                pv: PVModel | None = None) -> pd.Series:
        """Mean output per year 2014-2023."""
        weather = self.weather(site)
        values = pd.Series(self.output(site, factor, FIRST_YEAR, DATA_YEAR, pv),
                           index=weather.index)
        return values.groupby(values.index.year).mean()

    def long_term_mean(self, site: str, factor: float = 1.0, pv: PVModel | None = None) -> float:
        """Mean of the annual capacity factors 2014-2023."""
        return float(self.annual_capacity_factors(site, factor, pv).mean())

    @lru_cache(maxsize=None)
    def adjusted_capacity_factor(self, site: str, climate_factor: float = 1.0,
                                 pv: PVModel | None = None) -> pd.Series:
        """2023 hourly output, weather scaled to the 2014-2023 mean output under
        ``climate_factor``."""
        target = self.long_term_mean(site, climate_factor, pv)
        low, high = 0.5, 2.0
        for _ in range(40):
            middle = (low + high) / 2.0
            if self.output(site, middle, pv=pv).mean() < target:
                low = middle
            else:
                high = middle
        return pd.Series(self.output(site, (low + high) / 2.0, pv=pv))

    def precipitation(self, first_year: int | None = None,
                      last_year: int = DATA_YEAR) -> pd.Series:
        """Hourly precipitation near Ruacana (mm/h)."""
        site = self.hydro_site
        rainfall = pd.concat([self._history(site)["precipitation"],
                              self._reference(site)["precipitation"]])
        if first_year is not None:
            rainfall = rainfall.loc[f"{first_year}-01-01":]
        rainfall = rainfall.loc[:f"{last_year}-12-31 23:00"]
        if (rainfall < 0).any():
            raise ValueError("Hydro weather precipitation must be non-negative")
        return rainfall


def _cell_name(lat: float, lon: float) -> str:
    return f"{float(lat):.2f}_{float(lon):.2f}"
