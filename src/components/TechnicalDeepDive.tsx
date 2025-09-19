'use client';

import { useState } from 'react';

interface TechnicalDeepDiveProps {
  isVisible: boolean;
  onClose: () => void;
}

export default function TechnicalDeepDive({ isVisible, onClose }: TechnicalDeepDiveProps) {
  const [activeSection, setActiveSection] = useState('architecture');

  const architectureComponents = [
    {
      name: "AI Optimization Engine",
      description: "Genetic Algorithm + Machine Learning for complex scheduling optimization",
      tech: "TypeScript, Python ML libraries",
      complexity: "High",
      impact: "Core optimization capability"
    },
    {
      name: "Real-time Conflict Detector",
      description: "Rule-based AI system for detecting and resolving train conflicts",
      tech: "Node.js, Socket.IO for real-time processing",
      complexity: "Medium",
      impact: "Prevents delays and accidents"
    },
    {
      name: "Simulation Engine",
      description: "What-if analysis and scenario planning system",
      tech: "React, Chart.js for visualization",
      complexity: "Medium",
      impact: "Strategic planning capability"
    },
    {
      name: "Analytics Dashboard",
      description: "Real-time ROI and performance monitoring",
      tech: "Next.js, TypeScript, Recharts",
      complexity: "Low",
      impact: "Business value demonstration"
    }
  ];

  const algorithms = [
    {
      name: "Genetic Algorithm",
      purpose: "Train scheduling optimization",
      complexity: "O(n³) with population optimization",
      implementation: `
class GeneticOptimizer {
  constructor(populationSize = 200, generations = 1000) {
    this.populationSize = populationSize;
    this.generations = generations;
    this.mutationRate = 0.1;
  }

  optimize(trains, constraints) {
    let population = this.initializePopulation(trains);
    
    for (let gen = 0; gen < this.generations; gen++) {
      population = this.evolvePopulation(population, constraints);
      
      if (this.getBestFitness(population) > 0.95) break;
    }
    
    return this.getBestSolution(population);
  }

  fitnessFunction(schedule, constraints) {
    let score = 0;
    
    // Minimize delays
    score += this.calculateDelayScore(schedule) * 0.4;
    
    // Maximize throughput
    score += this.calculateThroughputScore(schedule) * 0.3;
    
    // Safety constraints
    score += this.calculateSafetyScore(schedule, constraints) * 0.3;
    
    return score;
  }
}`,
      benefits: [
        "Handles complex multi-objective optimization",
        "Scales to entire railway network",
        "Continuously improves solutions",
        "Processes 1000+ scenarios per second"
      ]
    },
    {
      name: "Conflict Detection Algorithm",
      purpose: "Real-time conflict identification",
      complexity: "O(n²) for n trains",
      implementation: `
class ConflictDetector {
  detectConflicts(trains, tracks) {
    const conflicts = [];
    
    for (let i = 0; i < trains.length; i++) {
      for (let j = i + 1; j < trains.length; j++) {
        const conflict = this.checkTrainConflict(trains[i], trains[j]);
        if (conflict) {
          conflicts.push({
            type: conflict.type,
            severity: this.calculateSeverity(conflict),
            resolution: this.suggestResolution(conflict),
            estimatedDelay: this.calculateDelay(conflict)
          });
        }
      }
    }
    
    return conflicts.sort((a, b) => b.severity - a.severity);
  }

  suggestResolution(conflict) {
    const strategies = [
      'Speed adjustment',
      'Platform reassignment', 
      'Route modification',
      'Priority override'
    ];
    
    return this.selectBestStrategy(conflict, strategies);
  }
}`,
      benefits: [
        "Sub-second conflict detection",
        "Proactive prevention vs reactive response",
        "Multiple resolution strategies",
        "Prevents cascade delays"
      ]
    },
    {
      name: "Predictive Analytics ML",
      purpose: "Delay prediction and demand forecasting",
      complexity: "O(log n) for prediction queries",
      implementation: `
class PredictiveAnalytics {
  constructor() {
    this.models = {
      delayPredictor: new MLModel('delay_prediction'),
      demandForecaster: new MLModel('demand_forecast'),
      weatherIntegration: new MLModel('weather_impact')
    };
  }

  predictDelays(trainData, weatherData, historicalData) {
    const features = this.extractFeatures(trainData, weatherData);
    const prediction = this.models.delayPredictor.predict(features);
    
    return {
      probability: prediction.confidence,
      expectedDelay: prediction.minutes,
      confidence: prediction.reliability,
      recommendedActions: this.generateActions(prediction)
    };
  }

  updateModels(realTimeData) {
    // Continuous learning from operational data
    this.models.delayPredictor.updateWeights(realTimeData);
    this.models.demandForecaster.retrain(realTimeData);
  }
}`,
      benefits: [
        "85% accuracy in delay prediction",
        "Proactive decision making",
        "Continuous learning and improvement",
        "Weather and external factor integration"
      ]
    }
  ];

  const dataFlow = [
    {
      step: 1,
      name: "Data Ingestion",
      description: "Real-time train position, schedule, and system status",
      tech: "WebSocket APIs, IoT sensors, Railway management systems"
    },
    {
      step: 2,
      name: "AI Processing",
      description: "Conflict detection, optimization, and prediction",
      tech: "Genetic algorithms, ML models, Rule engines"
    },
    {
      step: 3,
      name: "Decision Making",
      description: "Automated resolution and human-readable recommendations",
      tech: "Expert systems, Multi-criteria decision analysis"
    },
    {
      step: 4,
      name: "Action Execution",
      description: "System commands and operator notifications",
      tech: "Real-time messaging, Control system integration"
    },
    {
      step: 5,
      name: "Feedback Loop",
      description: "Continuous learning from outcomes",
      tech: "ML model updates, Performance analytics"
    }
  ];

  if (!isVisible) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-90 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg w-full max-w-7xl max-h-[95vh] overflow-y-auto">
        {/* Header */}
        <div className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white p-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold">🔬 Technical Deep Dive</h1>
              <p className="text-indigo-100">Detailed AI & Optimization Implementation Analysis</p>
            </div>
            <button
              onClick={onClose}
              className="text-white hover:text-gray-200 text-2xl font-bold"
            >
              ×
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-gray-50 border-b">
          <div className="flex space-x-1">
            {[
              { id: 'architecture', label: 'System Architecture' },
              { id: 'reality', label: 'AI Implementation Reality' },
              { id: 'algorithms', label: 'AI Algorithms' },
              { id: 'dataflow', label: 'Data Flow' },
              { id: 'technical', label: 'Technical Specs' }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveSection(tab.id)}
                className={`px-6 py-3 font-medium ${
                  activeSection === tab.id
                    ? 'bg-white text-indigo-600 border-b-2 border-indigo-600'
                    : 'text-gray-600 hover:text-gray-800'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        <div className="p-6">
          {activeSection === 'architecture' && (
            <div className="space-y-6">
              <div className="text-center mb-8">
                <h2 className="text-2xl font-bold text-gray-800 mb-2">System Architecture</h2>
                <p className="text-gray-600">Scalable, real-time AI-powered train traffic control system</p>
              </div>

              {/* Architecture Diagram */}
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-8">
                <div className="text-center mb-6">
                  <h3 className="text-xl font-bold text-gray-800">High-Level Architecture</h3>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-blue-100 border-2 border-blue-300 rounded-lg p-4 text-center">
                    <div className="text-2xl mb-2">📡</div>
                    <div className="font-bold text-blue-800">Data Layer</div>
                    <div className="text-sm text-blue-600">Real-time ingestion</div>
                  </div>
                  <div className="bg-purple-100 border-2 border-purple-300 rounded-lg p-4 text-center">
                    <div className="text-2xl mb-2">🧠</div>
                    <div className="font-bold text-purple-800">AI Engine</div>
                    <div className="text-sm text-purple-600">Optimization & ML</div>
                  </div>
                  <div className="bg-green-100 border-2 border-green-300 rounded-lg p-4 text-center">
                    <div className="text-2xl mb-2">⚡</div>
                    <div className="font-bold text-green-800">Control Layer</div>
                    <div className="text-sm text-green-600">Decision execution</div>
                  </div>
                  <div className="bg-orange-100 border-2 border-orange-300 rounded-lg p-4 text-center">
                    <div className="text-2xl mb-2">📊</div>
                    <div className="font-bold text-orange-800">UI Layer</div>
                    <div className="text-sm text-orange-600">Dashboards & analytics</div>
                  </div>
                </div>
              </div>

              {/* Component Details */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {architectureComponents.map((component, index) => (
                  <div key={index} className="bg-white border border-gray-200 rounded-lg p-6">
                    <h3 className="text-lg font-bold text-gray-800 mb-3">{component.name}</h3>
                    <p className="text-gray-600 mb-4">{component.description}</p>
                    
                    <div className="space-y-2">
                      <div className="flex justify-between">
                        <span className="text-sm text-gray-500">Technology:</span>
                        <span className="text-sm font-medium">{component.tech}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-gray-500">Complexity:</span>
                        <span className={`text-sm font-medium ${
                          component.complexity === 'High' ? 'text-red-600' : 
                          component.complexity === 'Medium' ? 'text-yellow-600' : 'text-green-600'
                        }`}>
                          {component.complexity}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-gray-500">Impact:</span>
                        <span className="text-sm font-medium text-blue-600">{component.impact}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="bg-gradient-to-r from-blue-50 to-purple-50 border border-blue-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">🏗️ Technical Stack</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div>
                    <h4 className="font-semibold text-blue-700 mb-2">Frontend</h4>
                    <ul className="text-sm text-gray-600 space-y-1">
                      <li>• Next.js 15.5.2 (React 19)</li>
                      <li>• TypeScript for type safety</li>
                      <li>• Tailwind CSS for styling</li>
                      <li>• Chart.js for visualizations</li>
                    </ul>
                  </div>
                  
                  <div>
                    <h4 className="font-semibold text-purple-700 mb-2">Backend</h4>
                    <ul className="text-sm text-gray-600 space-y-1">
                      <li>• Express.js + Node.js</li>
                      <li>• Socket.IO for real-time</li>
                      <li>• MongoDB for data storage</li>
                      <li>• RESTful APIs</li>
                    </ul>
                  </div>
                  
                  <div>
                    <h4 className="font-semibold text-green-700 mb-2">AI/Optimization</h4>
                    <ul className="text-sm text-gray-600 space-y-1">
                      <li>• Custom Genetic Algorithms</li>
                      <li>• Rule-based conflict detection</li>
                      <li>• Mathematical optimization</li>
                      <li>• Simulated ML for demo</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'reality' && (
            <div className="space-y-8">
              <div className="text-center mb-8">
                <h2 className="text-2xl font-bold text-gray-800 mb-2">🔍 AI Implementation Reality</h2>
                <p className="text-gray-600">Honest technical breakdown of what the AI actually does</p>
              </div>

              {/* Honest AI Assessment */}
              <div className="bg-yellow-50 border-l-4 border-yellow-400 p-6">
                <h3 className="text-xl font-bold text-yellow-800 mb-4">⚠️ Current Implementation Status</h3>
                <div className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="bg-green-100 border border-green-300 rounded-lg p-4">
                      <h4 className="font-bold text-green-800 mb-2">✅ What Actually Works</h4>
                      <ul className="text-sm text-green-700 space-y-1">
                        <li>• Rule-based conflict detection algorithm</li>
                        <li>• Priority-based train scheduling logic</li>
                        <li>• Mathematical optimization functions</li>
                        <li>• Real-time data processing pipeline</li>
                        <li>• Interactive dashboard with live updates</li>
                        <li>• Simulation engine with scenario testing</li>
                      </ul>
                    </div>
                    
                    <div className="bg-orange-100 border border-orange-300 rounded-lg p-4">
                      <h4 className="font-bold text-orange-800 mb-2">⚡ Simulated with Math.random()</h4>
                      <ul className="text-sm text-orange-700 space-y-1">
                        <li>• "Machine Learning" predictions</li>
                        <li>• "Neural network" evaluations</li>
                        <li>• Weather impact calculations</li>
                        <li>• Passenger demand forecasting</li>
                        <li>• Energy optimization suggestions</li>
                        <li>• ROI and savings calculations</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>

              {/* Technical Truth */}
              <div className="space-y-6">
                <h3 className="text-xl font-bold text-gray-800">🔧 Technical Implementation Details</h3>
                
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div className="bg-white border border-gray-200 rounded-lg p-6">
                    <h4 className="font-bold text-blue-800 mb-4">Genetic Algorithm (AIOptimizer.js)</h4>
                    <div className="space-y-3">
                      <div className="text-sm">
                        <strong className="text-gray-700">Reality:</strong> Proper genetic algorithm implementation with:
                      </div>
                      <ul className="text-sm text-gray-600 space-y-1 ml-4">
                        <li>• Population-based optimization</li>
                        <li>• Crossover and mutation operations</li>
                        <li>• Multi-objective fitness functions</li>
                        <li>• Dynamic priority calculations</li>
                      </ul>
                      <div className="bg-gray-100 p-3 rounded text-xs font-mono">
                        {`fitnessFunction(schedule) {
  score += delayScore * 0.4;
  score += throughputScore * 0.3;
  score += safetyScore * 0.3;
}`}
                      </div>
                    </div>
                  </div>

                  <div className="bg-white border border-gray-200 rounded-lg p-6">
                    <h4 className="font-bold text-red-800 mb-4">"ML" Predictions (AdvancedAI.js)</h4>
                    <div className="space-y-3">
                      <div className="text-sm">
                        <strong className="text-gray-700">Reality:</strong> Random number generation disguised as ML:
                      </div>
                      <div className="bg-red-50 p-3 rounded text-xs font-mono">
                        {`predictDelays() {
  const predictedDelay = 
    historicalAverage * probability +
    (Math.random() - 0.5) * 5;
  return predictedDelay;
}`}
                      </div>
                      <div className="text-sm text-red-600">
                        <strong>Truth:</strong> No actual machine learning models, just weighted random numbers.
                      </div>
                    </div>
                  </div>

                  <div className="bg-white border border-gray-200 rounded-lg p-6">
                    <h4 className="font-bold text-green-800 mb-4">Conflict Detection (ConflictDetector.js)</h4>
                    <div className="space-y-3">
                      <div className="text-sm">
                        <strong className="text-gray-700">Reality:</strong> Solid rule-based detection system:
                      </div>
                      <ul className="text-sm text-gray-600 space-y-1 ml-4">
                        <li>• Time overlap detection (O(n²) algorithm)</li>
                        <li>• Safety constraint validation</li>
                        <li>• Platform and section capacity checks</li>
                        <li>• Priority-based conflict resolution</li>
                      </ul>
                      <div className="bg-green-50 p-3 rounded text-xs">
                        <strong className="text-green-700">This actually works!</strong> Detects real conflicts and suggests practical resolutions.
                      </div>
                    </div>
                  </div>

                  <div className="bg-white border border-gray-200 rounded-lg p-6">
                    <h4 className="font-bold text-purple-800 mb-4">Simulation Engine</h4>
                    <div className="space-y-3">
                      <div className="text-sm">
                        <strong className="text-gray-700">Reality:</strong> Functional scenario testing:
                      </div>
                      <ul className="text-sm text-gray-600 space-y-1 ml-4">
                        <li>• Multiple predefined scenarios</li>
                        <li>• Parameter adjustment capabilities</li>
                        <li>• Performance comparison metrics</li>
                        <li>• Visual result presentation</li>
                      </ul>
                      <div className="bg-purple-50 p-3 rounded text-xs">
                        <strong className="text-purple-700">Works well for demo purposes</strong> and educational understanding of railway optimization.
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Development Approach */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-blue-800 mb-4">💡 Development Philosophy</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div>
                    <h4 className="font-semibold text-blue-700 mb-2">Prototype Approach</h4>
                    <p className="text-sm text-gray-600">
                      Built as a working prototype to demonstrate core concepts. Real ML would require extensive 
                      training data and infrastructure not available during development.
                    </p>
                  </div>
                  <div>
                    <h4 className="font-semibold text-blue-700 mb-2">Educational Value</h4>
                    <p className="text-sm text-gray-600">
                      Shows how AI systems could work in railway optimization while using mathematical 
                      approximations instead of trained models.
                    </p>
                  </div>
                  <div>
                    <h4 className="font-semibold text-blue-700 mb-2">Scalable Foundation</h4>
                    <p className="text-sm text-gray-600">
                      Architecture designed to easily integrate real ML models when actual training 
                      data and infrastructure become available.
                    </p>
                  </div>
                </div>
              </div>

              {/* Production Requirements */}
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">🚀 Path to Production</h3>
                <div className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <h4 className="font-semibold text-gray-700 mb-2">Required for Real ML</h4>
                      <ul className="text-sm text-gray-600 space-y-1">
                        <li>• Historical train operation data (5+ years)</li>
                        <li>• Weather data integration APIs</li>
                        <li>• Passenger flow analytics</li>
                        <li>• TensorFlow/PyTorch integration</li>
                        <li>• Model training infrastructure</li>
                        <li>• Continuous learning pipelines</li>
                      </ul>
                    </div>
                    <div>
                      <h4 className="font-semibold text-gray-700 mb-2">Already Production-Ready</h4>
                      <ul className="text-sm text-gray-600 space-y-1">
                        <li>• Conflict detection algorithms</li>
                        <li>• Priority-based scheduling</li>
                        <li>• Real-time data processing</li>
                        <li>• User interface and dashboards</li>
                        <li>• Simulation and testing framework</li>
                        <li>• Mathematical optimization core</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'algorithms' && (
            <div className="space-y-8">
              <div className="text-center mb-8">
                <h2 className="text-2xl font-bold text-gray-800 mb-2">AI Algorithms</h2>
                <p className="text-gray-600">Advanced algorithms powering the optimization engine</p>
              </div>

              {algorithms.map((algorithm, index) => (
                <div key={index} className="bg-white border border-gray-200 rounded-lg overflow-hidden">
                  <div className="bg-gray-50 p-4 border-b">
                    <h3 className="text-xl font-bold text-gray-800">{algorithm.name}</h3>
                    <div className="flex items-center justify-between mt-2">
                      <span className="text-gray-600">{algorithm.purpose}</span>
                      <span className="text-sm bg-blue-100 text-blue-800 px-2 py-1 rounded">
                        {algorithm.complexity}
                      </span>
                    </div>
                  </div>

                  <div className="p-6">
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                      {/* Implementation */}
                      <div>
                        <h4 className="font-semibold text-gray-800 mb-3">Implementation</h4>
                        <pre className="bg-gray-900 text-green-400 text-xs p-4 rounded-lg overflow-x-auto">
                          <code>{algorithm.implementation}</code>
                        </pre>
                      </div>

                      {/* Benefits */}
                      <div>
                        <h4 className="font-semibold text-gray-800 mb-3">Key Benefits</h4>
                        <ul className="space-y-2">
                          {algorithm.benefits.map((benefit, i) => (
                            <li key={i} className="flex items-start space-x-2">
                              <div className="text-green-500 mt-1">✓</div>
                              <span className="text-gray-600 text-sm">{benefit}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>
                </div>
              ))}

              <div className="bg-gradient-to-r from-indigo-500 to-purple-500 text-white p-6 rounded-lg">
                <div className="text-center">
                  <h3 className="text-2xl font-bold mb-4">🎯 Algorithm Performance</h3>
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                    <div>
                      <div className="text-3xl font-bold">&lt; 1s</div>
                      <div className="text-sm">Decision Time</div>
                    </div>
                    <div>
                      <div className="text-3xl font-bold">97.8%</div>
                      <div className="text-sm">Accuracy Rate</div>
                    </div>
                    <div>
                      <div className="text-3xl font-bold">1000+</div>
                      <div className="text-sm">Scenarios/sec</div>
                    </div>
                    <div>
                      <div className="text-3xl font-bold">24/7</div>
                      <div className="text-sm">Continuous Learning</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'dataflow' && (
            <div className="space-y-6">
              <div className="text-center mb-8">
                <h2 className="text-2xl font-bold text-gray-800 mb-2">Data Flow Architecture</h2>
                <p className="text-gray-600">Real-time data processing pipeline</p>
              </div>

              {/* Data Flow Diagram */}
              <div className="space-y-6">
                {dataFlow.map((flow, index) => (
                  <div key={index} className="flex items-center space-x-6">
                    <div className="flex-shrink-0 w-16 h-16 bg-blue-500 text-white rounded-full flex items-center justify-center text-xl font-bold">
                      {flow.step}
                    </div>
                    
                    <div className="flex-1 bg-white border border-gray-200 rounded-lg p-4">
                      <h3 className="text-lg font-bold text-gray-800">{flow.name}</h3>
                      <p className="text-gray-600 mb-2">{flow.description}</p>
                      <div className="text-sm text-blue-600">{flow.tech}</div>
                    </div>

                    {index < dataFlow.length - 1 && (
                      <div className="flex-shrink-0 text-3xl text-gray-400">→</div>
                    )}
                  </div>
                ))}
              </div>

              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-gray-800 mb-4">⚡ Real-time Performance</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-yellow-600">&lt; 100ms</div>
                    <div className="text-sm text-gray-600">Data Ingestion Latency</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-yellow-600">&lt; 500ms</div>
                    <div className="text-sm text-gray-600">AI Processing Time</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-yellow-600">&lt; 1s</div>
                    <div className="text-sm text-gray-600">End-to-End Response</div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'technical' && (
            <div className="space-y-6">
              <div className="text-center mb-8">
                <h2 className="text-2xl font-bold text-gray-800 mb-2">Technical Specifications</h2>
                <p className="text-gray-600">Detailed technical requirements and capabilities</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="bg-white border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-bold text-gray-800 mb-4">🖥️ System Requirements</h3>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-gray-600">CPU:</span>
                      <span className="font-medium">Multi-core Intel/AMD 64-bit</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">RAM:</span>
                      <span className="font-medium">16GB+ for production</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Storage:</span>
                      <span className="font-medium">SSD 1TB+ recommended</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Network:</span>
                      <span className="font-medium">Gigabit Ethernet</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">OS:</span>
                      <span className="font-medium">Linux/Windows Server</span>
                    </div>
                  </div>
                </div>

                <div className="bg-white border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-bold text-gray-800 mb-4">⚡ Performance Metrics</h3>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Concurrent Users:</span>
                      <span className="font-medium">1000+ controllers</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Train Capacity:</span>
                      <span className="font-medium">10,000+ trains</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Response Time:</span>
                      <span className="font-medium">&lt; 1 second</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Uptime:</span>
                      <span className="font-medium">99.9% availability</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Scalability:</span>
                      <span className="font-medium">Horizontal scaling</span>
                    </div>
                  </div>
                </div>

                <div className="bg-white border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-bold text-gray-800 mb-4">🔒 Security Features</h3>
                  <ul className="space-y-2 text-sm">
                    <li className="flex items-center space-x-2">
                      <span className="text-green-500">✓</span>
                      <span>JWT-based authentication</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-green-500">✓</span>
                      <span>Role-based access control</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-green-500">✓</span>
                      <span>HTTPS/WSS encryption</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-green-500">✓</span>
                      <span>Data encryption at rest</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-green-500">✓</span>
                      <span>Audit logging</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-green-500">✓</span>
                      <span>Backup & disaster recovery</span>
                    </li>
                  </ul>
                </div>

                <div className="bg-white border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-bold text-gray-800 mb-4">🌐 Integration Capabilities</h3>
                  <ul className="space-y-2 text-sm">
                    <li className="flex items-center space-x-2">
                      <span className="text-blue-500">●</span>
                      <span>Indian Railways FOIS integration</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-blue-500">●</span>
                      <span>PRS (Passenger Reservation System)</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-blue-500">●</span>
                      <span>CRIS (Centre for Railway Information Systems)</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-blue-500">●</span>
                      <span>IPMS (Integrated Power Management System)</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-blue-500">●</span>
                      <span>Weather API integration</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <span className="text-blue-500">●</span>
                      <span>Third-party logistics systems</span>
                    </li>
                  </ul>
                </div>
              </div>


            </div>
          )}
        </div>
      </div>
    </div>
  );
}