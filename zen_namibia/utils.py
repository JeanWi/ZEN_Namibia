"""Helpers that build ZEN-garden data frames from the model years.

Calibration: reference year DATA_YEAR (2023), the fleet as it was, no investment.
Planning: model years after DATA_YEAR, with investment; the DATA_YEAR fleet is
existing capacity and committed projects are minimum capacities once online.
All hourly data and the existing fleet are for DATA_YEAR.
"""
from __future__ import annotations

from math import inf
from typing import Callable, Iterable, Mapping

import pandas as pd
from zen_creator import Element

# Year of the hourly data and of the existing fleet.
DATA_YEAR = 2023
STEPS_PER_YEAR = 8760  # hours per year


def model_years(element: Element) -> list[int]:
    """Reference year plus interval steps."""
    system = element.config.system
    return [
        system.reference_year + i * system.interval_between_years
        for i in range(system.optimized_years)
    ]


def investment_years(element: Element) -> list[int]:
    """Model years after DATA_YEAR, in which new capacity may be built."""
    return [year for year in model_years(element) if year > DATA_YEAR]


def _ordered(*node_lists: Iterable[str]) -> list[str]:
    """Union of node lists, in order of first appearance."""
    return list(dict.fromkeys(node for nodes in node_lists for node in nodes))


def existing_vintage(element: Element, lifetime: float, in_service_until: float) -> int:
    """Build year that keeps the 2023 fleet until ``in_service_until``, no later
    than the first model year (ZEN-garden's remaining lifetime counts from it)."""
    return int(min(in_service_until - lifetime, model_years(element)[0]))


def capacity_existing_df(capacity_by_node: Mapping[str, float], year: int = DATA_YEAR,
                         name: str = "capacity_existing") -> pd.DataFrame | None:
    """Existing capacity per node as one vintage built in ``year``; None if empty."""
    rows = {node: mw for node, mw in capacity_by_node.items() if mw > 0}
    if not rows:
        return None
    return pd.DataFrame(
        {name: list(rows.values())},
        index=pd.MultiIndex.from_tuples(
            [(node, year) for node in rows], names=["node", "year_construction"]),
    )


def capacity_limit_df(element: Element, existing_by_node: Mapping[str, float],
                      expandable_nodes: Iterable[str] = (),
                      name: str = "capacity_limit") -> pd.DataFrame:
    """Unlimited at expandable nodes in investment years, otherwise the existing
    capacity; unlisted nodes take the default of zero."""
    invest = set(investment_years(element))
    expandable = set(expandable_nodes)
    nodes = _ordered(existing_by_node, expandable_nodes)
    rows = {
        (node, year): (inf if year in invest and node in expandable
                       else existing_by_node.get(node, 0.0))
        for node in nodes for year in model_years(element)
    }
    return pd.DataFrame(
        {name: list(rows.values())},
        index=pd.MultiIndex.from_tuples(list(rows), names=["node", "year"]),
    )


def capacity_lower_limit_df(element: Element, existing_by_node: Mapping[str, float],
                            committed_by: Callable[[str, int], float],
                            nodes: Iterable[str],
                            name: str = "capacity_lower_limit") -> pd.DataFrame | None:
    """Existing capacity plus committed_by(node, year) MW in each investment year;
    None in a calibration run."""
    years = investment_years(element)
    if not years:
        return None
    rows = {(node, year): existing_by_node.get(node, 0.0) + committed_by(node, year)
            for node in _ordered(existing_by_node, nodes) for year in years}
    return pd.DataFrame(
        {name: list(rows.values())},
        index=pd.MultiIndex.from_tuples(list(rows), names=["node", "year"]),
    )


# Costs as sourced apply up to this year; later model years follow the IEA's
# projected cost decline from it (zen_namibia/datasets/datasets/technology/
# iea_weo_cost_projections.py).
COST_BASE_YEAR = 2030


def cost_by_year_df(element: Element, base_value: float,
                    factor: Callable[[int, int], float], name: str) -> pd.DataFrame:
    """Cost per model year: ``base_value`` up to COST_BASE_YEAR, then
    ``base_value x factor(year, COST_BASE_YEAR)``."""
    years = model_years(element)
    return pd.DataFrame(
        {name: [base_value * (factor(year, COST_BASE_YEAR) if year > COST_BASE_YEAR else 1.0)
                for year in years]},
        index=pd.Index(years, name="year"),
    )


def profiles_by_year(by_year: Mapping[int, pd.DataFrame]
                     ) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    """One profile per node (its year with the highest mean) and yearly factors
    <= 1 for the other years; no factors with one year."""
    years = list(by_year)
    if len(years) == 1:
        return by_year[years[0]], None
    means = pd.DataFrame({year: profile.mean() for year, profile in by_year.items()})
    best = means.idxmax(axis=1)
    base = pd.DataFrame({node: by_year[best[node]][node] for node in means.index})
    top = means.max(axis=1).where(lambda m: m > 0, 1.0)
    variation = means.div(top, axis=0).T
    variation.index.name = "year"
    return base, variation
