from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.dataset_collections.monetary_conversion import MonetaryConversion
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_plant_locations import (
    ManualPlantLocations,
)
from zen_namibia.datasets.datasets.technology.manual_baynes import ManualBaynes
from zen_namibia.utils import model_years


class BaynesHydro(DatasetCollection):
    """Baynes hydropower: Namibia's share, committed from the first model year after
    commissioning, with its capex and fixed O&M."""

    name = "baynes_hydro"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "manual_baynes": ManualBaynes(self.source_path),
            "monetary_conversion": MonetaryConversion(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_plant_locations": ManualPlantLocations(self.source_path),
        }

    def capex_per_mw(self) -> float:
        return self.data["monetary_conversion"].usd_to_euro(self.data["manual_baynes"].usd_per_mw())

    def _share_by_year(self, element: Element, name: str) -> pd.DataFrame:
        """Namibia's share from the first model year after commissioning, else 0."""
        baynes = self.data["manual_baynes"]
        node = self.data["manual_plant_locations"].node("baynes")
        start = baynes.value("commissioning_year")
        years = model_years(element)
        return pd.DataFrame(
            {name: [baynes.namibia_mw() if y >= start else 0.0 for y in years]},
            index=pd.MultiIndex.from_tuples([(node, y) for y in years], names=["node", "year"]))

    def get_capacity_limit(self, element: Element, lower: bool = False) -> Attribute:
        """Committed (lower = upper limit): built in the first model year after commissioning."""
        name = "capacity_lower_limit" if lower else "capacity_limit"
        baynes = self.data["manual_baynes"]
        node = self.data["manual_plant_locations"].node("baynes")
        text = ("Committed: Namibia's share ({mw:g} MW) from " if lower
                else "Namibia's share ({mw:g} MW) at {node} from ")
        return getattr(element, name).set_data(
            default_value=0.0, unit=element.power_unit, df=self._share_by_year(element, name),
            source=cite(self, text.format(mw=baynes.namibia_mw(), node=node)
                        + "the first model year after commissioning "
                        f"({baynes.value('commissioning_year'):g}).",
                        "manual_baynes", "manual_plant_locations"),
        )

    def get_capex_specific_conversion(self, element: Element) -> Attribute:
        baynes = self.data["manual_baynes"]
        return element.capex_specific_conversion.set_data(
            default_value=self.capex_per_mw(), unit=f"Euro/{element.power_unit}",
            source=cite(self, f"USD {baynes.value('capex_total_usd') / 1e9:.3f} bn / "
                              f"{baynes.value('capacity_total_mw'):g} MW, 2023 ECB USD/EUR rate.",
                        "manual_baynes", "monetary_conversion"),
        )

    def get_opex_specific_fixed(self, element: Element) -> Attribute:
        share = self.data["assumptions"].value("baynes_fixed_om_share")
        return element.opex_specific_fixed.set_data(
            default_value=share * self.capex_per_mw(), unit=f"Euro/{element.power_unit}",
            source=cite(self, f"{share:.0%} of capex per year (assumptions).",
                        "manual_baynes", "monetary_conversion", "assumptions"),
        )
