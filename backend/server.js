const express = require('express');
const http = require('http');
const socketIo = require('socket.io');
const cors = require('cors');
const jwt = require('jsonwebtoken');
require('dotenv').config();

const TrainController = require('./controllers/TrainController');
const AIOptimizer = require('./ai/AIOptimizer');
const ConflictDetector = require('./ai/ConflictDetector');
const SimulationEngine = require('./simulation/SimulationEngine');
const AIIntegration = require('./ai/ai_integration');

const app = express();
const server = http.createServer(app);
const io = socketIo(server, {
  cors: {
    origin: "http://localhost:3000",
    methods: ["GET", "POST"]
  }
});

// Middleware
app.use(cors());
app.use(express.json());

// Initialize AI components
const aiOptimizer = new AIOptimizer();
const conflictDetector = new ConflictDetector();
const simulationEngine = new SimulationEngine();
const aiIntegration = new AIIntegration();

// AI Integration Event Handlers
aiIntegration.on('connected', (data) => {
  console.log('✅ AI System Connected:', data.message);
  io.emit('ai-status', { connected: true, ...data });
});

aiIntegration.on('disconnected', (error) => {
  console.log('❌ AI System Disconnected:', error);
  io.emit('ai-status', { connected: false, error });
});

aiIntegration.on('prediction', (data) => {
  io.emit('ai-prediction', data);
});

// Enhanced Routes with AI Integration
app.use('/api/trains', require('./routes/trains'));
app.use('/api/auth', require('./routes/auth'));
app.use('/api/optimization', require('./routes/optimization'));
app.use('/api/simulation', require('./routes/simulation'));
app.use('/api/analytics', require('./routes/analytics'));
app.use('/api/section', require('./routes/section'));
app.use('/api/controller', require('./routes/controller'));

