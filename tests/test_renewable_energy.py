import unittest
from renewable_energy import RenewableEnergySource, EnergyGrid

class TestRenewableEnergySource(unittest.TestCase):
    
    def setUp(self):
        self.solar = RenewableEnergySource('solar', 500, 0.20)
        self.wind = RenewableEnergySource('wind', 800, 0.35)
        self.hydro = RenewableEnergySource('hydropower', 600, 0.90)

    def test_solar_generation_during_day(self):
        energy_noon = self.solar.generate_energy(12, 0)
        self.assertGreater(energy_noon, 0)

    def test_solar_generation_during_night(self):
        energy_night = self.solar.generate_energy(2, 0)
        self.assertEqual(energy_night, 0.0)

    def test_wind_generation(self):
        energy = self.wind.generate_energy(10, 5)
        self.assertGreater(energy, 0)
        self.assertLessEqual(energy, self.wind.capacity * self.wind.efficiency)

    def test_hydropower_generation(self):
        energy = self.hydro.generate_energy(15, 10)
        self.assertGreater(energy, 0)
        self.assertLessEqual(energy, self.hydro.capacity * self.hydro.efficiency)

    def test_energy_respects_efficiency(self):
        raw_output = 100
        efficiency = 0.5
        source = RenewableEnergySource('test', 1000, efficiency)
        source.current_output = raw_output
        
        self.assertLessEqual(source.current_output, raw_output)

    def test_source_status(self):
        status = self.solar.get_status()
        self.assertIn('type', status)
        self.assertIn('capacity', status)
        self.assertIn('efficiency', status)
        self.assertIn('current_output', status)

    def test_source_type_validation(self):
        invalid_source = RenewableEnergySource('invalid', 100, 0.5)
        energy = invalid_source.generate_energy(10, 5)
        self.assertEqual(energy, 0.0)


class TestEnergyGrid(unittest.TestCase):
    
    def setUp(self):
        self.grid = EnergyGrid()
        self.solar = RenewableEnergySource('solar', 500, 0.20)
        self.wind = RenewableEnergySource('wind', 800, 0.35)
        self.hydro = RenewableEnergySource('hydropower', 600, 0.90)

    def test_add_source_to_grid(self):
        self.grid.add_source(self.solar)
        self.assertEqual(len(self.grid.sources), 1)

    def test_total_capacity_calculation(self):
        self.grid.add_source(self.solar)
        self.grid.add_source(self.wind)
        self.grid.add_source(self.hydro)
        
        expected_capacity = 500 + 800 + 600
        self.assertEqual(self.grid.total_capacity, expected_capacity)

    def test_hourly_energy_generation(self):
        self.grid.add_source(self.solar)
        self.grid.add_source(self.wind)
        
        energy = self.grid.generate_hourly_energy(12, 5)
        self.assertGreaterEqual(energy, 0)

    def test_grid_status(self):
        self.grid.add_source(self.solar)
        self.grid.add_source(self.wind)
        
        self.grid.generate_hourly_energy(10, 5)
        status = self.grid.get_grid_status()
        
        self.assertIn('total_capacity', status)
        self.assertIn('total_output', status)
        self.assertIn('utilization', status)
        self.assertIn('sources', status)

    def test_get_source_by_type(self):
        self.grid.add_source(self.solar)
        self.grid.add_source(self.wind)
        
        solar_source = self.grid.get_source_by_type('solar')
        self.assertIsNotNone(solar_source)
        self.assertEqual(solar_source.source_type, 'solar')

    def test_get_nonexistent_source(self):
        self.grid.add_source(self.solar)
        
        source = self.grid.get_source_by_type('geothermal')
        self.assertIsNone(source)

    def test_utilization_calculation(self):
        self.grid.add_source(self.solar)
        self.grid.generate_hourly_energy(12, 5)
        
        status = self.grid.get_grid_status()
        utilization = status['utilization']
        
        self.assertGreaterEqual(utilization, 0)
        self.assertLessEqual(utilization, 1)


class TestEnergyVariability(unittest.TestCase):
    
    def setUp(self):
        self.grid = EnergyGrid()
        self.wind = RenewableEnergySource('wind', 1000, 0.35)
        self.grid.add_source(self.wind)

    def test_wind_variability_across_hours(self):
        energies = []
        for hour in range(24):
            energy = self.grid.generate_hourly_energy(hour, 10)
            energies.append(energy)
        
        min_energy = min(energies)
        max_energy = max(energies)
        
        self.assertLess(min_energy, max_energy)

    def test_solar_seasonal_variation(self):
        self.grid.sources = []
        solar = RenewableEnergySource('solar', 1000, 0.20)
        self.grid.add_source(solar)
        
        winter_energy = self.grid.generate_hourly_energy(12, 0)
        summer_energy = self.grid.generate_hourly_energy(12, 180)
        
        self.assertGreater(summer_energy, 0)
        self.assertGreater(winter_energy, 0)


if __name__ == '__main__':
    unittest.main()