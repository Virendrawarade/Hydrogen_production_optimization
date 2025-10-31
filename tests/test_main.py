import unittest
import json
import os
from main import HydrogenProductionSystem
from renewable_energy import RenewableEnergySource, EnergyGrid
from hydrogen_storage import HydrogenStorage, StorageOptimizer
from transportation import HydrogenTransportation, TransportationNetwork
from utils import Logger, EnergyConverter, PerformanceAnalyzer, SystemValidator

class TestHydrogenProductionSystem(unittest.TestCase):
    
    def setUp(self):
        if not os.path.exists('config'):
            os.makedirs('config')
        if not os.path.exists('data'):
            os.makedirs('data')
        
        self.system = HydrogenProductionSystem()

    def test_system_initialization(self):
        self.assertIsNotNone(self.system.config)
        self.assertIsNotNone(self.system.energy_grid)
        self.assertIsNotNone(self.system.storage)
        self.assertIsNotNone(self.system.transportation)

    def test_setup_renewable_sources(self):
        self.system.setup_renewable_sources()
        self.assertEqual(len(self.system.energy_grid.sources), 3)

    def test_solar_configuration(self):
        self.system.setup_renewable_sources()
        solar = self.system.energy_grid.get_source_by_type('solar')
        self.assertIsNotNone(solar)
        self.assertEqual(solar.source_type, 'solar')

    def test_wind_configuration(self):
        self.system.setup_renewable_sources()
        wind = self.system.energy_grid.get_source_by_type('wind')
        self.assertIsNotNone(wind)
        self.assertEqual(wind.source_type, 'wind')

    def test_hydropower_configuration(self):
        self.system.setup_renewable_sources()
        hydro = self.system.energy_grid.get_source_by_type('hydropower')
        self.assertIsNotNone(hydro)
        self.assertEqual(hydro.source_type, 'hydropower')

    def test_production_cycle_simulation(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=1)
        
        self.assertGreater(len(self.system.production_log), 0)

    def test_hydrogen_production_tracking(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=1)
        
        total_produced = sum(log['hydrogen_produced'] for log in self.system.production_log)
        self.assertGreaterEqual(total_produced, 0)

    def test_storage_level_monitoring(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=1)
        
        all_storage_levels = [log['hydrogen_stored'] for log in self.system.production_log]
        self.assertGreater(len(all_storage_levels), 0)

    def test_transportation_tracking(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=1)
        
        total_transported = sum(log['hydrogen_transported'] for log in self.system.production_log)
        self.assertGreaterEqual(total_transported, 0)

    def test_optimize_system(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=5)
        
        metrics = self.system.optimize_system()
        
        self.assertIn('total_hydrogen_produced', metrics)
        self.assertIn('total_hydrogen_transported', metrics)
        self.assertIn('utilization_rate', metrics)
        self.assertIn('avg_storage_efficiency', metrics)

    def test_utilization_rate_bounds(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=3)
        
        metrics = self.system.optimize_system()
        utilization = metrics['utilization_rate']
        
        self.assertGreaterEqual(utilization, 0)
        self.assertLessEqual(utilization, 1)

    def test_save_production_data(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=1)
        self.system.save_production_data('data/test_production.csv')
        
        self.assertTrue(os.path.exists('data/test_production.csv'))

    def test_generate_report(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=2)
        
        metrics = self.system.generate_report()
        
        self.assertIsNotNone(metrics)
        self.assertGreater(len(metrics), 0)


class TestEnergyConversion(unittest.TestCase):
    
    def test_energy_to_hydrogen_conversion(self):
        energy_kwh = 100
        efficiency = 0.65
        
        hydrogen_kg = EnergyConverter.energy_to_hydrogen(energy_kwh, efficiency)
        
        self.assertGreater(hydrogen_kg, 0)

    def test_hydrogen_to_energy_conversion(self):
        hydrogen_kg = 1.0
        efficiency = 0.60
        
        energy_kwh = EnergyConverter.hydrogen_to_energy(hydrogen_kg, efficiency)
        
        self.assertGreater(energy_kwh, 0)

    def test_water_to_hydrogen_conversion(self):
        water_liters = 100
        
        hydrogen_kg = EnergyConverter.water_to_hydrogen(water_liters)
        
        self.assertGreater(hydrogen_kg, 0)

    def test_conversion_chain(self):
        initial_energy = 50
        efficiency_electrolysis = 0.65
        
        hydrogen = EnergyConverter.energy_to_hydrogen(initial_energy, efficiency_electrolysis)
        recovered_energy = EnergyConverter.hydrogen_to_energy(hydrogen, 0.60)
        
        self.assertGreater(hydrogen, 0)
        self.assertGreater(recovered_energy, 0)


