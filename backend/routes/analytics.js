const express = require('express');
const router = express.Router();

// Performance analytics endpoint
router.get('/performance', async (req, res) => {
  try {
    // Mock performance data for demo
    const performanceData = {
      metrics: {
        section_throughput: 85.2,
        average_delay: 12.5,
        on_time_performance: 78.3,
        track_utilization: 67.8,
        conflicts_resolved: 23,
        fuel_efficiency_gain: 8.5,
        passenger_satisfaction: 82.1,
        ai_decision_time: 0.8,
        optimization_scenarios: 1247,
        cost_savings: 3550000000
      },
      timestamp: new Date().toISOString()
    };
    
    res.json(performanceData);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;