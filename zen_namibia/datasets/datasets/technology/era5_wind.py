"""Turbine power curves of the Renewables.ninja VWF model, with its farm smoothing."""
from __future__ import annotations

from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd

POWER_CURVES = Path("03-technology") / "era5_wind" / "power_curves.csv"


def load_power_curves(path: Path) -> pd.DataFrame:
    """Turbine power curves (fraction of rated power) by wind speed; one column per
    turbine, named as in the Renewables.ninja VWF model (e.g. Vestas.V112.3300)."""
    curves = pd.read_csv(path, comment="#")
    if "speed" not in curves or not curves["speed"].is_monotonic_increasing:
        raise ValueError(f"{path.name} needs an increasing speed column")
    values = curves.drop(columns="speed")
    if (values < 0).any().any() or (values > 1).any().any():
        raise ValueError(f"{path.name}: power must be a fraction of rated power")
    return curves


def smoothed_curve(speed: np.ndarray, power: np.ndarray) -> np.ndarray:
    """Power curve convolved with a Gaussian of standard deviation 0.6 + 0.2 v m/s,
    the farm-level smoothing of the Renewables.ninja model (spread of wind speeds
    across a farm)."""
    smoothed = np.empty_like(power, dtype=float)
    for i, v in enumerate(speed):
        weight = np.exp(-0.5 * ((speed - v) / (0.6 + 0.2 * v)) ** 2)
        smoothed[i] = (weight * power).sum() / weight.sum()
    return smoothed


@cache
def smoothed_power_curve(path: Path, turbine: str) -> tuple[np.ndarray, np.ndarray]:
    """Speeds and smoothed power of one turbine (read and smoothed once)."""
    curves = load_power_curves(path)
    if turbine not in curves:
        raise KeyError(f"No power curve for {turbine}")
    speed = curves["speed"].to_numpy(float)
    return speed, smoothed_curve(speed, curves[turbine].to_numpy(float))


def turbine_output(wind_speed: np.ndarray, path: Path, turbine: str) -> np.ndarray:
    """Hourly output as a fraction of rated power: smoothed curve at hub wind speed."""
    speed, power = smoothed_power_curve(path, turbine)
    return np.clip(np.interp(wind_speed, speed, power, right=0.0), 0.0, 1.0)
