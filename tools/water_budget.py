"""Run a declarative planning water budget with native OpenForma network checks.

This calculator is project-owned, not a Forma hydraulic or crop-growth runtime.
All supply/demand assumptions are inputs. Scene geometry remains Rust-owned.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from forma_core.fluidics.benchmark import FluidicBenchmarkSpec, score_fluidic_system
from forma_core.fluidics.calculations import pressure_drop_kpa, reynolds_number
from forma_core.fluidics.models import FluidicSystem

Nonnegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]
Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
FractionValue = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Efficiency = Annotated[float, Field(gt=0, le=1, allow_inf_nan=False)]


class StrictModel(BaseModel):
    """Reject unknown fields and non-finite inputs at the file boundary."""
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)


class Bed(StrictModel):
    """Bind a demand area and native fluidic outlet to a scene instance."""
    instance_id: str
    medium_instance_id: str
    outlet_id: str
    delivery_channel_id: str
    area_m2: Positive
    crop_coefficient: Nonnegative


class Day(StrictModel):
    """Explicit daily forcing; rainfall and ETo are scenario inputs, not forecasts."""
    day: Annotated[int, Field(gt=0, strict=True)]
    rainfall_mm: Nonnegative
    effective_rainfall_mm: Nonnegative
    eto_mm: Nonnegative
    external_supply_l: Nonnegative
    irrigation_minutes: Nonnegative

    @model_validator(mode='after')
    def valid_rain(self) -> Day:
        """Prevent effective rain from exceeding gross rain."""
        if self.effective_rainfall_mm > self.rainfall_mm:
            raise ValueError('Effective rainfall exceeds rainfall')
        return self


class Scenario(StrictModel):
    """A complete independent daily sequence with explicit initial inventory."""
    id: str
    description: str
    initial_storage_l: Nonnegative
    days: list[Day] = Field(min_length=1)

    @model_validator(mode='after')
    def ordered_days(self) -> Scenario:
        """Require consecutive daily inputs, avoiding hidden missing intervals."""
        if [d.day for d in self.days] != list(range(1, len(self.days)+1)):
            raise ValueError('Days must be consecutive starting at 1')
        return self


class Study(StrictModel):
    """Versioned scenario bundle with source and scene provenance."""
    schema_id: Literal['openai-hackday.water-budget/1']
    scene_file: str
    scene_sha256: str
    network_file: str
    network_requirements_file: str
    evidence_status: Literal['synthetic-sensitivity-scenarios']
    assumptions: list[str] = Field(min_length=1)
    formula_sources: list[str] = Field(min_length=1)
    tank_instance_id: str
    catchment_instance_id: str
    tank_capacity_l: Positive
    catchment_area_m2: Positive
    runoff_coefficient: FractionValue
    irrigation_efficiency: Efficiency
    storage_loss_fraction_per_day: FractionValue
    beds: list[Bed] = Field(min_length=1)
    scenarios: list[Scenario] = Field(min_length=1)

    @model_validator(mode='after')
    def identities(self) -> Study:
        """Reject duplicate beds, outlets, scenarios, and overfilled tanks."""
        for values in ([b.instance_id for b in self.beds], [b.outlet_id for b in self.beds],
                       [b.delivery_channel_id for b in self.beds], [s.id for s in self.scenarios]):
            if len(values) != len(set(values)):
                raise ValueError('Duplicate identity')
        if any(s.initial_storage_l > self.tank_capacity_l for s in self.scenarios):
            raise ValueError('Initial inventory exceeds capacity')
        return self


def dec(value: float | int) -> Decimal:
    """Convert declared decimal quantities without binary-float arithmetic."""
    return Decimal(str(value))


def simulate(study: Study, scenario: Scenario, rates_l_min: dict[str, float]) -> dict[str, Any]:
    """Apply rain/supply, overflow, storage losses, then proportional irrigation.

    Bed demand is a same-day net irrigation requirement with no soil-water memory.
    Delivery limits use supplied nominal branch rates, not solved hydraulic rates.
    """
    storage = dec(scenario.initial_storage_l)
    rows: list[dict[str, Any]] = []
    for day in scenario.days:
        start = storage
        captured = dec(day.rainfall_mm)*dec(study.catchment_area_m2)*dec(study.runoff_coefficient)
        incoming = captured+dec(day.external_supply_l)
        overflow = max(Decimal(0), start+incoming-dec(study.tank_capacity_l))
        storage = start+incoming-overflow
        loss = storage*dec(study.storage_loss_fraction_per_day)
        storage -= loss
        demands = {b.instance_id: max(Decimal(0), dec(day.eto_mm)*dec(b.crop_coefficient)
                    - dec(day.effective_rainfall_mm))*dec(b.area_m2) for b in study.beds}
        requests = {b.instance_id: demands[b.instance_id]/dec(study.irrigation_efficiency) for b in study.beds}
        caps = {b.instance_id: dec(rates_l_min[b.delivery_channel_id])*dec(day.irrigation_minutes) for b in study.beds}
        eligible = {key: min(requests[key], caps[key]) for key in requests}
        eligible_total = sum(eligible.values(), Decimal(0))
        ratio = min(Decimal(1), storage/eligible_total) if eligible_total else Decimal(0)
        delivered = {key: eligible[key]*ratio for key in eligible}
        withdrawal = sum(delivered.values(), Decimal(0))
        storage -= withdrawal
        beds = []
        for bed in study.beds:
            key = bed.instance_id
            net = delivered[key]*dec(study.irrigation_efficiency)
            beds.append({'instance_id':key, 'net_demand_l':float(demands[key]),
                         'gross_requested_l':float(requests[key]), 'gross_delivered_l':float(delivered[key]),
                         'net_delivered_l':float(net), 'unmet_net_demand_l':float(demands[key]-net),
                         'delivery_limit_shortfall_l':float((requests[key]-eligible[key])*dec(study.irrigation_efficiency)),
                         'storage_shortfall_l':float((eligible[key]-delivered[key])*dec(study.irrigation_efficiency))})
        residual = start+incoming-overflow-loss-withdrawal-storage
        if abs(residual) > Decimal('1e-18') or storage < Decimal('-1e-18') or storage > dec(study.tank_capacity_l):
            raise ArithmeticError('Water conservation or tank bounds failed')
        rows.append({'day':day.day,'rainfall_mm':day.rainfall_mm,'start_storage_l':float(start),
                     'captured_l':float(captured),'external_supply_l':day.external_supply_l,
                     'overflow_l':float(overflow),'storage_loss_l':float(loss),
                     'gross_irrigation_l':float(withdrawal),
                     'irrigation_loss_l':float(withdrawal*(1-dec(study.irrigation_efficiency))),
                     'end_storage_l':float(storage),'balance_residual_l':float(residual),'beds':beds,
                     'unmet_net_demand_l':sum(b['unmet_net_demand_l'] for b in beds)})
    first = next((r['day'] for r in rows if r['unmet_net_demand_l'] > 1e-8), None)
    return {'id':scenario.id,'description':scenario.description,'daily':rows,
            'summary':{'days':len(rows),'first_shortage_day':first,'end_storage_l':float(storage),
                       'total_captured_l':sum(r['captured_l'] for r in rows),
                       'total_external_supply_l':sum(r['external_supply_l'] for r in rows),
                       'total_overflow_l':sum(r['overflow_l'] for r in rows),
                       'total_gross_irrigation_l':sum(r['gross_irrigation_l'] for r in rows),
                       'total_unmet_net_demand_l':sum(r['unmet_net_demand_l'] for r in rows),
                       'meets_declared_demand':first is None}}


def evaluate(path: Path) -> dict[str, Any]:
    """Validate native topology and scene bindings before calculating scenarios."""
    study = Study.model_validate_json(path.read_text())
    scene_path = path.parent/study.scene_file
    scene_bytes = scene_path.read_bytes()
    if hashlib.sha256(scene_bytes).hexdigest() != study.scene_sha256:
        raise ValueError('Scene changed: review geometry, bindings, and scenario inputs before repinning')
    scene = json.loads(scene_bytes)
    instances = {i['id']: i for i in scene['instances']}
    assets = {(a['id'],a.get('filesystem_version')):a for a in scene['assets']}
    for identifier in [study.tank_instance_id,study.catchment_instance_id]+[b.instance_id for b in study.beds]+[b.medium_instance_id for b in study.beds]:
        if identifier not in instances:
            raise ValueError('Unresolved scene instance: '+identifier)
    for bed in study.beds:
        instance = instances[bed.medium_instance_id]
        dims = assets[(instance['asset_id'],instance['asset_version'])]['dimensions_xyz_m']
        if abs(dims[0]*dims[2]-bed.area_m2) > 1e-8:
            raise ValueError('Demand area differs from pinned growing-medium geometry')
    semantics = scene['source_oi']['extensions']['openai_hackday']
    metrics = semantics['systems']['water']['metrics']
    if study.tank_capacity_l != metrics['usable_storage_l'] or study.catchment_area_m2 != metrics['catchment_plan_area_m2']:
        raise ValueError('Water budget disagrees with scene design metrics')
    network_data = json.loads((path.parent/study.network_file).read_text())
    network = FluidicSystem.model_validate(network_data)
    spec = FluidicBenchmarkSpec.model_validate_json((path.parent/study.network_requirements_file).read_text())
    native = score_fluidic_system(network_data,spec)
    if not native.passed:
        raise ValueError('Native Forma network validation failed: '+native.model_dump_json())
    channels = {c.id:c for c in network.channels}
    for bed in study.beds:
        if bed.delivery_channel_id not in channels or channels[bed.delivery_channel_id].target_id != bed.outlet_id:
            raise ValueError('Missing or mismatched bed delivery channel')
    rates = {b.delivery_channel_id: channels[b.delivery_channel_id].target_flow_rate_ul_min/1e6 for b in study.beds}
    fluid = network.fluids[0]
    return {'schema_id':'openai-hackday.water-budget-result/1','evidence_status':study.evidence_status,
            'calculator_owner':'openai-hackday; native topology/flow checks from OpenForma',
            'scene_id':scene['id'],'scene_sha256':study.scene_sha256,
            'inputs_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'network_sha256':hashlib.sha256((path.parent/study.network_file).read_bytes()).hexdigest(),
            'assumptions':study.assumptions,'formula_sources':study.formula_sources,
            'native_fluidics':native.model_dump(mode='json'),
            'nominal_channel_estimates':[{'channel_id':c.id,'reynolds_number':reynolds_number(c,fluid),
                    'pressure_drop_kpa':pressure_drop_kpa(c,fluid)} for c in network.channels],
            'claims':{'daily_water_accounting':True,'nominal_fluidic_topology':True,
                      'hydraulic_network_solve':False,'crop_growth':False,'soil_moisture':False,
                      'wind_sand_protection':False,'physical_verification':False},
            'scenarios':[simulate(study,s,rates) for s in study.scenarios]}


def main() -> None:
    """Write the reproducible evidence report; unmet demand is a result, not a crash."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study',type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args = parser.parse_args()
    report = evaluate(args.study)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    for scenario in report['scenarios']:
        print(scenario['id'],json.dumps(scenario['summary']))


if __name__ == '__main__':
    main()
