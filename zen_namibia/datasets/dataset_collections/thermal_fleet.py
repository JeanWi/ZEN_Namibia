from __future__ import annotations

from pathlib import Path

from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_plant_locations import (
    ManualPlantLocations,
)
from zen_namibia.datasets.datasets.technology.nampower import (
    PLANT_COLUMNS,
    PLANTS,
    NamPowerCapacities,
)
from zen_namibia.datasets.datasets.technology.nirp import NIRP2022
from zen_namibia.utils import (
    DATA_YEAR, capacity_existing_df, capacity_limit_df, existing_vintage,
)


class ThermalFleet(DatasetCollection):
    """NamPower's non-expandable plants (Van Eck, Anixas I, Ruacana): installed
    capacity at their node and the share they can deliver."""

    name = "thermal_fleet"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "nampower_capacities": NamPowerCapacities(self.source_path),
            "nirp_2022": NIRP2022(self.source_path),
            "manual_plant_locations": ManualPlantLocations(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
        }

    def _capacity_by_node(self, element: Element) -> dict[str, float]:
        node = self.data["manual_plant_locations"].node(PLANTS[element.name])
        return {node: self.data["nampower_capacities"].plant_capacity(element)}

    def in_service_until(self, element: Element) -> float:
        """Van Eck retires earlier; the other plants run through the horizon."""
        a = self.data["assumptions"]
        if element.name == "coal_steam_turbine":
            return a.value("van_eck_in_service_until")
        return a.value("existing_fleet_in_service_until")

    def get_capacity_existing(self, element: Element) -> Attribute:
        a = self.data["assumptions"]
        until = self.in_service_until(element)
        vintage = existing_vintage(element, a.value("existing_plant_lifetime"), until)
        (node, mw), = self._capacity_by_node(element).items()
        return element.capacity_existing.set_data(
            default_value=0.0, unit=element.power_unit,
            df=capacity_existing_df({node: mw}, vintage),
            source=cite(self, f"Installed capacity in {DATA_YEAR} ({PLANT_COLUMNS[element.name]} "
                              f"in capacities.csv, {mw:g} MW) at {node}, in service until "
                              f"{until:g} (vintage {vintage}).",
                        "nampower_capacities", "manual_plant_locations", "assumptions"),
        )

    def get_capacity_limit(self, element: Element) -> Attribute:
        """Capped at the existing plant at its node, zero elsewhere."""
        until = self.in_service_until(element)
        df = capacity_limit_df(element, self._capacity_by_node(element))
        df.loc[df.index.get_level_values("year") >= until, "capacity_limit"] = 0.0
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit, df=df,
            source=cite(self, f"Installed capacity until {until:g} (not expandable, not "
                              "rebuilt); zero at other nodes.",
                        "nampower_capacities", "manual_plant_locations", "assumptions"),
        )

    def get_max_load(self, element: Element) -> Attribute:
        capacities = self.data["nampower_capacities"]
        if element.name == "coal_steam_turbine":
            return capacities.get_max_load_van_eck(element)
        if element.name != "anixas_i":
            raise KeyError(f"No availability for {element.name}")
        nameplate = capacities.plant_capacity(element)
        net = self.data["nirp_2022"].value("anixas_net_capacity")
        if nameplate <= 0 or net > nameplate:
            raise ValueError("Anixas I net capacity must be in (0, nameplate]")
        return element.max_load.set_data(
            default_value=net / nameplate, unit="1",
            source=cite(self, f"Anixas I net output in the NIRP 2022 ({net:g} MW) / NamPower "
                              f"installed capacity ({nameplate:g} MW).",
                        "nampower_capacities", "nirp_2022"),
        )
