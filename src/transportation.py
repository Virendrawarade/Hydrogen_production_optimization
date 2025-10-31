import random
import math

class TransportationRoute:
    def __init__(self, route_id: str, distance: float, transport_method: str):
        self.route_id = route_id
        self.distance = distance
        self.transport_method = transport_method
        self.capacity = self._get_capacity()
        self.loss_percentage = self._get_loss_percentage()
        self.current_load = 0.0
        self.total_delivered = 0.0

    def _get_capacity(self) -> float:
        capacity_map = {
            'pipeline': 5000.0,
            'truck': 500.0,
            'rail': 1500.0,
            'ship': 10000.0
        }
        return capacity_map.get(self.transport_method, 1000.0)

    def _get_loss_percentage(self) -> float:
        loss_map = {
            'pipeline': 0.001 * self.distance / 100,
            'truck': 0.002 * self.distance / 1000,
            'rail': 0.001 * self.distance / 500,
            'ship': 0.0005 * self.distance / 5000
        }
        return min(loss_map.get(self.transport_method, 0.01), 0.1)

    def transport(self, amount: float) -> float:
        loadable_amount = min(amount, self.capacity - self.current_load)
        self.current_load += loadable_amount
        
        loss = self.current_load * self.loss_percentage
        delivered = self.current_load - loss
        
        self.current_load = 0.0
        self.total_delivered += delivered
        
        return delivered

    def get_status(self) -> dict:
        return {
            'route_id': self.route_id,
            'distance': self.distance,
            'method': self.transport_method,
            'capacity': self.capacity,
            'current_load': self.current_load,
            'total_delivered': self.total_delivered,
            'efficiency': (1 - self.loss_percentage) * 100
        }


class HydrogenTransportation:
    def __init__(self, config: dict):
        self.config = config
        self.routes = []
        self.total_transported = 0.0
        self.total_losses = 0.0
        self._initialize_routes()

    def _initialize_routes(self):
        default_routes = [
            TransportationRoute('PIPE-001', 150.0, 'pipeline'),
            TransportationRoute('TRUCK-001', 200.0, 'truck'),
            TransportationRoute('RAIL-001', 300.0, 'rail'),
            TransportationRoute('SHIP-001', 500.0, 'ship')
        ]
        self.routes = default_routes

    def transport_hydrogen(self, amount: float) -> float:
        best_route = self._select_best_route(amount)
        
        if best_route is None:
            return 0.0
        
        delivered = best_route.transport(amount)
        losses = amount - delivered
        
        self.total_transported += delivered
        self.total_losses += losses
        
        return delivered

    def _select_best_route(self, amount: float) -> TransportationRoute:
        available_routes = [r for r in self.routes if r.capacity >= amount]
        
        if not available_routes:
            available_routes = self.routes
        
        best_route = min(available_routes, key=lambda r: r.loss_percentage)
        return best_route

    def add_route(self, route: TransportationRoute):
        self.routes.append(route)

    def get_network_status(self) -> dict:
        total_capacity = sum(r.capacity for r in self.routes)
        total_efficiency = sum(r.get_status()['efficiency'] for r in self.routes) / len(self.routes)
        
        return {
            'total_routes': len(self.routes),
            'total_capacity': total_capacity,
            'total_transported': self.total_transported,
            'total_losses': self.total_losses,
            'network_efficiency': (1 - (self.total_losses / (self.total_transported + self.total_losses))) * 100 if (self.total_transported + self.total_losses) > 0 else 0,
            'average_route_efficiency': total_efficiency,
            'routes': [r.get_status() for r in self.routes]
        }


class TransportationNetwork:
    def __init__(self):
        self.transportation_systems = []
        self.demand_points = []
        self.distribution_logs = []

    def add_transportation_system(self, system: HydrogenTransportation):
        self.transportation_systems.append(system)

    def add_demand_point(self, location_id: str, demand: float, priority: int = 1):
        self.demand_points.append({
            'location_id': location_id,
            'demand': demand,
            'priority': priority,
            'satisfied_demand': 0.0
        })

    def distribute_hydrogen(self, available_hydrogen: float):
        sorted_demands = sorted(self.demand_points, key=lambda x: x['priority'], reverse=True)
        remaining_hydrogen = available_hydrogen
        
        for demand_point in sorted_demands:
            allocation = min(remaining_hydrogen, demand_point['demand'])
            demand_point['satisfied_demand'] += allocation
            remaining_hydrogen -= allocation
            
            self.distribution_logs.append({
                'location': demand_point['location_id'],
                'allocated': allocation,
                'satisfied': demand_point['satisfied_demand'],
                'demand': demand_point['demand']
            })

    def get_network_performance(self) -> dict:
        total_demand = sum(dp['demand'] for dp in self.demand_points)
        total_satisfied = sum(dp['satisfied_demand'] for dp in self.demand_points)
        
        return {
            'total_demand': total_demand,
            'total_satisfied': total_satisfied,
            'satisfaction_rate': (total_satisfied / total_demand * 100) if total_demand > 0 else 0,
            'demand_points': self.demand_points
        }