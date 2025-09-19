const express = require('express');
const router = express.Router();

// Section status endpoint
router.get('/status', async (req, res) => {
  try {
    // Mock section status data for demo
    const sectionStatus = {
      current_trains: [
        {
          id: 'T12345',
          name: 'Rajdhani Express',
          position: 'Delhi Junction',
          speed: 110,
          status: 'On Time',
          priority: 'High',
          passengers: 850,
          next_station: 'New Delhi',
          eta: '14:30'
        },
        {
          id: 'T67890',
          name: 'Shatabdi Express',
          position: 'Ghaziabad',
          speed: 95,
          status: 'Delayed',
          priority: 'Medium',
          passengers: 650,
          next_station: 'Delhi Junction',
          eta: '15:45'
        },
        {
          id: 'T54321',
          name: 'Freight 2024',
          position: 'Faridabad',
          speed: 60,
          status: 'On Time',
          priority: 'Low',
          passengers: 0,
          next_station: 'Delhi Junction',
          eta: '16:20'
        }
      ],
      section_capacity: 0.72,
      active_conflicts: 1,
      weather_conditions: 'Clear',
      signal_status: 'All Green',
      track_maintenance: 'None Scheduled',
      timestamp: new Date().toISOString()
    };
    
    res.json(sectionStatus);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;