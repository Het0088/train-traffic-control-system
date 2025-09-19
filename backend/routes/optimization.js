const express = require('express');
const AIOptimizer = require('../ai/AIOptimizer');
const router = express.Router();

const aiOptimizer = new AIOptimizer();

router.post('/section', async (req, res) => {
  try {
    const sectionData = req.body;
    const result = await aiOptimizer.optimizeSectionThroughput(sectionData);
    res.json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/history', (req, res) => {
  res.json({ history: aiOptimizer.optimizationHistory });
});

// Precedence calculation endpoint
router.post('/precedence', async (req, res) => {
  try {
    // Mock precedence calculation for demo
    const precedenceData = {
      calculated_precedence: [
        {
          train_id: 'T12345',
          train_name: 'Rajdhani Express',
          priority_score: 9.2,
          rank: 1,
          action: 'Proceed',
          reasoning: 'High priority express service'
        },
        {
          train_id: 'T67890',
          train_name: 'Shatabdi Express',
          priority_score: 7.8,
          rank: 2,
          action: 'Hold 3 minutes',
          reasoning: 'Wait for track clearance'
        },
        {
          train_id: 'T54321',
          train_name: 'Freight 2024',
          priority_score: 4.1,
          rank: 3,
          action: 'Divert to Track 2',
          reasoning: 'Lower priority, alternate route available'
        }
      ],
      optimization_time: 0.8,
      confidence_score: 0.94,
      total_delay_reduction: 12.5,
      timestamp: new Date().toISOString()
    };
    
    res.json(precedenceData);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;