from datetime import datetime
import statistics

class Logger:
    def __init__(self, log_file: str = None):
        self.log_file = log_file
        self.logs = []

    def log(self, message: str, level: str = 'INFO'):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.logs.append(log_entry)
        print(log_entry)
        
        if self.log_file:
            with open(self.log_file, 'a') as f:
                f.write(log_entry + '\n')

    def get_logs(self) -> list:
        return self.logs

    def clear_logs(self):
        self.logs = []


class EnergyConverter:
    WATER_DENSITY = 1000
    FARADAY_CONSTANT = 96485.3329
    HYDROGEN_MOLAR_MASS = 2.016
    WATER_MOLAR_MASS = 18.015

    @staticmethod
    def energy_to_hydrogen(energy_kwh: float, efficiency: float = 0.65) -> float:
        energy_joules = energy_kwh * 3.6e6
        
        moles_hydrogen = (energy_joules / EnergyConverter.FARADAY_CONSTANT) / 2
        
        hydrogen_mass_kg = (moles_hydrogen * EnergyConverter.HYDROGEN_MOLAR_MASS) / 1000
        
        return hydrogen_mass_kg * efficiency

    @staticmethod
    def hydrogen_to_energy(hydrogen_kg: float, efficiency: float = 0.60) -> float:
        moles_hydrogen = (hydrogen_kg * 1000) / EnergyConverter.HYDROGEN_MOLAR_MASS
        
        energy_joules = moles_hydrogen * 2 * EnergyConverter.FARADAY_CONSTANT
        
        energy_kwh = energy_joules / 3.6e6
        
        return energy_kwh * efficiency

    @staticmethod
    def water_to_hydrogen(water_liters: float) -> float:
        water_mass_kg = water_liters * EnergyConverter.WATER_DENSITY / 1000
        
        moles_water = water_mass_kg * 1000 / EnergyConverter.WATER_MOLAR_MASS
        
        moles_hydrogen = moles_water * 2
        
        hydrogen_mass_kg = (moles_hydrogen * EnergyConverter.HYDROGEN_MOLAR_MASS) / 1000
        
        return hydrogen_mass_kg


class PerformanceAnalyzer:
    @staticmethod
    def analyze_daily_performance(hourly_data: list) -> dict:
        energy_values = [h['energy_available'] for h in hourly_data]
        hydrogen_values = [h['hydrogen_produced'] for h in hourly_data]
        transport_values = [h['hydrogen_transported'] for h in hourly_data]
        
        return {
            'peak_energy': max(energy_values) if energy_values else 0,
            'average_energy': statistics.mean(energy_values) if energy_values else 0,
            'total_energy': sum(energy_values),
            'peak_hydrogen_production': max(hydrogen_values) if hydrogen_values else 0,
            'average_hydrogen_production': statistics.mean(hydrogen_values) if hydrogen_values else 0,
            'total_hydrogen': sum(hydrogen_values),
            'total_hydrogen_transported': sum(transport_values),
            'utilization_rate': sum(transport_values) / sum(hydrogen_values) if sum(hydrogen_values) > 0 else 0
        }

    @staticmethod
    def analyze_period_performance(production_logs: list) -> dict:
        if not production_logs:
            return {}
        
        energy_values = [log['energy_available'] for log in production_logs]
        hydrogen_values = [log['hydrogen_produced'] for log in production_logs]
        storage_values = [log['hydrogen_stored'] for log in production_logs]
        
        return {
            'total_energy_generated': sum(energy_values),
            'average_daily_energy': statistics.mean(energy_values) if energy_values else 0,
            'max_hourly_energy': max(energy_values) if energy_values else 0,
            'min_hourly_energy': min(energy_values) if energy_values else 0,
            'total_hydrogen_produced': sum(hydrogen_values),
            'average_hydrogen_production': statistics.mean(hydrogen_values) if hydrogen_values else 0,
            'peak_hydrogen_production': max(hydrogen_values) if hydrogen_values else 0,
            'average_storage_level': statistics.mean(storage_values) if storage_values else 0,
            'peak_storage_level': max(storage_values) if storage_values else 0,
            'energy_variability': statistics.stdev(energy_values) if len(energy_values) > 1 else 0
        }

    @staticmethod
    def calculate_carbon_reduction(hydrogen_kg: float, displaced_fossil_fuel_type: str = 'natural_gas') -> dict:
        carbon_emissions = {
            'natural_gas': 2.04,
            'coal': 2.38,
            'diesel': 2.68,
            'gasoline': 2.31
        }
        
        kg_co2_per_kg_fuel = carbon_emissions.get(displaced_fossil_fuel_type, 2.04)
        
        energy_content_hydrogen = 141.9
        energy_content_fuel = {
            'natural_gas': 55.5,
            'coal': 24.0,
            'diesel': 45.5,
            'gasoline': 46.3
        }
        
        fuel_equivalent = hydrogen_kg * energy_content_hydrogen / energy_content_fuel.get(displaced_fossil_fuel_type, 55.5)
        
        carbon_saved = fuel_equivalent * kg_co2_per_kg_fuel
        
        return {
            'hydrogen_produced_kg': hydrogen_kg,
            'displaced_fuel_kg': fuel_equivalent,
            'co2_avoided_kg': carbon_saved,
            'fuel_type': displaced_fossil_fuel_type
        }


class SystemValidator:
    @staticmethod
    def validate_energy_balance(input_energy: float, output_hydrogen: float, efficiency: float) -> bool:
        expected_hydrogen = EnergyConverter.energy_to_hydrogen(input_energy, efficiency)
        tolerance = expected_hydrogen * 0.05
        
        return abs(output_hydrogen - expected_hydrogen) <= tolerance

    @staticmethod
    def validate_storage_constraints(current_level: float, capacity: float, max_pressure: float, current_pressure: float) -> bool:
        level_valid = 0 <= current_level <= capacity
        pressure_valid = 0 <= current_pressure <= max_pressure
        
        return level_valid and pressure_valid

    @staticmethod
    def validate_system_health(system_metrics: dict) -> dict:
        return {
            'energy_generation_healthy': system_metrics.get('total_energy_generated', 0) > 0,
            'hydrogen_production_healthy': system_metrics.get('total_hydrogen_produced', 0) > 0,
            'storage_operational': 0 <= system_metrics.get('current_storage_level', 0) <= system_metrics.get('max_storage', 1),
            'transportation_active': system_metrics.get('total_transported', 0) > 0,
            'efficiency_acceptable': system_metrics.get('system_efficiency', 0) > 0.5
        }