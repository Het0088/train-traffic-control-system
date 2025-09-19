const { v4: uuidv4 } = require('uuid');

class SimulationEngine {
  constructor() {
    this.activeSimulations = new Map();
    this.trainDatabase = this.initializeTrainDatabase();
  }

  initializeTrainDatabase() {
    return [
      { id: 'T001', type: 'express', priority: 9, route: 'Mumbai-Delhi', status: 'running' },
      { id: 'T002', type: 'passenger', priority: 7, route: 'Local-1', status: 'scheduled' },
      { id: 'T003', type: 'freight', priority: 4, route: 'Cargo-Route', status: 'delayed' },
      { id: 'T004', type: 'express', priority: 8, route: 'Chennai-Kolkata', status: 'running' },
      { id: 'T005', type: 'passenger', priority: 6, route: 'Duranto-Express', status: 'scheduled' },
      { id: 'T006', type: 'freight', priority: 5, route: 'Goods-Route', status: 'running' },
      { id: 'T007', type: 'passenger', priority: 6, route: 'Local-2', status: 'scheduled' }
    ];
  }

  async runScenario(scenario) {
    const simulationId = uuidv4();
    const result = {
      simulationId,
      scenario: scenario.name,
      duration: scenario.duration || 60,
      results: this.simulateTrafficFlow(scenario),
      metrics: this.calculateScenarioMetrics(scenario),
      recommendations: ['Optimize signal timing', 'Consider rerouting freight trains']
    };

    this.activeSimulations.set(simulationId, result);
    return result;
  }

  simulateTrafficFlow(scenario) {
    return {
      throughput: Math.floor(Math.random() * 20) + 15,
      averageDelay: Math.floor(Math.random() * 10) + 2,
      conflicts: Math.floor(Math.random() * 3),
      efficiency: Math.floor(Math.random() * 20) + 80
    };
  }

  calculateScenarioMetrics(scenario) {
    return {
      totalTrains: 25,
      onTimePerformance: 87,
      resourceUtilization: 92,
      safetScore: 95
    };
  }

  getRealtimeUpdates() {
    return this.trainDatabase.map(train => ({
      ...train,
      position: Math.floor(Math.random() * 100),
      speed: Math.floor(Math.random() * 80) + 40,
      delay: Math.floor(Math.random() * 15),
      lastUpdate: new Date()
    }));
  }
}

module.exports = SimulationEngine;