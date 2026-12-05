"""Independent conservation, failure-mode and native topology regression checks."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from water_budget import Day, Scenario, Study, evaluate, simulate
from forma_core.fluidics.models import FluidicSystem
from forma_core.fluidics.validation import validate_fluidic_system

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT/'spaces/faux-cap/v1/water-loop/scenarios.json'


class WaterBudgetTests(unittest.TestCase):
    """Verify hand-computable budgets, bounded states, and fail-closed inputs."""

    def setUp(self) -> None:
        """Load immutable declarations afresh for each check."""
        self.study = Study.model_validate_json(INPUT.read_text())
        self.rates = {b.delivery_channel_id: .3 for b in self.study.beds}

    def test_drought_hand_calculation(self) -> None:
        """143 L/day permits six full days; day seven has 142 L remaining."""
        result = simulate(self.study,self.study.scenarios[0],self.rates)
        self.assertEqual(result['summary']['first_shortage_day'],7)
        self.assertAlmostEqual(result['daily'][5]['end_storage_l'],142)
        self.assertAlmostEqual(result['daily'][6]['unmet_net_demand_l'],.9)
        self.assertAlmostEqual(result['summary']['total_unmet_net_demand_l'],2961)

    def test_refill_total_balance(self) -> None:
        """200 + 30*150 - 30*143 = 410 litres."""
        result = simulate(self.study,self.study.scenarios[1],self.rates)
        self.assertTrue(result['summary']['meets_declared_demand'])
        self.assertAlmostEqual(result['summary']['end_storage_l'],410)

    def test_overflow(self) -> None:
        """1950 + (100*12*.8) exceeds capacity by 910 litres before irrigation."""
        result = simulate(self.study,self.study.scenarios[3],self.rates)
        row = result['daily'][0]
        self.assertEqual(row['overflow_l'],910)
        self.assertEqual(row['end_storage_l'],1857)

    def test_delivery_bottleneck_not_empty_tank(self) -> None:
        """A full tank does not overcome a ten-minute, 1.8 L/min delivery limit."""
        result = simulate(self.study,self.study.scenarios[4],self.rates)
        row = result['daily'][0]
        self.assertEqual(row['gross_irrigation_l'],18)
        self.assertAlmostEqual(row['unmet_net_demand_l'],112.5)
        self.assertEqual(row['end_storage_l'],1982)
        self.assertEqual(sum(b['storage_shortfall_l'] for b in row['beds']),0)

    def test_all_scenario_conservation_and_bounds(self) -> None:
        """Every daily boundary conserves water and delivery respects requests."""
        for scenario in self.study.scenarios:
            result = simulate(self.study,scenario,self.rates)
            for row in result['daily']:
                self.assertGreaterEqual(row['end_storage_l'],-1e-10)
                self.assertLessEqual(row['end_storage_l'],self.study.tank_capacity_l)
                self.assertAlmostEqual(row['start_storage_l']+row['captured_l']+row['external_supply_l'],row['end_storage_l']+row['overflow_l']+row['storage_loss_l']+row['gross_irrigation_l'])
                for bed in row['beds']:
                    self.assertLessEqual(bed['gross_delivered_l'],bed['gross_requested_l']+1e-10)
                    self.assertAlmostEqual(bed['net_demand_l'],bed['net_delivered_l']+bed['unmet_net_demand_l'])

    def test_effective_rain_and_storage_loss(self) -> None:
        """Adequate direct effective rain removes irrigation demand, not tank losses."""
        study = self.study.model_copy(update={'storage_loss_fraction_per_day':.1})
        scenario = Scenario(id='wet-day',description='Independent case',initial_storage_l=100,days=[Day(day=1,rainfall_mm=5,effective_rainfall_mm=5,eto_mm=5,external_supply_l=0,irrigation_minutes=120)])
        row = simulate(study,scenario,self.rates)['daily'][0]
        self.assertEqual(row['captured_l'],48)
        self.assertEqual(row['gross_irrigation_l'],0)
        self.assertAlmostEqual(row['storage_loss_l'],14.8)
        self.assertAlmostEqual(row['end_storage_l'],133.2)

    def test_invalid_inputs(self) -> None:
        """Reject non-finite forcing, missing days, duplicate identities and overfill."""
        for edit in ('nan','gap','duplicate','overfill','efficiency','effective-rain'):
            data = self.study.model_dump()
            if edit == 'nan': data['scenarios'][0]['days'][0]['eto_mm']=float('nan')
            if edit == 'gap': data['scenarios'][0]['days'][1]['day']=3
            if edit == 'duplicate': data['beds'].append(data['beds'][0])
            if edit == 'overfill': data['scenarios'][0]['initial_storage_l']=2001
            if edit == 'efficiency': data['irrigation_efficiency']=0
            if edit == 'effective-rain': data['scenarios'][0]['days'][0]['effective_rainfall_mm']=1
            with self.assertRaises(ValueError,msg=edit): Study.model_validate(data)

    def test_native_network_rejects_broken_branch(self) -> None:
        """OpenForma must reject a missing bed route rather than calculate success."""
        data=json.loads((INPUT.parent/'network.json').read_text())
        data['channels'].pop()
        findings=validate_fluidic_system(FluidicSystem.model_validate(data))
        self.assertTrue(findings)

    def test_scene_pin_blocks_stale_geometry(self) -> None:
        """A changed scene pin blocks the complete evaluator."""
        data=self.study.model_dump();data['scene_sha256']='0'*64
        data['scene_file']=str((INPUT.parent/self.study.scene_file).resolve())
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'study.json';path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'Scene changed'): evaluate(path)

    def test_native_and_scene_integration(self) -> None:
        """Use actual native Forma validation and actual scene asset dimensions."""
        report=evaluate(INPUT)
        self.assertTrue(report['native_fluidics']['passed'])
        self.assertFalse(report['claims']['hydraulic_network_solve'])
        self.assertEqual(len(report['scenarios']),6)


if __name__ == '__main__':
    unittest.main()
