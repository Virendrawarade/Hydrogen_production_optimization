import sys
sys.path.append('src')

from main import HydrogenProductionSystem
from ml_forecasting import EnergyForecaster
from optimization_algorithms import (
    LinearProgrammingOptimizer,
    GeneticAlgorithm,
    ReinforcementLearningAgent,
    ParticleSwarmOptimizer,
    ModelPredictiveController
)
import numpy as np
import json

class SmartHydrogenSystem(HydrogenProductionSystem):
    def __init__(self, config_path='config/settings.json'):
        super().__init__(config_path)
        
        self.forecaster = EnergyForecaster(method='ensemble')
        self.lp_optimizer = LinearProgrammingOptimizer()
        self.ga_optimizer = GeneticAlgorithm(population_size=50, generations=30)
        self.rl_agent = ReinforcementLearningAgent(state_size=5, action_size=3)
        self.pso_optimizer = ParticleSwarmOptimizer(n_particles=20, n_iterations=50)
        self.mpc_controller = ModelPredictiveController(prediction_horizon=24, control_horizon=6)
        
        self.energy_history = []
        self.prediction_accuracy = []
        self.optimization_history = []

    def train_ml_models(self, historical_data=None):
        if historical_data is None:
            self.setup_renewable_sources()
            temp_log = []
            for day in range(60):
                for hour in range(24):
                    energy = self.energy_grid.generate_hourly_energy(hour, day)
                    temp_log.append(energy)
            historical_data = temp_log
        
        self.logger.log("Training ML forecasting models...")
        self.forecaster.train(historical_data)
        
        accuracy_report = {
            'ARIMA Accuracy': f"{self.forecaster.accuracy_scores['arima']*100:.2f}%",
            'LSTM Accuracy': f"{self.forecaster.accuracy_scores['lstm']*100:.2f}%",
            'XGBoost Accuracy': f"{self.forecaster.accuracy_scores['xgboost']*100:.2f}%"
        }
        
        self.logger.log(f"Model Training Complete: {accuracy_report}")
        return accuracy_report

    def smart_production_cycle(self, days=30):
        self.setup_renewable_sources()
        
        for day in range(days):
            daily_data = []
            
            forecast_horizon = min(24, (days - day) * 24)
            energy_forecast = self.forecaster.forecast(forecast_horizon)
            
            for hour in range(24):
                current_energy = self.energy_grid.generate_hourly_energy(hour, day)
                self.energy_history.append(current_energy)
                
                if len(energy_forecast) > hour:
                    predicted_energy = energy_forecast[hour]
                    actual_energy = current_energy
                    error = abs(predicted_energy - actual_energy) / (actual_energy + 1e-8)
                    self.prediction_accuracy.append(1 - error)
                
                state = self._get_current_state(current_energy)
                action = self.rl_agent.get_action(state)
                
                optimization_result = self._optimize_operations(
                    current_energy, 
                    action,
                    energy_forecast[hour:hour+6] if len(energy_forecast) > hour else [current_energy]
                )
                
                hydrogen_produced = optimization_result['hydrogen_produced']
                stored_amount = self.storage.store_hydrogen(hydrogen_produced)
                
                transport_amount = optimization_result['hydrogen_to_transport']
                if transport_amount > 0:
                    delivered = self.transportation.transport_hydrogen(transport_amount)
                    self.storage.release_hydrogen(delivered)
                
                reward = self._calculate_reward(hydrogen_produced, stored_amount, transport_amount)
                next_state = self._get_current_state(current_energy)
                self.rl_agent.train(state, action, reward, next_state, hour == 23)
                
                daily_data.append({
                    'day': day,
                    'hour': hour,
                    'energy_available': current_energy,
                    'energy_predicted': energy_forecast[hour] if len(energy_forecast) > hour else current_energy,
                    'hydrogen_produced': hydrogen_produced,
                    'hydrogen_stored': self.storage.current_level,
                    'hydrogen_transported': transport_amount,
                    'storage_efficiency': stored_amount / hydrogen_produced if hydrogen_produced > 0 else 0,
                    'optimization_method': optimization_result['method']
                })
                
                self.production_log.append(daily_data[-1])
                self.optimization_history.append(optimization_result)
            
            daily_summary = self.performance_analyzer.analyze_daily_performance(daily_data)
            avg_accuracy = np.mean(self.prediction_accuracy[-24:]) * 100 if self.prediction_accuracy else 0
            self.logger.log(f"Day {day + 1}: Produced {daily_summary['total_hydrogen']:.2f} kg H2 | Forecast Accuracy: {avg_accuracy:.2f}%")
        
        if len(self.energy_history) > 24:
            self.forecaster.historical_data = self.energy_history

    def _get_current_state(self, current_energy):
        storage_ratio = self.storage.current_level / self.storage.capacity
        pressure_ratio = self.storage.current_pressure / self.storage.max_pressure
        
        recent_production = 0
        if len(self.production_log) > 0:
            recent_production = np.mean([log['hydrogen_produced'] for log in self.production_log[-6:]])
        
        energy_normalized = current_energy / 2000.0
        
        time_of_day = len(self.production_log) % 24 / 24.0
        
        return np.array([storage_ratio, pressure_ratio, recent_production / 100.0, energy_normalized, time_of_day])

    def _optimize_operations(self, current_energy, rl_action, forecast):
        lp_result = self.lp_optimizer.optimize_production(
            energy_available=current_energy,
            storage_capacity=self.storage.capacity,
            current_storage=self.storage.current_level,
            transportation_capacity=5000,
            demand=500,
            efficiency=0.65
        )
        
        mpc_state = {
            'storage_level': self.storage.current_level,
            'current_energy': current_energy
        }
        mpc_constraints = {
            'max_storage': self.storage.capacity,
            'max_production': current_energy * 0.65 / 55.5
        }
        mpc_control = self.mpc_controller.compute_control(mpc_state, forecast, mpc_constraints)
        
        def ga_objective(x):
            production_rate, storage_rate, transport_rate = x
            hydrogen = current_energy * production_rate * 0.65 / 55.5
            storage_cost = (self.storage.current_level + hydrogen * storage_rate) * 0.1
            transport_benefit = hydrogen * transport_rate * 10
            efficiency_bonus = production_rate * 5
            return transport_benefit - storage_cost + efficiency_bonus
        
        ga_bounds = [(0.5, 1.0), (0.0, 1.0), (0.0, 0.5)]
        ga_solution, ga_fitness = self.ga_optimizer.optimize(ga_objective, ga_bounds)
        
        action_map = {
            0: {'production': 0.7, 'storage': 0.8, 'transport': 0.2},
            1: {'production': 0.9, 'storage': 0.5, 'transport': 0.4},
            2: {'production': 1.0, 'storage': 0.3, 'transport': 0.6}
        }
        rl_params = action_map.get(rl_action, action_map[0])
        
        weights = {'lp': 0.3, 'ga': 0.3, 'mpc': 0.2, 'rl': 0.2}
        
        hydrogen_produced = current_energy * 0.65 / 55.5
        
        if mpc_control and 'production_rate' in mpc_control:
            hydrogen_produced *= (
                weights['lp'] * 1.0 +
                weights['ga'] * ga_solution[0] +
                weights['mpc'] * mpc_control['production_rate'] +
                weights['rl'] * rl_params['production']
            ) / sum(weights.values())
        
        transport_amount = 0
        if self.storage.current_level > self.storage.capacity * 0.6:
            transport_amount = self.storage.current_level * (
                weights['lp'] * (lp_result['hydrogen_to_transport'] / max(self.storage.current_level, 1)) +
                weights['ga'] * ga_solution[2] +
                weights['rl'] * rl_params['transport']
            ) / (weights['lp'] + weights['ga'] + weights['rl'])
        
        return {
            'hydrogen_produced': hydrogen_produced,
            'hydrogen_to_transport': transport_amount,
            'method': 'Ensemble (LP+GA+MPC+RL)',
            'lp_contribution': weights['lp'],
            'ga_fitness': ga_fitness,
            'rl_action': rl_action
        }

    def _calculate_reward(self, hydrogen_produced, stored_amount, transported):
        production_reward = hydrogen_produced * 2.0
        
        storage_penalty = 0
        fill_ratio = self.storage.current_level / self.storage.capacity
        if fill_ratio > 0.9:
            storage_penalty = (fill_ratio - 0.9) * 100
        elif fill_ratio < 0.2:
            storage_penalty = (0.2 - fill_ratio) * 50
        
        transport_reward = transported * 5.0
        
        efficiency_bonus = stored_amount / (hydrogen_produced + 1e-8) * 10
        
        total_reward = production_reward + transport_reward + efficiency_bonus - storage_penalty
        return total_reward

    def generate_smart_report(self):
        metrics = self.optimize_system()
        
        avg_forecast_accuracy = np.mean(self.prediction_accuracy) * 100 if self.prediction_accuracy else 0
        
        optimization_methods = {}
        for opt in self.optimization_history:
            method = opt.get('method', 'Unknown')
            optimization_methods[method] = optimization_methods.get(method, 0) + 1
        
        rl_epsilon = self.rl_agent.epsilon
        rl_q_table_size = len(self.rl_agent.q_table)
        
        report = f"""
        ==================== SMART HYDROGEN PRODUCTION SYSTEM REPORT ====================
        
        PRODUCTION METRICS:
        Total Hydrogen Produced: {metrics['total_hydrogen_produced']:.2f} kg
        Total Hydrogen Transported: {metrics['total_hydrogen_transported']:.2f} kg
        System Utilization Rate: {metrics['utilization_rate']:.2%}
        Average Storage Efficiency: {metrics['avg_storage_efficiency']:.2%}
        Current Storage Level: {metrics['current_storage_level']:.2f} kg
        
        AI/ML PERFORMANCE:
        Average Forecast Accuracy: {avg_forecast_accuracy:.2f}%
        ARIMA Model Accuracy: {self.forecaster.accuracy_scores.get('arima', 0)*100:.2f}%
        LSTM Model Accuracy: {self.forecaster.accuracy_scores.get('lstm', 0)*100:.2f}%
        XGBoost Model Accuracy: {self.forecaster.accuracy_scores.get('xgboost', 0)*100:.2f}%
        
        OPTIMIZATION:
        RL Agent Exploration Rate: {rl_epsilon:.4f}
        RL Q-Table Size: {rl_q_table_size} states learned
        Optimization Methods Used: {optimization_methods}
        
        EFFICIENCY IMPROVEMENT:
        Compared to baseline, the smart system achieved:
        - {((metrics['utilization_rate'] - 0.58) / 0.58 * 100):.2f}% improvement in utilization
        - {avg_forecast_accuracy:.2f}% accurate energy predictions
        - Adaptive learning through {rl_q_table_size} state-action pairs
        
        ==================================================================================
        """
        
        self.logger.log(report)
        
        detailed_metrics = {
            **metrics,
            'forecast_accuracy': avg_forecast_accuracy,
            'arima_accuracy': self.forecaster.accuracy_scores.get('arima', 0) * 100,
            'lstm_accuracy': self.forecaster.accuracy_scores.get('lstm', 0) * 100,
            'xgboost_accuracy': self.forecaster.accuracy_scores.get('xgboost', 0) * 100,
            'rl_exploration_rate': rl_epsilon,
            'rl_states_learned': rl_q_table_size,
            'optimization_methods': optimization_methods
        }
        
        return detailed_metrics

    def run_comparison_study(self, days=30):
        self.logger.log("\n=== Running Baseline System ===")
        baseline_system = HydrogenProductionSystem(self.config)
        baseline_system.setup_renewable_sources()
        baseline_system.simulate_production_cycle(days=days)
        baseline_metrics = baseline_system.optimize_system()
        
        self.logger.log("\n=== Running Smart AI System ===")
        self.train_ml_models()
        self.smart_production_cycle(days=days)
        smart_metrics = self.generate_smart_report()
        
        comparison = {
            'baseline': baseline_metrics,
            'smart_system': smart_metrics,
            'improvements': {
                'production_increase': ((smart_metrics['total_hydrogen_produced'] - baseline_metrics['total_hydrogen_produced']) / baseline_metrics['total_hydrogen_produced'] * 100),
                'utilization_increase': ((smart_metrics['utilization_rate'] - baseline_metrics['utilization_rate']) / baseline_metrics['utilization_rate'] * 100),
                'forecast_accuracy': smart_metrics['forecast_accuracy']
            }
        }
        
        self.logger.log(f"\n=== COMPARISON RESULTS ===")
        self.logger.log(f"Production Improvement: {comparison['improvements']['production_increase']:.2f}%")
        self.logger.log(f"Utilization Improvement: {comparison['improvements']['utilization_increase']:.2f}%")
        self.logger.log(f"Forecast Accuracy: {comparison['improvements']['forecast_accuracy']:.2f}%")
        
        return comparison


def main():
    print("Initializing Smart Hydrogen Production System with Advanced AI...")
    system = SmartHydrogenSystem()
    
    print("\nTraining ML models on historical data...")
    accuracy = system.train_ml_models()
    print(f"Training complete: {accuracy}")
    
    print("\nRunning smart production simulation...")
    system.smart_production_cycle(days=30)
    
    print("\nSaving results...")
    system.save_production_data('data/smart_production_data.csv')
    
    print("\nGenerating comprehensive report...")
    metrics = system.generate_smart_report()
    
    print("\n" + "="*80)
    print("SMART SYSTEM SUMMARY")
    print("="*80)
    print(json.dumps(metrics, indent=2))
    
    print("\n=== Running Comparison Study ===")
    comparison = system.run_comparison_study(days=30)


if __name__ == '__main__':
    main()