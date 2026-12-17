from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.dataset_collections.monetary_conversion import MonetaryConversion
from zen_namibia.datasets.datasets.carrier.nampower import NamPowerPrices, NamPowerTrade
from zen_namibia.datasets.datasets.carrier.manual_import_contracts import ManualImportContracts
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR
from zen_namibia.datasets.datasets.carrier.sapp import TOU_COLUMNS, SAPPMarketPrices
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.technology.manual_interconnectors import (
    ManualPlannedInterconnectors,
)
from zen_namibia.datasets.datasets.technology.sapp import SAPPTransferLimits
from zen_namibia.utils import DATA_YEAR, model_years


class ElectricityTrade(DatasetCollection):
    """Imports and exports where the interconnectors land, without neighbour nodes:
    the South (Eskom, SAPP market) at the hourly SAPP time-of-use price, the only
    exporting node, up to the SAPP transfer limit; the North (ZESCO, ZPC via
    Zambia) at NamPower's average import price, up to the contracts and the line."""

    name = "electricity_trade"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "sapp_market_prices": SAPPMarketPrices(self.source_path),
            "nampower_prices": NamPowerPrices(self.source_path),
            "nampower_trade": NamPowerTrade(self.source_path),
            "manual_import_contracts": ManualImportContracts(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "sapp_transfer_limits": SAPPTransferLimits(self.source_path),
            "manual_planned_interconnectors": ManualPlannedInterconnectors(self.source_path),
            "monetary_conversion": MonetaryConversion(self.source_path),
        }

    @property
    def _nodes(self) -> ManualNodes:
        return self.data["manual_nodes"]

    def import_limits(self, year: int = DATA_YEAR) -> dict[str, float]:
        """Hourly import limit (MW) in a year: the SAPP node at its border lines;
        contract nodes, per line, the smaller of the capped contracts on it and the
        line (lines and contracts in service by ``year``)."""
        namibian = self._nodes.namibian_nodes()
        lines = self.data["sapp_transfer_limits"].node_limits(namibian).add(
            self.data["manual_planned_interconnectors"].node_limits(namibian, year),
            fill_value=0.0)
        caps = self.data["manual_import_contracts"].import_caps_mw(year)
        sapp = self._nodes.sapp_market_node()
        limits = {sapp: float(lines.loc[sapp].sum())}
        for node in self._nodes.contract_nodes():
            limits[node] = float(sum(min(mw, lines.get((node, line), 0.0))
                                     for (n, line), mw in caps.items() if n == node))
        return limits

    def contract_price(self) -> float:
        """NamPower's average import price (EUR/MWh), for the ZESCO and ZPC contracts."""
        nad = self.data["nampower_prices"].value("electricity_import_price")
        return self.data["monetary_conversion"].nad_to_euro(nad)

    def sapp_price(self, year: int) -> np.ndarray:
        """Hourly SAPP time-of-use price in euros, at each month's ECB rate."""
        sapp = self.data["sapp_market_prices"]
        usd_per_eur = self.data["monetary_conversion"].monthly_usd_per_eur(year)
        monthly = {period: sapp.monthly_usd_per_mwh(year, period) / usd_per_eur
                   for period in TOU_COLUMNS}
        return sapp.hourly_from_monthly(year, monthly)

    def _hourly(self, attr: Attribute, default: float, unit: str,
                by_node: dict[str, np.ndarray | float], source) -> Attribute:
        df = pd.DataFrame(
            {node: np.ones(STEPS_PER_YEAR) * values for node, values in by_node.items()},
            index=pd.RangeIndex(STEPS_PER_YEAR, name="time"),
        )
        return attr.set_data(default_value=default, unit=unit, df=df, source=source)

    def get_price_import(self, element: Element) -> Attribute:
        sapp_node = self._nodes.sapp_market_node()
        return self._hourly(
            element.price_import, self.contract_price(), f"Euro/({element.power_unit}*h)",
            {sapp_node: self.sapp_price(DATA_YEAR)},
            cite(self, f"{sapp_node}: SAPP day-ahead monthly price of each hour's time-of-use "
                       "period (Eskom Megaflex hours), at the ECB monthly USD/EUR rate. "
                       f"{', '.join(self._nodes.contract_nodes())} (ZESCO, ZPC): NamPower's "
                       "average import price (contract prices unpublished), at the 2023 Bank "
                       "of Namibia N$/EUR rate.",
                 "sapp_market_prices", "nampower_prices", "manual_nodes", "monetary_conversion"),
        )

    def get_price_export(self, element: Element) -> Attribute:
        """Hourly SAPP price, capped at the contract import price so contract
        imports cannot be resold into SAPP."""
        sapp_node = self._nodes.sapp_market_node()
        export = np.minimum(self.sapp_price(DATA_YEAR), self.contract_price())
        return self._hourly(
            element.price_export, 0.0, f"Euro/({element.power_unit}*h)", {sapp_node: export},
            cite(self, f"Exports at {sapp_node}: hourly SAPP price, capped at NamPower's "
                       "average import price so contract imports are not resold.",
                 "sapp_market_prices", "nampower_prices", "manual_nodes", "monetary_conversion"),
        )

    def get_availability_import(self, element: Element) -> Attribute:
        """Imports only where the interconnectors land, capped (import_limits) per
        model year."""
        years = model_years(element)
        by_year = {y: self.import_limits(y) for y in years}
        first = by_year[years[0]]
        variation = None
        if len(years) > 1:
            variation = pd.DataFrame(
                {n: [by_year[y][n] / first[n] if first[n] else 1.0 for y in years] for n in first},
                index=pd.Index(years, name="year"))
        df = pd.DataFrame({n: np.full(STEPS_PER_YEAR, v) for n, v in first.items()},
                          index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))
        return element.availability_import.set_data(
            default_value=0.0, unit=element.power_unit, df=df, yearly_variations_df=variation,
            source=cite(self, "Imports only where the interconnectors land: "
                       + "; ".join(f"{y}: " + ", ".join(f"{n} {v:,.0f} MW" for n, v in l.items())
                                   for y, l in by_year.items())
                       + ". South: the SAPP transfer limit of the South African lines. North: "
                         "per line, the smaller of its capped contracts and its limit (ZESCO "
                         "and ZPC on the Zambezi link; Angola on the planned ANNA link, at the "
                         "same price). None elsewhere.",
                 "manual_import_contracts", "sapp_transfer_limits",
                 "manual_planned_interconnectors", "manual_nodes"),
        )

    def get_availability_export(self, element: Element) -> Attribute:
        """Only the SAPP node exports (NamPower's exports are SAPP sales), up to
        the SAPP transfer limit."""
        sapp_node = self._nodes.sapp_market_node()
        limit = self.import_limits()[sapp_node]
        return self._hourly(
            element.availability_export, 0.0, element.power_unit, {sapp_node: limit},
            cite(self, f"Exports only at {sapp_node} (NamPower's exports are SAPP market "
                       f"sales), up to the {limit:,.0f} MW SAPP transfer limit.",
                 "sapp_transfer_limits", "manual_nodes"),
        )

    def get_availability_export_yearly(self, element: Element) -> Attribute:
        return self.data["nampower_trade"].get_availability_export_yearly(
            element, self._nodes.sapp_market_node())