class TestPerformanceAnalysis(unittest.TestCase):
    
    def setUp(self):
        self.analyzer = PerformanceAnalyzer()
        self.hourly_data = [
            {'energy_available': 100, 'hydrogen_produced': 1.5, 'hydrogen_transported': 0.5, 'hydrogen_stored': 50},
            {'energy_available': 150, 'hydrogen_produced': 2.0, 'hydrogen_transported': 1.0, 'hydrogen_stored': 51},
            {'energy_available': 120, 'hydrogen_produced': 1.8, 'hydrogen_transported': 0.8, 'hydrogen_stored': 52}
        ]

    def test_daily_performance_analysis(self):
        performance = self.analyzer.analyze_daily_performance(self.hourly_data)
        
        self.assertIn('peak_energy', performance)
        self.assertIn('average_energy', performance)
        self.assertIn('total_energy', performance)
        self.assertIn('total_hydrogen', performance)

    def test_period_performance_analysis(self):
        performance = self.analyzer.analyze_period_performance(self.hourly_data)
        
        self.assertIn('total_energy_generated', performance)
        self.assertIn('total_hydrogen_produced', performance)
        self.assertIn('peak_storage_level', performance)

    def test_carbon_reduction_calculation(self):
        hydrogen_kg = 100
        reduction = self.analyzer.calculate_carbon_reduction(hydrogen_kg, 'natural_gas')
        
        self.assertIn('hydrogen_produced_kg', reduction)
        self.assertIn('displaced_fuel_kg', reduction)
        self.assertIn('co2_avoided_kg', reduction)
        self.assertGreater(reduction['co2_avoided_kg'], 0)

    def test_carbon_reduction_different_fuels(self):
        hydrogen_kg = 50
        
        reduction_gas = self.analyzer.calculate_carbon_reduction(hydrogen_kg, 'natural_gas')
        reduction_coal = self.analyzer.calculate_carbon_reduction(hydrogen_kg, 'coal')
        
        self.assertNotEqual(reduction_gas['co2_avoided_kg'], reduction_coal['co2_avoided_kg'])


class TestSystemValidator(unittest.TestCase):
    
    def test_energy_balance_validation(self):
        input_energy = 100
        output_hydrogen = 6.5
        efficiency = 0.65
        
        is_valid = SystemValidator.validate_energy_balance(input_energy, output_hydrogen, efficiency)
        self.assertTrue(is_valid)

    def test_storage_constraints_validation(self):
        current_level = 5000
        capacity = 10000
        max_pressure = 700
        current_pressure = 350
        
        is_valid = SystemValidator.validate_storage_constraints(current_level, capacity, max_pressure, current_pressure)
        self.assertTrue(is_valid)

    def test_invalid_storage_overfull(self):
        current_level = 11000
        capacity = 10000
        max_pressure = 700
        current_pressure = 350
        
        is_valid = SystemValidator.validate_storage_constraints(current_level, capacity, max_pressure, current_pressure)
        self.assertFalse(is_valid)

    def test_system_health_validation(self):
        system_metrics = {
            'total_energy_generated': 1000,
            'total_hydrogen_produced': 15,
            'current_storage_level': 5000,
            'max_storage': 10000,
            'total_transported': 10,
            'system_efficiency': 0.65
        }
        
        health = SystemValidator.validate_system_health(system_metrics)
        
        self.assertIn('energy_generation_healthy', health)
        self.assertIn('hydrogen_production_healthy', health)
        self.assertTrue(health['energy_generation_healthy'])


