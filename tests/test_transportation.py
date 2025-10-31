import unittest
from transportation import TransportationRoute, HydrogenTransportation, TransportationNetwork

class TestTransportationRoute(unittest.TestCase):
    
    def setUp(self):
        self.pipeline = TransportationRoute('PIPE-001', 150, 'pipeline')
        self.truck = TransportationRoute('TRUCK-001', 200, 'truck')
        self.rail = TransportationRoute('RAIL-001', 300, 'rail')
        self.ship = TransportationRoute('SHIP-001', 500, 'ship')

    def test_route_initialization(self):
        self.assertEqual(self.pipeline.route_id, 'PIPE-001')
        self.assertEqual(self.pipeline.distance, 150)
        self.assertEqual(self.pipeline.transport_method, 'pipeline')

    def test_pipeline_capacity(self):
        self.assertEqual(self.pipeline.capacity, 5000.0)

    def test_truck_capacity(self):
        self.assertEqual(self.truck.capacity, 500.0)

    def test_rail_capacity(self):
        self.assertEqual(self.rail.capacity, 1500.0)

    def test_ship_capacity(self):
        self.assertEqual(self.ship.capacity, 10000.0)

    def test_transport_delivery(self):
        amount = 100
        delivered = self.pipeline.transport(amount)
        
        self.assertGreater(delivered, 0)
        self.assertLess(delivered, amount)

    def test_transport_respects_capacity(self):
        amount = 6000
        delivered = self.pipeline.transport(amount)
        
        self.assertLessEqual(delivered, self.pipeline.capacity)

    def test_route_loss_percentage(self):
        self.assertGreater(self.pipeline.loss_percentage, 0)
        self.assertLess(self.pipeline.loss_percentage, 0.1)

    def test_pipeline_more_efficient_than_truck(self):
        self.assertLess(self.pipeline.loss_percentage, self.truck.loss_percentage)

    def test_route_total_delivered(self):
        self.pipeline.transport(100)
        self.pipeline.transport(100)
        
        self.assertGreater(self.pipeline.total_delivered, 0)

    def test_route_status(self):
        status = self.pipeline.get_status()
        
        self.assertIn('route_id', status)
        self.assertIn('distance', status)
        self.assertIn('method', status)
        self.assertIn('capacity', status)
        self.assertIn('efficiency', status)


class TestHydrogenTransportation(unittest.TestCase):
    
    def setUp(self):
        self.config = {
            'primary_method': 'pipeline',
            'backup_method': 'truck'
        }
        self.transportation = HydrogenTransportation(self.config)

    def test_transportation_initialization(self):
        self.assertGreater(len(self.transportation.routes), 0)

    def test_transport_hydrogen(self):
        amount = 500
        delivered = self.transportation.transport_hydrogen(amount)
        
        self.assertGreater(delivered, 0)
        self.assertLessEqual(delivered, amount)

    def test_total_transported_tracking(self):
        self.transportation.transport_hydrogen(100)
        self.transportation.transport_hydrogen(200)
        
        self.assertGreater(self.transportation.total_transported, 0)

    def test_total_losses_tracking(self):
        amount = 1000
        self.transportation.transport_hydrogen(amount)
        
        self.assertGreater(self.transportation.total_losses, 0)

    def test_select_best_route(self):
        route = self.transportation._select_best_route(100)
        self.assertIsNotNone(route)

    def test_add_custom_route(self):
        initial_routes = len(self.transportation.routes)
        custom_route = TransportationRoute('CUSTOM-001', 100, 'pipeline')
        self.transportation.add_route(custom_route)
        
        self.assertEqual(len(self.transportation.routes), initial_routes + 1)

    def test_network_status(self):
        status = self.transportation.get_network_status()
        
        self.assertIn('total_routes', status)
        self.assertIn('total_capacity', status)
        self.assertIn('total_transported', status)
        self.assertIn('network_efficiency', status)

    def test_network_efficiency_calculation(self):
        self.transportation.transport_hydrogen(1000)
        status = self.transportation.get_network_status()
        
        efficiency = status['network_efficiency']
        self.assertGreater(efficiency, 0)
        self.assertLessEqual(efficiency, 100)


class TestTransportationNetwork(unittest.TestCase):
    
    def setUp(self):
        self.network = TransportationNetwork()
        self.config = {'primary_method': 'pipeline'}
        self.transportation = HydrogenTransportation(self.config)

    def test_network_initialization(self):
        self.assertEqual(len(self.network.transportation_systems), 0)
        self.assertEqual(len(self.network.demand_points), 0)

    def test_add_transportation_system(self):
        self.network.add_transportation_system(self.transportation)
        self.assertEqual(len(self.network.transportation_systems), 1)

    def test_add_demand_point(self):
        self.network.add_demand_point('LOCATION-1', 500, priority=1)
        self.assertEqual(len(self.network.demand_points), 1)

    def test_demand_point_priority(self):
        self.network.add_demand_point('LOC-1', 500, priority=1)
        self.network.add_demand_point('LOC-2', 300, priority=2)
        
        sorted_demands = sorted(self.network.demand_points, key=lambda x: x['priority'], reverse=True)
        self.assertEqual(sorted_demands[0]['location_id'], 'LOC-1')

    def test_distribute_hydrogen(self):
        self.network.add_demand_point('LOC-1', 300, priority=1)
        self.network.add_demand_point('LOC-2', 200, priority=2)
        
        self.network.distribute_hydrogen(400)
        
        total_satisfied = sum(dp['satisfied_demand'] for dp in self.network.demand_points)
        self.assertEqual(total_satisfied, 400)

    def test_insufficient_hydrogen_for_all_demands(self):
        self.network.add_demand_point('LOC-1', 500, priority=1)
        self.network.add_demand_point('LOC-2', 500, priority=2)
        
        self.network.distribute_hydrogen(600)
        
        total_satisfied = sum(dp['satisfied_demand'] for dp in self.network.demand_points)
        self.assertLess(total_satisfied, 1000)

    def test_network_performance(self):
        self.network.add_demand_point('LOC-1', 500, priority=1)
        self.network.add_demand_point('LOC-2', 300, priority=2)
        
        self.network.distribute_hydrogen(600)
        
        performance = self.network.get_network_performance()
        
        self.assertIn('total_demand', performance)
        self.assertIn('total_satisfied', performance)
        self.assertIn('satisfaction_rate', performance)

    def test_satisfaction_rate_calculation(self):
        self.network.add_demand_point('LOC-1', 500, priority=1)
        self.network.distribute_hydrogen(250)
        
        performance = self.network.get_network_performance()
        self.assertLess(performance['satisfaction_rate'], 100)


class TestMultipleRoutes(unittest.TestCase):
    
    def test_route_selection_optimization(self):
        config = {'primary_method': 'pipeline'}
        transportation = HydrogenTransportation(config)
        
        initial_routes = len(transportation.routes)
        
        for amount in [500, 1000, 2000]:
            route = transportation._select_best_route(amount)
            self.assertIsNotNone(route)

    def test_cumulative_transport_efficiency(self):
        config = {'primary_method': 'pipeline'}
        transportation = HydrogenTransportation(config)
        
        amounts = [100, 200, 300, 400]
        for amount in amounts:
            transportation.transport_hydrogen(amount)
        
        status = transportation.get_network_status()
        self.assertGreater(status['total_transported'], 0)


if __name__ == '__main__':
    unittest.main()