'use client';

import { useState, useEffect } from 'react';
import { INDIAN_RAILWAYS_DATA } from '@/data/IndianRailwaysData';

interface AnalyticsProps {
  isVisible: boolean;
  onClose: () => void;
}

export default function AnalyticsDashboard({ isVisible, onClose }: AnalyticsProps) {
  const [analytics, setAnalytics] = useState({
    realTimeMetrics: {
      punctuality: 0,
      throughput: 0,
      delayReduction: 0,
      energySavings: 0,
      passengerSatisfaction: 0,
      revenueImpact: 0
    },
    trends: {
      hourlyData: [],
      dailyComparison: [],
      weeklyTrends: []
    },
    predictions: {
      nextHourDelay: 0,
      capacityUtilization: 0,
      demandForecast: 0
    }
  });

  useEffect(() => {
    if (isVisible) {
      // Simulate real-time analytics updates
      const interval = setInterval(() => {
        setAnalytics(prev => ({
          ...prev,
          realTimeMetrics: {
            punctuality: 78 + Math.random() * 14, // Moving towards 92%
            throughput: 15 + Math.random() * 10,
            delayReduction: 30 + Math.random() * 22, // Up to 52%
            energySavings: 3 + Math.random() * 7, // Up to 10%
            passengerSatisfaction: 72 + Math.random() * 16, // Moving to 88%
            revenueImpact: Math.random() * 500 // ₹ lakhs saved
          },
          predictions: {
            nextHourDelay: Math.random() * 15,
            capacityUtilization: 85 + Math.random() * 10,
            demandForecast: 800 + Math.random() * 400
          }
        }));
      }, 2000);

      return () => clearInterval(interval);
    }
  }, [isVisible]);

  if (!isVisible) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg w-full max-w-6xl max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white p-6 rounded-t-lg">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-2xl font-bold">Indian Railways AI Analytics</h2>
              <p className="text-blue-100">Real-time Performance & ROI Dashboard</p>
            </div>
            <button
              onClick={onClose}
              className="text-white hover:text-gray-200 text-2xl font-bold"
            >
              ×
            </button>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* Key Performance Indicators */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-green-600">
                {analytics.realTimeMetrics.punctuality.toFixed(1)}%
              </div>
              <div className="text-sm text-green-700">Punctuality</div>
              <div className="text-xs text-gray-500">Target: 92%</div>
            </div>
            
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-blue-600">
                {analytics.realTimeMetrics.throughput.toFixed(0)}
              </div>
              <div className="text-sm text-blue-700">Trains/Hour</div>
              <div className="text-xs text-gray-500">+25% vs Manual</div>
            </div>
            
            <div className="bg-orange-50 border border-orange-200 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-orange-600">
                {analytics.realTimeMetrics.delayReduction.toFixed(0)}%
              </div>
              <div className="text-sm text-orange-700">Delay Reduction</div>
              <div className="text-xs text-gray-500">Target: 52%</div>
            </div>
            
            <div className="bg-purple-50 border border-purple-200 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-purple-600">
                {analytics.realTimeMetrics.energySavings.toFixed(1)}%
              </div>
              <div className="text-sm text-purple-700">Energy Savings</div>
              <div className="text-xs text-gray-500">₹750 Cr/year</div>
            </div>
            
            <div className="bg-pink-50 border border-pink-200 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-pink-600">
                {analytics.realTimeMetrics.passengerSatisfaction.toFixed(0)}%
              </div>
              <div className="text-sm text-pink-700">Satisfaction</div>
              <div className="text-xs text-gray-500">Target: 88%</div>
            </div>
            
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-yellow-600">
                ₹{analytics.realTimeMetrics.revenueImpact.toFixed(0)}L
              </div>
              <div className="text-sm text-yellow-700">Revenue Impact</div>
              <div className="text-xs text-gray-500">This Hour</div>
            </div>
          </div>

          {/* ROI Analysis */}
          <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">AI System ROI Analysis</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div>
                <h4 className="font-semibold text-green-700 mb-2">Delay Reduction Savings</h4>
                <div className="text-lg text-green-600">₹1,300 Crores/year</div>
                <div className="text-sm text-gray-600">52% reduction in delays</div>
                <div className="text-xs text-green-500">ROI: 2600% over 5 years</div>
              </div>
              
              <div>
                <h4 className="font-semibold text-blue-700 mb-2">Fuel Efficiency Gains</h4>
                <div className="text-lg text-blue-600">₹750 Crores/year</div>
                <div className="text-sm text-gray-600">5% fuel consumption reduction</div>
                <div className="text-xs text-blue-500">ROI: 1500% over 5 years</div>
              </div>
              
              <div>
                <h4 className="font-semibold text-purple-700 mb-2">Passenger Experience</h4>
                <div className="text-lg text-purple-600">₹1,500 Crores/year</div>
                <div className="text-sm text-gray-600">Increased revenue + brand value</div>
                <div className="text-xs text-purple-500">16% satisfaction increase</div>
              </div>
            </div>
            
            <div className="mt-4 p-4 bg-white rounded-lg border">
              <div className="text-center">
                <div className="text-3xl font-bold text-green-600">₹3,550 Crores</div>
                <div className="text-lg text-gray-700">Total Annual Savings</div>
                <div className="text-sm text-gray-500">Implementation Cost: ₹50 Crores | Net ROI: 7100%</div>
              </div>
            </div>
          </div>

          {/* AI Predictions */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white border border-gray-200 rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">AI Predictions - Next Hour</h3>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Expected Delays:</span>
                  <span className="font-semibold text-orange-600">
                    {analytics.predictions.nextHourDelay.toFixed(1)} minutes
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Capacity Utilization:</span>
                  <span className="font-semibold text-blue-600">
                    {analytics.predictions.capacityUtilization.toFixed(1)}%
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Passenger Demand:</span>
                  <span className="font-semibold text-green-600">
                    {analytics.predictions.demandForecast.toFixed(0)} passengers
                  </span>
                </div>
              </div>
            </div>

            <div className="bg-white border border-gray-200 rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">System Performance vs Targets</h3>
              <div className="space-y-3">
                {Object.entries(INDIAN_RAILWAYS_DATA.targetImprovement).map(([key, target]) => {
                  const current = key === 'punctuality' ? analytics.realTimeMetrics.punctuality :
                                 key === 'averageDelay' ? 25 - (analytics.realTimeMetrics.delayReduction * 0.25) :
                                 key === 'sectionUtilization' ? analytics.predictions.capacityUtilization :
                                 analytics.realTimeMetrics.passengerSatisfaction;
                  
                  const progress = (current / target) * 100;
                  
                  return (
                    <div key={key}>
                      <div className="flex justify-between text-sm mb-1">
                        <span className="capitalize">{key.replace(/([A-Z])/g, ' $1')}</span>
                        <span>{current.toFixed(1)}{key === 'averageDelay' ? ' min' : '%'} / {target}{key === 'averageDelay' ? ' min' : '%'}</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className={`h-2 rounded-full ${progress >= 90 ? 'bg-green-500' : progress >= 70 ? 'bg-yellow-500' : 'bg-red-500'}`}
                          style={{ width: `${Math.min(100, progress)}%` }}
                        ></div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Current Challenges Being Solved */}
          <div className="bg-gradient-to-r from-red-50 to-orange-50 border border-red-200 rounded-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">AI Solutions for Indian Railways Challenges</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div>
                <h4 className="font-semibold text-red-700 mb-2">Infrastructure Optimization</h4>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>• 25% better track utilization</li>
                  <li>• Dynamic platform allocation</li>
                  <li>• Signal optimization</li>
                  <li>• Bottleneck identification</li>
                </ul>
              </div>
              
              <div>
                <h4 className="font-semibold text-orange-700 mb-2">Operational Excellence</h4>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>• Real-time AI coordination</li>
                  <li>• Proactive conflict prevention</li>
                  <li>• Cross-section optimization</li>
                  <li>• Automated decision support</li>
                </ul>
              </div>
              
              <div>
                <h4 className="font-semibold text-green-700 mb-2">Economic Benefits</h4>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>• ₹3,550 Cr annual savings</li>
                  <li>• 52% delay reduction</li>
                  <li>• 16% satisfaction increase</li>
                  <li>• 7100% ROI</li>
                </ul>
              </div>
            </div>
          </div>

          {/* Implementation Roadmap */}
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">Implementation Roadmap</h3>
            <div className="space-y-4">
              <div className="flex items-center space-x-4">
                <div className="w-8 h-8 bg-green-500 text-white rounded-full flex items-center justify-center text-sm font-bold">1</div>
                <div>
                  <div className="font-semibold">Pilot on Mumbai-Pune Section (3 months)</div>
                  <div className="text-sm text-gray-600">High-density corridor with immediate impact potential</div>
                </div>
              </div>
              
              <div className="flex items-center space-x-4">
                <div className="w-8 h-8 bg-blue-500 text-white rounded-full flex items-center justify-center text-sm font-bold">2</div>
                <div>
                  <div className="font-semibold">Scale to Major Zones (6 months)</div>
                  <div className="text-sm text-gray-600">Deploy across CR, WR, NR with zone-specific optimizations</div>
                </div>
              </div>
              
              <div className="flex items-center space-x-4">
                <div className="w-8 h-8 bg-purple-500 text-white rounded-full flex items-center justify-center text-sm font-bold">3</div>
                <div>
                  <div className="font-semibold">National Rollout (12 months)</div>
                  <div className="text-sm text-gray-600">Full Indian Railways network integration</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}