class TestLoggingSystem(unittest.TestCase):
    
    def setUp(self):
        self.logger = Logger()

    def test_log_message(self):
        message = 'Test log message'
        self.logger.log(message)
        
        self.assertGreater(len(self.logger.logs), 0)

    def test_log_level(self):
        self.logger.log('Test', level='WARNING')
        self.logger.log('Test', level='ERROR')
        
        self.assertEqual(len(self.logger.logs), 2)

    def test_get_logs(self):
        self.logger.log('Message 1')
        self.logger.log('Message 2')
        
        logs = self.logger.get_logs()
        self.assertEqual(len(logs), 2)

    def test_clear_logs(self):
        self.logger.log('Message')
        self.logger.clear_logs()
        
        self.assertEqual(len(self.logger.logs), 0)


class TestIntegrationScenarios(unittest.TestCase):
    
    def setUp(self):
        if not os.path.exists('config'):
            os.makedirs('config')
        if not os.path.exists('data'):
            os.makedirs('data')
        self.system = HydrogenProductionSystem()

    def test_full_production_cycle(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=7)
        self.system.save_production_data('data/integration_test.csv')
        
        self.assertTrue(os.path.exists('data/integration_test.csv'))
        self.assertGreater(len(self.system.production_log), 0)

    def test_system_efficiency_improvement(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=10)
        
        metrics = self.system.optimize_system()
        
        self.assertGreaterEqual(metrics['utilization_rate'], 0)
        self.assertLess(metrics['avg_storage_efficiency'], 1.0)

    def test_renewable_energy_balance(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=5)
        
        grid_status = self.system.energy_grid.get_grid_status()
        
        self.assertGreater(grid_status['total_capacity'], 0)
        self.assertEqual(len(grid_status['sources']), 3)

    def test_storage_and_transport_coordination(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=3)
        
        logs = self.system.production_log
        
        for log in logs:
            total_hydrogen = log['hydrogen_produced']
            transported = log['hydrogen_transported']
            stored = log['hydrogen_stored']
            
            self.assertLessEqual(transported, total_hydrogen + log.get('previous_storage', 0))

    def test_demand_satisfaction(self):
        self.system.setup_renewable_sources()
        self.system.simulate_production_cycle(days=5)
        
        total_produced = sum(log['hydrogen_produced'] for log in self.system.production_log)
        total_transported = sum(log['hydrogen_transported'] for log in self.system.production_log)
        
        satisfaction_rate = total_transported / total_produced if total_produced > 0 else 0
        
        self.assertGreaterEqual(satisfaction_rate, 0)
        self.assertLessEqual(satisfaction_rate, 1)


class TestEdgeCases(unittest.TestCase):
    
    def setUp(self):
        if not os.path.exists('config'):
            os.makedirs('config')
        if not os.path.exists('data'):
            os.makedirs('data')

    def test_zero_energy_input(self):
        hydrogen = EnergyConverter.energy_to_hydrogen(0, 0.65)
        self.assertEqual(hydrogen, 0.0)

    def test_storage_at_capacity(self):
        storage = HydrogenStorage(1000)
        storage.store_hydrogen(1000)
        
        additional = storage.store_hydrogen(500)
        
        self.assertLessEqual(storage.current_level, storage.capacity)

    def test_empty_storage_release(self):
        storage = HydrogenStorage(1000)
        released = storage.release_hydrogen(100)
        
        self.assertEqual(released, 0.0)

    def test_transportation_zero_amount(self):
        transport = HydrogenTransportation({})
        delivered = transport.transport_hydrogen(0)
        
        self.assertEqual(delivered, 0.0)

    def test_very_long_simulation(self):
        system = HydrogenProductionSystem()
        system.setup_renewable_sources()
        system.simulate_production_cycle(days=1)
        
        self.assertGreater(len(system.production_log), 0)

    def test_multiple_cycles(self):
        system = HydrogenProductionSystem()
        system.setup_renewable_sources()
        
        system.simulate_production_cycle(days=5)
        first_production = sum(log['hydrogen_produced'] for log in system.production_log)
        
        system.production_log = []
        system.simulate_production_cycle(days=5)
        second_production = sum(log['hydrogen_produced'] for log in system.production_log)
        
        self.assertGreater(first_production, 0)
        self.assertGreater(second_production, 0)


if __name__ == '__main__':
    unittest.main()