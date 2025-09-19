const express = require('express');
const SimulationEngine = require('../simulation/SimulationEngine');
const router = express.Router();

const simulationEngine = new SimulationEngine();

router.post('/run', async (req, res) => {
  try {
    const scenario = req.body;
    const result = await simulationEngine.runScenario(scenario);
    res.json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/realtime', (req, res) => {
  const updates = simulationEngine.getRealtimeUpdates();
  res.json({ updates });
});

// Scenario simulation endpoint
router.post('/scenario', async (req, res) => {
  try {
    // Mock scenario simulation results for demo
    const simulationResults = {
      simulation_results: {
        throughput: 12,
        average_delay: 8.3,
        conflicts_resolved: 3,
        recommendations: [
          {
            train_number: 'T12345',
            action: 'proceed',
            reasoning: 'Clear track ahead, optimal timing'
          },
          {
            train_number: 'T67890',
            action: 'hold',
            reasoning: 'Wait for priority train clearance'
          },
          {
            train_number: 'T54321',
            action: 'reroute',
            reasoning: 'Alternative track available, reduces congestion'
          }
        ],
        scenario_duration: 45,
        fuel_savings: 12.5,
        passenger_impact: 'Minimal delays expected',
        confidence: 0.87
      },
      timestamp: new Date().toISOString()
    };
    
    res.json(simulationResults);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;