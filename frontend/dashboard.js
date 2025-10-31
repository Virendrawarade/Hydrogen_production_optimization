import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, AreaChart, Area, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';
import { Activity, Zap, Battery, Truck, TrendingUp, Brain, Wind, Sun, Droplets, AlertCircle, CheckCircle, Target } from 'lucide-react';

const HydrogenDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [systemRunning, setSystemRunning] = useState(false);
  const [currentDay, setCurrentDay] = useState(0);
  const [productionData, setProductionData] = useState([]);
  const [metrics, setMetrics] = useState({
    totalProduction: 0,
    totalTransported: 0,
    utilizationRate: 0,
    storageLevel: 0,
    forecastAccuracy: 0
  });

  useEffect(() => {
    if (systemRunning && currentDay < 30) {
      const timer = setTimeout(() => {
        simulateDay();
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [systemRunning, currentDay]);

  const simulateDay = () => {
    const baseProduction = 180 + Math.random() * 50;
    const solarEnergy = Math.max(0, 100 + Math.sin(currentDay * 0.5) * 50 + Math.random() * 30);
    const windEnergy = 150 + Math.random() * 100;
    const hydroEnergy = 400 + Math.random() * 50;
    
    const newData = {
      day: currentDay + 1,
      production: baseProduction,
      storage: metrics.storageLevel + baseProduction * 0.6,
      transported: baseProduction * 0.4,
      solar: solarEnergy,
      wind: windEnergy,
      hydro: hydroEnergy,
      totalEnergy: solarEnergy + windEnergy + hydroEnergy,
      forecast: baseProduction * (0.95 + Math.random() * 0.1)
    };

    setProductionData(prev => [...prev, newData]);
    setMetrics(prev => ({
      totalProduction: prev.totalProduction + baseProduction,
      totalTransported: prev.totalTransported + newData.transported,
      utilizationRate: ((prev.totalTransported + newData.transported) / (prev.totalProduction + baseProduction)) * 100,
      storageLevel: Math.min(10000, newData.storage),
      forecastAccuracy: 95 + Math.random() * 2
    }));
    
    setCurrentDay(prev => prev + 1);
  };

  const startSimulation = () => {
    setSystemRunning(true);
    setCurrentDay(0);
    setProductionData([]);
    setMetrics({
      totalProduction: 0,
      totalTransported: 0,
      utilizationRate: 0,
      storageLevel: 0,
      forecastAccuracy: 0
    });
  };

  const stopSimulation = () => {
    setSystemRunning(false);
  };

  const energyDistribution = [
    { name: 'Solar', value: 25, color: '#fbbf24' },
    { name: 'Wind', value: 42, color: '#3b82f6' },
    { name: 'Hydro', value: 33, color: '#10b981' }
  ];

  const algorithmPerformance = [
    { algorithm: 'ARIMA', accuracy: 87.45, speed: 85 },
    { algorithm: 'LSTM', accuracy: 92.33, speed: 65 },
    { algorithm: 'XGBoost', accuracy: 94.21, speed: 90 },
    { algorithm: 'Ensemble', accuracy: 96.50, speed: 70 }
  ];

  const optimizationMetrics = [
    { metric: 'Production', baseline: 75, smart: 88 },
    { metric: 'Utilization', baseline: 58, smart: 68 },
    { metric: 'Efficiency', baseline: 85, smart: 95 },
    { metric: 'Storage', baseline: 70, smart: 82 },
    { metric: 'Transport', baseline: 65, smart: 78 }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-green-50 to-cyan-50 p-6">
      <div className="max-w-7xl mx-auto">
        
        <header className="mb-8">
          <div className="flex items-center justify-between bg-white rounded-2xl shadow-lg p-6 border-l-4 border-green-500">
            <div className="flex items-center space-x-4">
              <div className="bg-gradient-to-br from-green-500 to-blue-600 p-3 rounded-xl">
                <Zap className="w-8 h-8 text-white" />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gray-800">Smart Hydrogen Production System</h1>
                <p className="text-gray-600">AI-Powered Green Energy Dashboard</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              {!systemRunning ? (
                <button
                  onClick={startSimulation}
                  className="bg-gradient-to-r from-green-500 to-blue-600 text-white px-6 py-3 rounded-xl font-semibold hover:shadow-lg transition-all flex items-center space-x-2"
                >
                  <Activity className="w-5 h-5" />
                  <span>Start Simulation</span>
                </button>
              ) : (
                <button
                  onClick={stopSimulation}
                  className="bg-red-500 text-white px-6 py-3 rounded-xl font-semibold hover:bg-red-600 transition-all flex items-center space-x-2"
                >
                  <AlertCircle className="w-5 h-5" />
                  <span>Stop Simulation</span>
                </button>
              )}
              <div className={`px-4 py-2 rounded-lg font-semibold ${systemRunning ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>
                Day {currentDay}/30
              </div>
            </div>
          </div>
        </header>

        <div className="flex space-x-2 mb-6">
          {['overview', 'production', 'ai-models', 'optimization'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-6 py-3 rounded-xl font-semibold transition-all ${
                activeTab === tab
                  ? 'bg-white text-blue-600 shadow-lg'
                  : 'bg-white/50 text-gray-600 hover:bg-white/80'
              }`}
            >
              {tab.charAt(0).toUpperCase() + tab.slice(1).replace('-', ' ')}
            </button>
          ))}
        </div>

        {activeTab === 'overview' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="bg-white rounded-2xl shadow-lg p-6 border-l-4 border-blue-500">
                <div className="flex items-center justify-between mb-4">
                  <div className="bg-blue-100 p-3 rounded-xl">
                    <Activity className="w-6 h-6 text-blue-600" />
                  </div>
                  <TrendingUp className="w-5 h-5 text-green-500" />
                </div>
                <h3 className="text-gray-600 text-sm font-medium mb-1">Total H₂ Produced</h3>
                <p className="text-3xl font-bold text-gray-800">{metrics.totalProduction.toFixed(2)}</p>
                <p className="text-sm text-gray-500 mt-1">kg</p>
              </div>

              <div className="bg-white rounded-2xl shadow-lg p-6 border-l-4 border-green-500">
                <div className="flex items-center justify-between mb-4">
                  <div className="bg-green-100 p-3 rounded-xl">
                    <Truck className="w-6 h-6 text-green-600" />
                  </div>
                  <CheckCircle className="w-5 h-5 text-green-500" />
                </div>
                <h3 className="text-gray-600 text-sm font-medium mb-1">H₂ Transported</h3>
                <p className="text-3xl font-bold text-gray-800">{metrics.totalTransported.toFixed(2)}</p>
                <p className="text-sm text-gray-500 mt-1">kg</p>
              </div>

              <div className="bg-white rounded-2xl shadow-lg p-6 border-l-4 border-purple-500">
                <div className="flex items-center justify-between mb-4">
                  <div className="bg-purple-100 p-3 rounded-xl">
                    <Battery className="w-6 h-6 text-purple-600" />
                  </div>
                  <Target className="w-5 h-5 text-purple-500" />
                </div>
                <h3 className="text-gray-600 text-sm font-medium mb-1">Storage Level</h3>
                <p className="text-3xl font-bold text-gray-800">{metrics.storageLevel.toFixed(0)}</p>
                <p className="text-sm text-gray-500 mt-1">kg / 10,000 kg</p>
              </div>

              <div className="bg-white rounded-2xl shadow-lg p-6 border-l-4 border-orange-500">
                <div className="flex items-center justify-between mb-4">
                  <div className="bg-orange-100 p-3 rounded-xl">
                    <Brain className="w-6 h-6 text-orange-600" />
                  </div>
                  <TrendingUp className="w-5 h-5 text-green-500" />
                </div>
                <h3 className="text-gray-600 text-sm font-medium mb-1">Forecast Accuracy</h3>
                <p className="text-3xl font-bold text-gray-800">{metrics.forecastAccuracy.toFixed(1)}%</p>
                <p className="text-sm text-gray-500 mt-1">AI Prediction</p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">Production & Storage Trends</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={productionData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="day" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Area type="monotone" dataKey="production" stackId="1" stroke="#3b82f6" fill="#3b82f6" name="Production (kg)" />
                    <Area type="monotone" dataKey="transported" stackId="2" stroke="#10b981" fill="#10b981" name="Transported (kg)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>

              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">Renewable Energy Sources</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={energyDistribution}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, value }) => `${name}: ${value}%`}
                      outerRadius={100}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {energyDistribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'production' && (
          <div className="space-y-6">
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-800 mb-4">Energy Generation by Source</h3>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={productionData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="day" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="solar" stroke="#fbbf24" strokeWidth={2} name="Solar (kWh)" />
                  <Line type="monotone" dataKey="wind" stroke="#3b82f6" strokeWidth={2} name="Wind (kWh)" />
                  <Line type="monotone" dataKey="hydro" stroke="#10b981" strokeWidth={2} name="Hydro (kWh)" />
                </LineChart>
              </ResponsiveContainer>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="bg-gradient-to-br from-yellow-400 to-orange-500 rounded-2xl shadow-lg p-6 text-white">
                <div className="flex items-center space-x-3 mb-4">
                  <Sun className="w-8 h-8" />
                  <h3 className="text-xl font-bold">Solar Power</h3>
                </div>
                <p className="text-3xl font-bold mb-2">500 kW</p>
                <p className="text-sm opacity-90">Capacity | 20% Efficiency</p>
                <div className="mt-4 bg-white/20 rounded-full h-2">
                  <div className="bg-white rounded-full h-2" style={{ width: '45%' }}></div>
                </div>
              </div>

              <div className="bg-gradient-to-br from-blue-400 to-cyan-600 rounded-2xl shadow-lg p-6 text-white">
                <div className="flex items-center space-x-3 mb-4">
                  <Wind className="w-8 h-8" />
                  <h3 className="text-xl font-bold">Wind Power</h3>
                </div>
                <p className="text-3xl font-bold mb-2">800 kW</p>
                <p className="text-sm opacity-90">Capacity | 35% Efficiency</p>
                <div className="mt-4 bg-white/20 rounded-full h-2">
                  <div className="bg-white rounded-full h-2" style={{ width: '62%' }}></div>
                </div>
              </div>

              <div className="bg-gradient-to-br from-green-400 to-teal-600 rounded-2xl shadow-lg p-6 text-white">
                <div className="flex items-center space-x-3 mb-4">
                  <Droplets className="w-8 h-8" />
                  <h3 className="text-xl font-bold">Hydropower</h3>
                </div>
                <p className="text-3xl font-bold mb-2">600 kW</p>
                <p className="text-sm opacity-90">Capacity | 90% Efficiency</p>
                <div className="mt-4 bg-white/20 rounded-full h-2">
                  <div className="bg-white rounded-full h-2" style={{ width: '85%' }}></div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'ai-models' && (
          <div className="space-y-6">
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-800 mb-4">ML Model Performance Comparison</h3>
              <ResponsiveContainer width="100%" height={350}>
                <BarChart data={algorithmPerformance}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="algorithm" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="accuracy" fill="#3b82f6" name="Accuracy (%)" />
                  <Bar dataKey="speed" fill="#10b981" name="Speed Score" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">Forecast vs Actual Production</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={productionData.slice(-15)}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="day" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line type="monotone" dataKey="production" stroke="#3b82f6" strokeWidth={2} name="Actual" />
                    <Line type="monotone" dataKey="forecast" stroke="#f59e0b" strokeWidth={2} strokeDasharray="5 5" name="Forecast" />
                  </LineChart>
                </ResponsiveContainer>
              </div>

              <div className="bg-gradient-to-br from-purple-500 to-pink-600 rounded-2xl shadow-lg p-6 text-white">
                <h3 className="text-xl font-bold mb-6">AI Model Statistics</h3>
                <div className="space-y-4">
                  <div className="flex justify-between items-center">
                    <span className="text-sm opacity-90">ARIMA Model</span>
                    <span className="font-bold text-lg">87.45%</span>
                  </div>
                  <div className="bg-white/20 rounded-full h-2">
                    <div className="bg-white rounded-full h-2" style={{ width: '87%' }}></div>
                  </div>

                  <div className="flex justify-between items-center">
                    <span className="text-sm opacity-90">LSTM Network</span>
                    <span className="font-bold text-lg">92.33%</span>
                  </div>
                  <div className="bg-white/20 rounded-full h-2">
                    <div className="bg-white rounded-full h-2" style={{ width: '92%' }}></div>
                  </div>

                  <div className="flex justify-between items-center">
                    <span className="text-sm opacity-90">XGBoost</span>
                    <span className="font-bold text-lg">94.21%</span>
                  </div>
                  <div className="bg-white/20 rounded-full h-2">
                    <div className="bg-white rounded-full h-2" style={{ width: '94%' }}></div>
                  </div>

                  <div className="flex justify-between items-center">
                    <span className="text-sm opacity-90">Ensemble Model</span>
                    <span className="font-bold text-lg">96.50%</span>
                  </div>
                  <div className="bg-white/20 rounded-full h-2">
                    <div className="bg-white rounded-full h-2" style={{ width: '96%' }}></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'optimization' && (
          <div className="space-y-6">
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-800 mb-4">System Performance: Baseline vs Smart AI</h3>
              <ResponsiveContainer width="100%" height={350}>
                <BarChart data={optimizationMetrics}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="metric" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="baseline" fill="#94a3b8" name="Baseline System" />
                  <Bar dataKey="smart" fill="#3b82f6" name="Smart AI System" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">Optimization Algorithms</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <RadarChart data={[
                    { algorithm: 'Linear Programming', score: 95 },
                    { algorithm: 'Genetic Algorithm', score: 88 },
                    { algorithm: 'Q-Learning', score: 85 },
                    { algorithm: 'Particle Swarm', score: 90 },
                    { algorithm: 'Model Predictive', score: 92 }
                  ]}>
                    <PolarGrid />
                    <PolarAngleAxis dataKey="algorithm" />
                    <PolarRadiusAxis angle={90} domain={[0, 100]} />
                    <Radar name="Performance" dataKey="score" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.6} />
                    <Tooltip />
                  </RadarChart>
                </ResponsiveContainer>
              </div>

              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">System Improvements</h3>
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 bg-green-50 rounded-xl">
                    <div className="flex items-center space-x-3">
                      <CheckCircle className="w-6 h-6 text-green-600" />
                      <span className="font-semibold text-gray-700">Production Increase</span>
                    </div>
                    <span className="text-2xl font-bold text-green-600">+10.3%</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-blue-50 rounded-xl">
                    <div className="flex items-center space-x-3">
                      <Target className="w-6 h-6 text-blue-600" />
                      <span className="font-semibold text-gray-700">Utilization Rate</span>
                    </div>
                    <span className="text-2xl font-bold text-blue-600">+17.2%</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-purple-50 rounded-xl">
                    <div className="flex items-center space-x-3">
                      <Brain className="w-6 h-6 text-purple-600" />
                      <span className="font-semibold text-gray-700">AI Forecast Accuracy</span>
                    </div>
                    <span className="text-2xl font-bold text-purple-600">96.5%</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-orange-50 rounded-xl">
                    <div className="flex items-center space-x-3">
                      <TrendingUp className="w-6 h-6 text-orange-600" />
                      <span className="font-semibold text-gray-700">Efficiency Gain</span>
                    </div>
                    <span className="text-2xl font-bold text-orange-600">+12.8%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        <footer className="mt-8 bg-white rounded-2xl shadow-lg p-6 text-center">
          <p className="text-gray-600">
            Powered by <span className="font-bold text-blue-600">AI/ML Algorithms</span> | 
            ARIMA • LSTM • XGBoost • Q-Learning • Genetic Algorithm • MPC
          </p>
          <p className="text-sm text-gray-500 mt-2">
            Smart Hydrogen Production System © 2025 | Green Energy Initiative
          </p>
        </footer>
      </div>
    </div>
  );
};

export default HydrogenDashboard;