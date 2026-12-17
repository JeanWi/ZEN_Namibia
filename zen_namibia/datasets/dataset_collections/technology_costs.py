from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.dataset_collections.monetary_conversion import MonetaryConversion
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.technology.iea_weo_cost_projections import (
    IEAWEO2024CostProjections,
)
from zen_namibia.datasets.datasets.technology.eu_reference_2020 import EUReference2020WindOM
from zen_namibia.datasets.datasets.technology.irena_renewable_costs import (
    IRENARenewableCosts2023,
)
from zen_namibia.datasets.datasets.technology.nampower_projects import NamPowerProjectCosts
from zen_namibia.datasets.datasets.technology.nirp import NIRP2022
from zen_namibia.utils import COST_BASE_YEAR, cost_by_year_df, model_years

NIRP_PRICE_YEAR = 2020
# NIRP plant whose O&M each technology uses. New engines use Anixas I as a proxy.
NIRP_PLANT = {
    "coal_steam_turbine": "van_eck",
    "anixas_i": "anixas",
    "engine_power_plant": "anixas",
    "hydro_turbine": "ruacana",
}
# NIRP plants whose variable O&M includes fuel -> NIRP 2020 fuel price (N$/GJ).
NIRP_VOM_WITH_FUEL = {"anixas": "hfo_delivered_price_2020"}
# IRENA fixed O&M (USD/kW/year) of the renewables: dataset key and item.
IRENA_FIXED_OM = {
    "photovoltaics": ("irena_renewable_costs_2023", "pv_fixed_om"),
}
# Capex that follows the IEA's projected decline after COST_BASE_YEAR (technology in
# iea_weo_2024_cost_projections).
IEA_PROJECTION = {
    "photovoltaics": "solar_pv",
    "onshore_wind_turbine": "wind_onshore",
    "battery": "battery",
}
# Technologies whose fixed O&M is an assumed share of capex.
FIXED_OM_SHARE = {
    "biomass_power_plant": "biomass_fixed_om_share",
    "battery": "battery_fixed_om_share",
}


