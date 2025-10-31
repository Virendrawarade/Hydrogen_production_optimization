import math

class HydrogenStorage:
    def __init__(self, capacity: float, storage_type: str = 'pressurized'):
        self.capacity = capacity
        self.current_level = 0.0
        self.storage_type = storage_type
        self.max_pressure = 700 if storage_type == 'pressurized' else 100
        self.current_pressure = 0.0
        self.leakage_rate = 0.001
        self.efficiency = 0.98

    def store_hydrogen(self, amount: float) -> float:
        available_space = self.capacity - self.current_level
        amount_to_store = min(amount, available_space)
        
        self.current_level += amount_to_store * self.efficiency
        self._update_pressure()
        
        return amount_to_store * self.efficiency

    def release_hydrogen(self, amount: float) -> float:
        amount_to_release = min(amount, self.current_level)
        self.current_level -= amount_to_release
        self._update_pressure()
        
        return amount_to_release

    def _update_pressure(self):
        if self.storage_type == 'pressurized':
            fill_percentage = self.current_level / self.capacity
            self.current_pressure = fill_percentage * self.max_pressure
        else:
            self.current_pressure = (self.current_level / self.capacity) * self.max_pressure

    def apply_leakage(self):
        leakage_amount = self.current_level * self.leakage_rate
        self.current_level -= leakage_amount
        self._update_pressure()
        return leakage_amount

    def get_fill_percentage(self) -> float:
        return (self.current_level / self.capacity) * 100 if self.capacity > 0 else 0

    def is_full(self) -> bool:
        return self.current_level >= self.capacity * 0.95

    def is_empty(self) -> bool:
        return self.current_level < self.capacity * 0.05

    def get_status(self) -> dict:
        return {
            'capacity': self.capacity,
            'current_level': self.current_level,
            'fill_percentage': self.get_fill_percentage(),
            'current_pressure': self.current_pressure,
            'max_pressure': self.max_pressure,
            'storage_type': self.storage_type,
            'is_full': self.is_full(),
            'is_empty': self.is_empty()
        }


class StorageOptimizer:
    def __init__(self):
        self.min_transport_threshold = 0.3
        self.max_transport_threshold = 0.85
        self.optimal_fill_level = 0.6

    def optimize_transport(self, current_level: float, capacity: float) -> float:
        fill_percentage = current_level / capacity if capacity > 0 else 0
        
        if fill_percentage > self.max_transport_threshold:
            transport_amount = current_level - (capacity * self.optimal_fill_level)
            return max(0, transport_amount)
        elif fill_percentage >= self.min_transport_threshold:
            return current_level * 0.2
        else:
            return 0.0

    def calculate_storage_efficiency(self, input_amount: float, output_amount: float) -> float:
        if input_amount == 0:
            return 0.0
        return output_amount / input_amount

    def predict_storage_needs(self, production_forecast: list) -> float:
        total_production = sum(production_forecast)
        average_production = total_production / len(production_forecast) if production_forecast else 0
        peak_production = max(production_forecast) if production_forecast else 0
        
        buffer_capacity = peak_production * 1.5
        return buffer_capacity

    def get_optimization_metrics(self, storage: HydrogenStorage) -> dict:
        status = storage.get_status()
        return {
            'current_fill': status['fill_percentage'],
            'transport_advisable': status['fill_percentage'] > self.max_transport_threshold * 100,
            'storage_sufficient': status['fill_percentage'] > self.min_transport_threshold * 100,
            'pressure_safe': status['current_pressure'] < status['max_pressure'] * 0.9
        }