// New AI-specific routes
app.get('/api/ai/status', async (req, res) => {
  try {
    const modelInfo = await aiIntegration.getModelInfo();
    const cacheStats = aiIntegration.getCacheStats();
    res.json({
      connected: aiIntegration.isConnected,
      model: modelInfo,
      cache: cacheStats,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/ai/predict', async (req, res) => {
  try {
    const prediction = await aiIntegration.predictCollisionRisk(req.body);
    res.json(prediction);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/ai/predict-batch', async (req, res) => {
  try {
    const predictions = await aiIntegration.predictBatch(req.body.trains || []);
    res.json(predictions);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/ai/demo/:scenario', async (req, res) => {
  try {
    const prediction = await aiIntegration.getDemoScenario(req.params.scenario);
    res.json(prediction);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Socket.IO connection handling with AI integration
io.on('connection', (socket) => {
  console.log('Client connected:', socket.id);

  // Join controller room
  socket.on('join-controller', (controllerId) => {
    socket.join(`controller-${controllerId}`);
    console.log(`Controller ${controllerId} joined`);
  });

  // Enhanced optimization with AI predictions
  socket.on('optimize-section', async (data) => {
    try {
      // Get AI predictions for all trains in the section
      const trainPredictions = await aiIntegration.predictBatch(data.trains || []);
      
      // Enhanced optimization with AI insights
      const optimizedSchedule = await aiOptimizer.optimizeSectionThroughput({
        ...data,
        aiPredictions: trainPredictions
      });
      
      socket.emit('optimization-result', {
        ...optimizedSchedule,
        aiInsights: trainPredictions
      });
    } catch (error) {
      socket.emit('optimization-error', { error: error.message });
    }
  });

  // AI-powered collision risk monitoring
  socket.on('monitor-train', async (trainData) => {
    try {
      const prediction = await aiIntegration.predictCollisionRisk(trainData);
      socket.emit('train-risk-update', {
        trainId: trainData.id,
        prediction
      });
    } catch (error) {
      socket.emit('risk-monitoring-error', { error: error.message });
    }
  });

  // Handle what-if scenarios with AI insights
  socket.on('run-simulation', async (scenario) => {
    try {
      // Get AI predictions for scenario
      const aiPredictions = await aiIntegration.predictBatch(scenario.trains || []);
      
      // Run simulation with AI insights
      const result = await simulationEngine.runScenario({
        ...scenario,
        aiPredictions
      });
      
      socket.emit('simulation-result', {
        ...result,
        aiInsights: aiPredictions
      });
    } catch (error) {
      socket.emit('simulation-error', { error: error.message });
    }
  });

  // Get demo AI scenarios
  socket.on('get-demo-scenario', async (scenarioName) => {
    try {
      const prediction = await aiIntegration.getDemoScenario(scenarioName);
      socket.emit('demo-scenario-result', {
        scenario: scenarioName,
        prediction
      });
    } catch (error) {
      socket.emit('demo-scenario-error', { error: error.message });
    }
  });

  socket.on('disconnect', () => {
    console.log('Client disconnected:', socket.id);
  });
});

// Enhanced real-time monitoring with AI predictions
setInterval(async () => {
  try {
    // Get current train data
    const trainUpdates = simulationEngine.getRealtimeUpdates();
    
    // Get AI risk assessments for active trains
    if (trainUpdates.length > 0) {
      const riskAssessments = await aiIntegration.predictBatch(trainUpdates);
      
      // Emit combined updates
      io.emit('train-updates', {
        trains: trainUpdates,
        aiRiskAssessments: riskAssessments,
        timestamp: new Date().toISOString()
      });
      
      // Check for high-risk trains
      riskAssessments.predictions?.forEach((prediction, index) => {
        if (prediction.collision_risk > 0.7) {
          io.emit('high-risk-alert', {
            trainId: trainUpdates[index]?.id,
            riskLevel: prediction.collision_risk,
            recommendations: prediction.recommendations,
            timestamp: new Date().toISOString()
          });
        }
      });
    } else {
      // Fallback to basic updates
      io.emit('train-updates', trainUpdates);
    }
  } catch (error) {
    console.error('Real-time monitoring error:', error);
    // Fallback to basic updates
    const trainUpdates = simulationEngine.getRealtimeUpdates();
    io.emit('train-updates', trainUpdates);
  }
}, 5000);

// Enhanced conflict detection with AI insights
setInterval(async () => {
  try {
    const conflicts = await conflictDetector.detectConflicts();
    
    if (conflicts.length > 0) {
      // Get AI predictions for conflicting trains
      const conflictingTrains = conflicts.flatMap(c => [c.train1, c.train2]);
      const aiPredictions = await aiIntegration.predictBatch(conflictingTrains);
      
      io.emit('conflicts-detected', {
        conflicts,
        aiPredictions,
        timestamp: new Date().toISOString()
      });
    }
  } catch (error) {
    console.error('Conflict detection error:', error);
  }
}, 10000);

// AI system health monitoring
setInterval(async () => {
  try {
    await aiIntegration.checkConnection();
    const modelInfo = await aiIntegration.getModelInfo();
    const cacheStats = aiIntegration.getCacheStats();
    
    io.emit('ai-health-status', {
      connected: aiIntegration.isConnected,
      model: modelInfo,
      cache: cacheStats,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    console.error('AI health check error:', error);
  }
}, 30000);

const PORT = process.env.PORT || 3001;
server.listen(PORT, () => {
  console.log(`🚂 Enhanced Train Traffic Control Server`);
  console.log(`📡 Server running on port ${PORT}`);
  console.log(`🤖 AI Integration: ${aiIntegration.isConnected ? '✅ Active' : '❌ Initializing'}`);
  console.log(`🔗 WebSocket: ✅ Active`);
  console.log(`📊 API Endpoints:`);
  console.log(`   • GET  /api/ai/status - AI system status`);
  console.log(`   • POST /api/ai/predict - Single train prediction`);
  console.log(`   • POST /api/ai/predict-batch - Batch predictions`);
  console.log(`   • GET  /api/ai/demo/:scenario - Demo scenarios`);
  console.log(`🎯 Ready for hackathon demo!`);
});

module.exports = { app, server, io, aiIntegration };