class TechnologyCosts(DatasetCollection):
    """Capex and O&M of power plants and batteries, in 2023 euros: capex from
    NamPower projects; O&M of existing plants from the NIRP 2022, CPI-scaled;
    PV fixed O&M from IRENA (not CPI-scaled: these costs have fallen); wind
    fixed O&M per year from the EU Reference Scenario 2020;
    biomass and battery fixed O&M an assumed share of capex."""

    name = "technology_costs"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "nampower_project_costs": NamPowerProjectCosts(self.source_path),
            "nirp_2022": NIRP2022(self.source_path),
            "irena_renewable_costs_2023": IRENARenewableCosts2023(self.source_path),
            "eu_reference_2020": EUReference2020WindOM(self.source_path),
            "iea_weo_2024_cost_projections": IEAWEO2024CostProjections(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "monetary_conversion": MonetaryConversion(self.source_path),
        }

    @property
    def _money(self) -> MonetaryConversion:
        return self.data["monetary_conversion"]

    def _nirp_om(self, item: str) -> float:
        """NIRP N$/kWh or N$/kW/year (2020 prices) to 2023 euros per MWh or MW/year."""
        nirp = self.data["nirp_2022"].value(item)
        return self._money.nad_to_euro(nirp * 1000.0 * self._money.cpi_factor(NIRP_PRICE_YEAR))

    def _battery_share(self, power: bool) -> float:
        """Power (or energy) share of the 1-hour battery's whole cost."""
        share = self.data["assumptions"].value("battery_power_cost_share")
        return share if power else 1.0 - share

    def capex_per_mw(self, technology: str) -> float:
        costs = self.data["nampower_project_costs"]
        if technology == "battery":
            return self._money.nad_to_euro(
                costs.capex_nad_per_mwh(technology) * self._battery_share(power=True))
        return self._money.nad_to_euro(costs.capex_nad_per_mw(technology))

    def capex_per_mwh(self, technology: str) -> float:
        value = self.data["nampower_project_costs"].capex_nad_per_mwh(technology)
        if technology == "battery":
            value *= self._battery_share(power=False)
        return self._money.nad_to_euro(value)

    def _capex_source(self, technology: str, per: str):
        project = self.data["nampower_project_costs"].reference_project(technology)
        text = f"Capex per {per} of {project}; 2023 Bank of Namibia N$/EUR rate."
        keys = ["nampower_project_costs", "monetary_conversion"]
        if technology == "battery":
            text += (f" Whole 1-hour cost split {self._battery_share(True):.1%} power, "
                     f"{self._battery_share(False):.1%} energy (DEA ratio, assumptions).")
            keys.append("assumptions")
        if technology in IEA_PROJECTION:
            iea = self.data["iea_weo_2024_cost_projections"]
            text += (f" Held up to {COST_BASE_YEAR}; later years scaled by the IEA's projected "
                     f"change from {COST_BASE_YEAR} (WEO 2024, Stated Policies, linear between "
                     "the table's years, mean over its regions): "
                     f"x{iea.factor(IEA_PROJECTION[technology], 2040, COST_BASE_YEAR):.3f} in 2040.")
            keys.append("iea_weo_2024_cost_projections")
        return cite(self, text, *keys)

    def _by_year(self, element: Element, value: float, name: str):
        """Capex per model year for technologies with an IEA projection, else None."""
        technology = IEA_PROJECTION.get(element.name)
        if technology is None:
            return None
        iea = self.data["iea_weo_2024_cost_projections"]
        return cost_by_year_df(element, value,
                               lambda year, base: iea.factor(technology, year, base), name)

    def get_capex_specific_conversion(self, element: Element) -> Attribute:
        value = self.capex_per_mw(element.name)
        return element.capex_specific_conversion.set_data(
            default_value=value, unit=f"Euro/{element.power_unit}",
            df=self._by_year(element, value, "capex_specific_conversion"),
            source=self._capex_source(element.name, "MW"))

    def get_capex_specific_storage(self, element: Element) -> Attribute:
        """Storage power capex (per MW of charge/discharge)."""
        value = self.capex_per_mw(element.name)
        return element.capex_specific_storage.set_data(
            default_value=value, unit=f"Euro/{element.power_unit}",
            df=self._by_year(element, value, "capex_specific_storage"),
            source=self._capex_source(element.name, "MW"))

    def get_capex_specific_storage_energy(self, element: Element) -> Attribute:
        value = self.capex_per_mwh(element.name)
        return element.capex_specific_storage_energy.set_data(
            default_value=value,
            unit=f"Euro/({element.power_unit}*h)",
            df=self._by_year(element, value, "capex_specific_storage_energy"),
            source=self._capex_source(element.name, "MWh of storage"))

    def get_opex_specific_fixed(self, element: Element) -> Attribute:
        name = element.name
        if name in NIRP_PLANT:
            plant = NIRP_PLANT[name]
            value = self._nirp_om(f"{plant}_fixed_om")
            source = cite(self, f"NIRP 2022 fixed O&M of {plant.replace('_', ' ').title()} "
                                "(N$/kW/year, 2020-2021 data), CPI-scaled to 2023; 2023 Bank of "
                                "Namibia N$/EUR rate.",
                          "nirp_2022", "monetary_conversion")
        elif name == "onshore_wind_turbine":
            ref = self.data["eu_reference_2020"]
            years = model_years(element)
            df = pd.DataFrame({"opex_specific_fixed": [ref.fixed_om(y) * 1000.0 for y in years]},
                              index=pd.Index(years, name="year"))
            return element.opex_specific_fixed.set_data(
                default_value=float(df.iloc[0, 0]), unit=f"Euro/{element.power_unit}", df=df,
                source=cite(self, "EU Reference Scenario 2020 fixed O&M of onshore wind in a "
                                  "high resource area (EUR/kW/year: 22 in 2020, 21 in 2030, "
                                  "20 in 2040), linear between years, not CPI-scaled. "
                                  "Variable O&M zero.", "eu_reference_2020"))
        elif name in IRENA_FIXED_OM:
            key, item = IRENA_FIXED_OM[name]
            value = self._money.usd_to_euro(self.data[key].value(item) * 1000.0)
            source = cite(self, "IRENA fixed O&M (USD/kW/year), not CPI-scaled (these costs "
                                "have fallen); 2023 ECB USD/EUR rate. Variable O&M zero.",
                          key, "monetary_conversion")
        elif name in FIXED_OM_SHARE:
            item = FIXED_OM_SHARE[name]
            value = self.data["assumptions"].value(item) * self.capex_per_mw(name)
            source = cite(self, "Assumed share of capex per year (assumptions) x capex.",
                          "assumptions", "nampower_project_costs", "monetary_conversion")
        else:
            raise KeyError(f"No fixed O&M for {name}")
        return element.opex_specific_fixed.set_data(
            default_value=value, unit=f"Euro/{element.power_unit}", source=source)

    def get_opex_specific_fixed_energy(self, element: Element) -> Attribute:
        item = FIXED_OM_SHARE[element.name]
        return element.opex_specific_fixed_energy.set_data(
            default_value=self.data["assumptions"].value(item) * self.capex_per_mwh(element.name),
            unit=f"Euro/({element.power_unit}*h)",
            source=cite(self, "Assumed share of capex per year (assumptions) x capex per MWh.",
                        "assumptions", "nampower_project_costs", "monetary_conversion"))

    def get_opex_specific_variable(self, element: Element) -> Attribute:
        plant = NIRP_PLANT[element.name]
        item = f"{plant}_variable_om"
        text = f"NIRP 2022 variable O&M of {plant.title()} (N$/kWh, 2020-2021 data)"
        if plant in NIRP_VOM_WITH_FUEL:
            nirp = self.data["nirp_2022"]
            fuel = nirp.value(f"{plant}_heat_rate") * nirp.value(NIRP_VOM_WITH_FUEL[plant]) / 1000.0
            value = self._money.nad_to_euro(
                (nirp.value(item) - fuel) * 1000.0 * self._money.cpi_factor(NIRP_PRICE_YEAR))
            text += f" less the NIRP's 2020 fuel cost (N${fuel:.2f}/kWh)"
        else:
            value = self._nirp_om(item)
            text += ", excl. fuel"
        return element.opex_specific_variable.set_data(
            default_value=value, unit=f"Euro/({element.power_unit}*h)",
            source=cite(self, text + ", CPI-scaled to 2023; 2023 Bank of Namibia N$/EUR rate.",
                        "nirp_2022", "monetary_conversion"))
