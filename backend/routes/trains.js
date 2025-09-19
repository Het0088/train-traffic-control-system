const express = require('express');
const router = express.Router();

// Mock train data
const trains = [
  { id: 'T001', name: 'Rajdhani Express', type: 'express', priority: 9, status: 'running', delay: 0 },
  { id: 'T002', name: 'Local Passenger', type: 'passenger', priority: 6, status: 'delayed', delay: 15 },
  { id: 'T003', name: 'Freight 340', type: 'freight', priority: 4, status: 'scheduled', delay: 0 },
  { id: 'T004', name: 'Shatabdi Express', type: 'express', priority: 8, status: 'running', delay: 5 }
];

router.get('/', (req, res) => {
  res.json({ trains, total: trains.length });
});

router.get('/:id', (req, res) => {
  const train = trains.find(t => t.id === req.params.id);
  if (!train) {
    return res.status(404).json({ error: 'Train not found' });
  }
  res.json(train);
});

router.post('/', (req, res) => {
  const newTrain = { id: `T${Date.now()}`, ...req.body };
  trains.push(newTrain);
  res.status(201).json(newTrain);
});

router.put('/:id', (req, res) => {
  const index = trains.findIndex(t => t.id === req.params.id);
  if (index === -1) {
    return res.status(404).json({ error: 'Train not found' });
  }
  trains[index] = { ...trains[index], ...req.body };
  res.json(trains[index]);
});

module.exports = router;