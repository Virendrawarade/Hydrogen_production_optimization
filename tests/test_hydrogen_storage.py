import unittest
from hydrogen_storage import HydrogenStorage, StorageOptimizer

class TestHydrogenStorage(unittest.TestCase):
    
    def setUp(self):
        self.storage = HydrogenStorage(10000, 'pressurized')

    def test_storage_initialization(self):
        self.assertEqual(self.storage.capacity, 10000)
        self.assertEqual(self.storage.current_level, 0.0)
        self.assertEqual(self.storage.storage_type, 'pressurized')

    def test_store_hydrogen(self):
        amount = 1000
        stored = self.storage.store_hydrogen(amount)
        
        self.assertGreater(stored, 0)
        self.assertEqual(self.storage.current_level, stored)

    def test_store_hydrogen_respects_capacity(self):
        amount_1 = 6000
        amount_2 = 6000
        
        self.storage.store_hydrogen(amount_1)
        stored_2 = self.storage.store_hydrogen(amount_2)
        
        self.assertLess(self.storage.current_level, self.storage.capacity)

    def test_release_hydrogen(self):
        self.storage.store_hydrogen(5000)
        initial_level = self.storage.current_level
        
        released = self.storage.release_hydrogen(2000)
        
        self.assertLess(self.storage.current_level, initial_level)
        self.assertGreater(released, 0)

    def test_cannot_release_more_than_stored(self):
        self.storage.store_hydrogen(2000)
        
        released = self.storage.release_hydrogen(5000)
        
        self.assertLessEqual(released, 2000)
        self.assertEqual(self.storage.current_level, 0.0)

    def test_fill_percentage(self):
        self.storage.store_hydrogen(5000)
        fill_pct = self.storage.get_fill_percentage()
        
        self.assertEqual(fill_pct, 50.0)

    def test_is_full(self):
        self.storage.store_hydrogen(9500)
        self.assertTrue(self.storage.is_full())

    def test_is_empty(self):
        self.assertFalse(self.storage.is_empty())
        
        self.storage.store_hydrogen(100)
        self.assertFalse(self.storage.is_empty())

    def test_leakage_application(self):
        self.storage.store_hydrogen(1000)
        initial_level = self.storage.current_level
        
        leakage = self.storage.apply_leakage()
        
        self.assertGreater(leakage, 0)
        self.assertLess(self.storage.current_level, initial_level)

    def test_pressure_update(self):
        self.storage.store_hydrogen(5000)
        self.storage._update_pressure()
        
        self.assertGreater(self.storage.current_pressure, 0)
        self.assertLess(self.storage.current_pressure, self.storage.max_pressure)

    def test_storage_status(self):
        self.storage.store_hydrogen(3000)
        status = self.storage.get_status()
        
        self.assertIn('capacity', status)
        self.assertIn('current_level', status)
        self.assertIn('fill_percentage', status)
        self.assertIn('current_pressure', status)

    def test_storage_efficiency_loss(self):
        amount = 1000
        stored = self.storage.store_hydrogen(amount)
        
        efficiency = stored / amount
        self.assertEqual(efficiency, self.storage.efficiency)


class TestStorageOptimizer(unittest.TestCase):
    
    def setUp(self):
        self.optimizer = StorageOptimizer()
        self.storage = HydrogenStorage(10000, 'pressurized')

    def test_transport_when_full(self):
        self.storage.current_level = 9000
        transport = self.optimizer.optimize_transport(self.storage.current_level, self.storage.capacity)
        
        self.assertGreater(transport, 0)

    def test_no_transport_when_low(self):
        self.storage.current_level = 500
        transport = self.optimizer.optimize_transport(self.storage.current_level, self.storage.capacity)
        
        self.assertEqual(transport, 0.0)

    def test_partial_transport_when_moderate(self):
        self.storage.current_level = 4000
        transport = self.optimizer.optimize_transport(self.storage.current_level, self.storage.capacity)
        
        self.assertGreaterEqual(transport, 0)
        self.assertLess(transport, self.storage.current_level)

    def test_storage_efficiency_calculation(self):
        input_amount = 1000
        output_amount = 950
        
        efficiency = self.optimizer.calculate_storage_efficiency(input_amount, output_amount)
        self.assertEqual(efficiency, 0.95)

    def test_zero_input_efficiency(self):
        efficiency = self.optimizer.calculate_storage_efficiency(0, 100)
        self.assertEqual(efficiency, 0.0)

    def test_predict_storage_needs(self):
        production_forecast = [100, 200, 300, 250, 150]
        needed_capacity = self.optimizer.predict_storage_needs(production_forecast)
        
        self.assertGreater(needed_capacity, 0)

    def test_optimization_metrics(self):
        self.storage.store_hydrogen(5000)
        metrics = self.optimizer.get_optimization_metrics(self.storage)
        
        self.assertIn('current_fill', metrics)
        self.assertIn('transport_advisable', metrics)
        self.assertIn('storage_sufficient', metrics)
        self.assertIn('pressure_safe', metrics)


class TestMultipleStorageUnits(unittest.TestCase):
    
    def test_distributed_storage(self):
        storage_1 = HydrogenStorage(5000)
        storage_2 = HydrogenStorage(5000)
        
        storage_1.store_hydrogen(3000)
        storage_2.store_hydrogen(2000)
        
        total = storage_1.current_level + storage_2.current_level
        self.assertGreater(total, 0)

    def test_storage_type_differences(self):
        pressurized = HydrogenStorage(10000, 'pressurized')
        cryogenic = HydrogenStorage(10000, 'cryogenic')
        
        self.assertEqual(pressurized.max_pressure, 700)
        self.assertEqual(cryogenic.max_pressure, 100)


if __name__ == '__main__':
    unittest.main()