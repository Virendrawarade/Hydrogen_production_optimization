import json
import csv
from datetime import datetime, timedelta
from renewable_energy import RenewableEnergySource, EnergyGrid
from hydrogen_storage import HydrogenStorage, StorageOptimizer
from transportation import HydrogenTransportation, TransportationNetwork
from utils import Logger, EnergyConverter, PerformanceAnalyzer

class HydrogenProductionSystem:
    def __init__(self, config_path='config/settings.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.logger = Logger()
        self.energy_grid = EnergyGrid()
        self.storage = HydrogenStorage(self.config['storage']['capacity'])
        self.transportation = HydrogenTransportation(self.config['transportation'])
        self.storage_optimizer = StorageOptimizer()
        self.performance_analyzer = PerformanceAnalyzer()
        self.production_log = []

    def setup_renewable_sources(self):
        solar = RenewableEnergySource(
            source_type='solar',
            capacity=self.config['solar']['capacity'],
            efficiency=self.config['solar']['efficiency']
        )
        wind = RenewableEnergySource(
            source_type='wind',
            capacity=self.config['wind']['capacity'],
            efficiency=self.config['wind']['efficiency']
        )
        hydro = RenewableEnergySource(
            source_type='hydropower',
            capacity=self.config['hydropower']['capacity'],
            efficiency=self.config['hydropower']['efficiency']
        )
        
        self.energy_grid.add_source(solar)
        self.energy_grid.add_source(wind)
        self.energy_grid.add_source(hydro)
        self.logger.log("Renewable energy sources configured")

    def simulate_production_cycle(self, days=30):
        for day in range(days):
            hourly_data = []
            for hour in range(24):
                energy_available = self.energy_grid.generate_hourly_energy(hour, day)
                
                efficiency = self.config.get('electrolysis_efficiency', 0.65)
                hydrogen_produced = EnergyConverter.energy_to_hydrogen(
                    energy_available,
                    efficiency
                )
                
                stored_amount = self.storage.store_hydrogen(hydrogen_produced)
                
                transport_amount = self.storage_optimizer.optimize_transport(
                    self.storage.current_level,
                    self.storage.capacity
                )
                
                if transport_amount > 0:
                    delivered = self.transportation.transport_hydrogen(transport_amount)
                    self.storage.release_hydrogen(delivered)
                
                hourly_data.append({
                    'day': day,
                    'hour': hour,
                    'energy_available': energy_available,
                    'hydrogen_produced': hydrogen_produced,
                    'hydrogen_stored': self.storage.current_level,
                    'hydrogen_transported': transport_amount,
                    'storage_efficiency': stored_amount / hydrogen_produced if hydrogen_produced > 0 else 0
                })
                
                self.production_log.append(hourly_data[-1])
            
            daily_summary = self.performance_analyzer.analyze_daily_performance(hourly_data)
            self.logger.log(f"Day {day + 1}: Produced {daily_summary['total_hydrogen']:.2f} kg H2")

    def optimize_system(self):
        total_produced = sum(log['hydrogen_produced'] for log in self.production_log)
        total_transported = sum(log['hydrogen_transported'] for log in self.production_log)
        avg_storage_efficiency = sum(log['storage_efficiency'] for log in self.production_log) / len(self.production_log)
        
        optimization_metrics = {
            'total_hydrogen_produced': total_produced,
            'total_hydrogen_transported': total_transported,
            'utilization_rate': total_transported / total_produced if total_produced > 0 else 0,
            'avg_storage_efficiency': avg_storage_efficiency,
            'current_storage_level': self.storage.current_level
        }
        
        return optimization_metrics

    def save_production_data(self, filename='data/production_data.csv'):
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=self.production_log[0].keys())
            writer.writeheader()
            writer.writerows(self.production_log)
        self.logger.log(f"Production data saved to {filename}")

    def generate_report(self):
        metrics = self.optimize_system()
        report = f"""
        ==================== HYDROGEN PRODUCTION SYSTEM REPORT ====================
        Total Hydrogen Produced: {metrics['total_hydrogen_produced']:.2f} kg
        Total Hydrogen Transported: {metrics['total_hydrogen_transported']:.2f} kg
        System Utilization Rate: {metrics['utilization_rate']:.2%}
        Average Storage Efficiency: {metrics['avg_storage_efficiency']:.2%}
        Current Storage Level: {metrics['current_storage_level']:.2f} kg
        =========================================================================
        """
        self.logger.log(report)
        return metrics

def main():
    system = HydrogenProductionSystem()
    system.setup_renewable_sources()
    system.simulate_production_cycle(days=30)
    system.save_production_data()
    metrics = system.generate_report()
    print(f"System Report:\n{json.dumps(metrics, indent=2)}")

if __name__ == '__main__':
    main()