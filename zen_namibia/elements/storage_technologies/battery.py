from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from zen_creator import Model

from zen_creator import Attribute, StorageTechnology

from zen_namibia.datasets.dataset_collections.technology_costs import TechnologyCosts
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.technology.nampower_projects import (
    NamPowerCommittedProjects,
)
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes


class Battery(StorageTechnology):
    """Lithium-ion batteries like the Omburu BESS (51 MW / 51 MWh, 2026): 1-8 h
    duration, cost split into power and energy."""

    name: str = "battery"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_reference_carrier(self) -> Attribute:
        return Attribute(name="reference_carrier", default_value=["electricity"], element=self)

    def _set_lifetime(self) -> Attribute:
        return ZENNamibiaAssumptions(self.source_path).get_lifetime(self, "battery_lifetime")

    def _set_efficiency_charge(self) -> Attribute:
        return ZENNamibiaAssumptions(self.source_path).get_storage_efficiency(
            self, "efficiency_charge", "battery_round_trip_efficiency")

    def _set_efficiency_discharge(self) -> Attribute:
        return ZENNamibiaAssumptions(self.source_path).get_storage_efficiency(
            self, "efficiency_discharge", "battery_round_trip_efficiency")

    def _set_energy_to_power_ratio_min(self) -> Attribute:
        return NamPowerCommittedProjects(self.source_path).get_energy_to_power_ratio(self, "min")

    def _set_energy_to_power_ratio_max(self) -> Attribute:
        return ZENNamibiaAssumptions(self.source_path).get_attribute(
            self, "energy_to_power_ratio_max", "battery_max_duration", unit="h")

    def _set_capacity_limit(self) -> Attribute:
        """At the grid regions and at the hydrogen sites."""
        return ManualNodes(self.source_path).get_new_technology_capacity_limit(self, where="namibia")

    def _set_capacity_limit_energy(self) -> Attribute:
        return ManualNodes(self.source_path).get_new_technology_capacity_limit(
            self, where="namibia", energy=True)

    def _set_capacity_lower_limit(self) -> Attribute:
        return NamPowerCommittedProjects(self.source_path).get_capacity_lower_limit(self)

    def _set_capacity_lower_limit_energy(self) -> Attribute:
        return NamPowerCommittedProjects(self.source_path).get_capacity_lower_limit(
            self, energy=True)

    def _set_capex_specific_storage(self) -> Attribute:
        """Power part (53.5%) of Omburu BESS's N$500 m for 51 MW / 51 MWh."""
        return TechnologyCosts(self.source_path).get_capex_specific_storage(self)

    def _set_capex_specific_storage_energy(self) -> Attribute:
        """Energy part (46.5%) of Omburu BESS's N$500 m."""
        return TechnologyCosts(self.source_path).get_capex_specific_storage_energy(self)

    def _set_opex_specific_fixed(self) -> Attribute:
        return TechnologyCosts(self.source_path).get_opex_specific_fixed(self)

    def _set_opex_specific_fixed_energy(self) -> Attribute:
        return TechnologyCosts(self.source_path).get_opex_specific_fixed_energy(self)
