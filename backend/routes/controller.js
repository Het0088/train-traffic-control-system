const express = require('express');
const router = express.Router();

// Controller override endpoint
router.post('/override', async (req, res) => {
  try {
    const { train_id, action, reason, controller_id } = req.body;
    
    // Mock controller override response for demo
    const overrideResponse = {
      override_id: `OVR_${Date.now()}`,
      train_id: train_id,
      action: action,
      reason: reason,
      controller_id: controller_id,
      status: 'accepted',
      timestamp: new Date().toISOString(),
      estimated_impact: {
        delay_change: Math.random() * 10 - 5, // -5 to +5 minutes
        throughput_impact: Math.random() * 0.1 - 0.05, // -5% to +5%
        passenger_impact: action === 'proceed' ? 'positive' : 'minimal'
      }
    };
    
    console.log(`Controller Override Accepted: ${overrideResponse.override_id}`);
    res.json(overrideResponse);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;
