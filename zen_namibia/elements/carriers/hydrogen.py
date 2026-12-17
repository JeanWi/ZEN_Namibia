from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from zen_creator import Model

from zen_creator import Attribute, Carrier

from zen_namibia.datasets.dataset_collections.hydrogen_demand import HydrogenDemand


class Hydrogen(Carrier):
    """Green hydrogen (MW, LHV) at the coastal sites: a flat demand, or (export
    runs) sold at a fixed price; not importable."""

    name: str = "hydrogen"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_demand(self) -> Attribute:
        return HydrogenDemand(self.source_path).get_demand(self)

    def _set_availability_export(self) -> Attribute:
        return HydrogenDemand(self.source_path).get_availability_export(self)

    def _set_availability_export_yearly(self) -> Attribute:
        return HydrogenDemand(self.source_path).get_availability_export_yearly(self)

    def _set_price_export(self) -> Attribute:
        return HydrogenDemand(self.source_path).get_price_export(self)
