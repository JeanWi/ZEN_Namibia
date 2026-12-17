from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from zen_creator import Model

from zen_creator import Attribute, ConversionTechnology

from zen_namibia.datasets.dataset_collections.baynes_hydro import BaynesHydro
from zen_namibia.datasets.dataset_collections.hydro_availability import HydroAvailability
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)


class BaynesHydroTurbine(ConversionTechnology):
    """Baynes hydropower on the Kunene: Namibia's share in the North, committed from
    the first model year after commissioning."""

    name: str = "baynes_hydro_turbine"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_reference_carrier(self) -> Attribute:
        return Attribute(name="reference_carrier", default_value=["electricity"], element=self)

    def _set_input_carrier(self) -> Attribute:
        """No input carrier: the river flow is represented by max_load."""
        return Attribute(name="input_carrier", default_value=[], element=self)

    def _set_output_carrier(self) -> Attribute:
        return Attribute(name="output_carrier", default_value=["electricity"], element=self)

    def _set_lifetime(self) -> Attribute:
        return ZENNamibiaAssumptions(self.source_path).get_lifetime(self, "baynes_lifetime")

    def _set_conversion_factor(self) -> Attribute:
        return self.conversion_factor

    def _set_capacity_lower_limit(self) -> Attribute:
        return BaynesHydro(self.source_path).get_capacity_limit(self, lower=True)

    def _set_capacity_limit(self) -> Attribute:
        return BaynesHydro(self.source_path).get_capacity_limit(self)

    def _set_capex_specific_conversion(self) -> Attribute:
        return BaynesHydro(self.source_path).get_capex_specific_conversion(self)

    def _set_opex_specific_fixed(self) -> Attribute:
        return BaynesHydro(self.source_path).get_opex_specific_fixed(self)

    def _set_max_load(self) -> Attribute:
        return HydroAvailability(self.source_path).get_baynes_max_load(self)
