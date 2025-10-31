import math
import random
from typing import List

class RenewableEnergySource:
    def __init__(self, source_type: str, capacity: float, efficiency: float):
        self.source_type = source_type
        self.capacity = capacity
        self.efficiency = efficiency
        self.current_output = 0.0

    def generate_energy(self, hour: int, day: int) -> float:
        if self.source_type == 'solar':
            output = self._solar_generation(hour, day)
        elif self.source_type == 'wind':
            output = self._wind_generation(hour, day)
        elif self.source_type == 'hydropower':
            output = self._hydro_generation(hour, day)
        else:
            output = 0.0
        
        self.current_output = output * self.efficiency
        return self.current_output

    def _solar_generation(self, hour: int, day: int) -> float:
        if hour < 6 or hour > 18:
            return 0.0
        
        peak_hour = 12
        hours_from_peak = abs(hour - peak_hour)
        curve_factor = math.cos(hours_from_peak * math.pi / 12)
        base_output = self.capacity * max(0, curve_factor)
        
        seasonal_variation = 0.8 + 0.2 * math.sin((day % 365) * 2 * math.pi / 365)
        noise = random.uniform(0.95, 1.05)
        
        return base_output * seasonal_variation * noise

    def _wind_generation(self, hour: int, day: int) -> float:
        base_output = self.capacity * 0.35
        hour_variation = 0.6 + 0.4 * math.sin((hour * 15 + day * 23) % 360 * math.pi / 180)
        daily_variation = 0.8 + 0.2 * math.sin((day * 13) % 360 * math.pi / 180)
        noise = random.uniform(0.9, 1.1)
        
        return base_output * hour_variation * daily_variation * noise

    def _hydro_generation(self, hour: int, day: int) -> float:
        base_output = self.capacity * 0.7
        seasonal_factor = 0.7 + 0.3 * math.sin((day % 365) * 2 * math.pi / 365)
        daily_variation = 0.95 + 0.05 * math.sin((hour * 30) % 360 * math.pi / 180)
        noise = random.uniform(0.98, 1.02)
        
        return base_output * seasonal_factor * daily_variation * noise

    def get_status(self) -> dict:
        return {
            'type': self.source_type,
            'capacity': self.capacity,
            'efficiency': self.efficiency,
            'current_output': self.current_output
        }


class EnergyGrid:
    def __init__(self):
        self.sources: List[RenewableEnergySource] = []
        self.total_capacity = 0.0
        self.total_output = 0.0

    def add_source(self, source: RenewableEnergySource):
        self.sources.append(source)
        self.total_capacity += source.capacity

    def generate_hourly_energy(self, hour: int, day: int) -> float:
        total_energy = 0.0
        for source in self.sources:
            energy = source.generate_energy(hour, day)
            total_energy += energy
        
        self.total_output = total_energy
        return total_energy

    def get_grid_status(self) -> dict:
        return {
            'total_capacity': self.total_capacity,
            'total_output': self.total_output,
            'utilization': self.total_output / self.total_capacity if self.total_capacity > 0 else 0,
            'sources': [source.get_status() for source in self.sources]
        }

    def get_source_by_type(self, source_type: str) -> RenewableEnergySource:
        for source in self.sources:
            if source.source_type == source_type:
                return source
        return None