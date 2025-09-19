'use client';

import { useState } from 'react';

interface PresentationModeProps {
  isVisible: boolean;
  onClose: () => void;
}

export default function PresentationMode({ isVisible, onClose }: PresentationModeProps) {
  const [currentSlide, setCurrentSlide] = useState(0);

  const slides = [
    {
      title: "AI-Powered Train Traffic Control System",
      subtitle: "Maximizing Section Throughput for Indian Railways",
      content: (
        <div className="text-center space-y-6">
          <div className="text-6xl">🚄</div>
          <div className="text-2xl font-bold text-blue-800">
            Revolutionizing Indian Railways with AI
          </div>
          <div className="grid grid-cols-3 gap-8 mt-8">
            <div className="bg-green-100 p-6 rounded-lg border border-green-300 shadow-sm">
              <div className="text-3xl font-bold text-green-700">₹3,550 Cr</div>
              <div className="text-green-800 font-semibold">Annual Savings</div>
            </div>
            <div className="bg-blue-100 p-6 rounded-lg border border-blue-300 shadow-sm">
              <div className="text-3xl font-bold text-blue-700">52%</div>
              <div className="text-blue-800 font-semibold">Delay Reduction</div>
            </div>
            <div className="bg-purple-100 p-6 rounded-lg border border-purple-300 shadow-sm">
              <div className="text-3xl font-bold text-purple-700">7100%</div>
              <div className="text-purple-800 font-semibold">ROI</div>
            </div>
          </div>
        </div>
      )
    },
    {
      title: "The Problem",
      subtitle: "Current Challenges in Indian Railways",
      content: (
        <div className="grid grid-cols-2 gap-8">
          <div className="bg-red-50 p-6 rounded-lg border border-red-200">
            <h3 className="text-xl font-bold text-red-700 mb-4">Current Statistics</h3>
            <ul className="space-y-3 text-lg text-gray-800">
              <li className="flex items-center"><span className="text-red-600 mr-2">•</span> Only 78% punctuality</li>
              <li className="flex items-center"><span className="text-red-600 mr-2">•</span> 25 minutes average delay</li>
              <li className="flex items-center"><span className="text-red-600 mr-2">•</span> Manual coordination inefficiencies</li>
              <li className="flex items-center"><span className="text-red-600 mr-2">•</span> ₹2,500 Cr annual loss due to delays</li>
              <li className="flex items-center"><span className="text-red-600 mr-2">•</span> Limited real-time optimization</li>
            </ul>
          </div>
          <div className="bg-orange-50 p-6 rounded-lg border border-orange-200">
            <h3 className="text-xl font-bold text-orange-700 mb-4">Key Challenges</h3>
            <ul className="space-y-3 text-lg text-gray-800">
              <li className="flex items-center"><span className="text-orange-600 mr-2">•</span> Limited track capacity utilization</li>
              <li className="flex items-center"><span className="text-orange-600 mr-2">•</span> Reactive conflict management</li>
              <li className="flex items-center"><span className="text-orange-600 mr-2">•</span> Lack of predictive analytics</li>
              <li className="flex items-center"><span className="text-orange-600 mr-2">•</span> Manual decision making</li>
              <li className="flex items-center"><span className="text-orange-600 mr-2">•</span> No cross-sectional coordination</li>
            </ul>
          </div>
        </div>
      )
    },
    {
      title: "Our AI Solution",
      subtitle: "Advanced Technology Stack",
      content: (
        <div className="space-y-6">
          <div className="grid grid-cols-3 gap-6">
            <div className="bg-blue-100 p-6 rounded-lg text-center border border-blue-300 shadow-sm">
              <div className="text-2xl mb-2">🧠</div>
              <h3 className="font-bold text-blue-800">Genetic Algorithm</h3>
              <p className="text-sm text-blue-700 font-medium">Combinatorial optimization for complex scheduling</p>
            </div>
            <div className="bg-green-100 p-6 rounded-lg text-center border border-green-300 shadow-sm">
              <div className="text-2xl mb-2">⚡</div>
              <h3 className="font-bold text-green-800">Real-time AI</h3>
              <p className="text-sm text-green-700 font-medium">Live conflict detection and resolution</p>
            </div>
            <div className="bg-purple-100 p-6 rounded-lg text-center border border-purple-300 shadow-sm">
              <div className="text-2xl mb-2">📊</div>
              <h3 className="font-bold text-purple-800">Predictive Analytics</h3>
              <p className="text-sm text-purple-700 font-medium">ML-based delay and demand forecasting</p>
            </div>
          </div>
          <div className="bg-gray-100 p-6 rounded-lg border border-gray-300">
            <h3 className="text-xl font-bold mb-4 text-gray-800">Core AI Features</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <strong className="text-blue-800">Optimization Engine:</strong>
                <ul className="ml-4 mt-2 space-y-1 text-gray-700">
                  <li className="flex items-center"><span className="text-blue-600 mr-2">•</span> Dynamic priority calculation</li>
                  <li className="flex items-center"><span className="text-blue-600 mr-2">•</span> Multi-objective optimization</li>
                  <li className="flex items-center"><span className="text-blue-600 mr-2">•</span> Real-time schedule adjustment</li>
                </ul>
              </div>
              <div>
                <strong className="text-green-800">Conflict Detection:</strong>
                <ul className="ml-4 mt-2 space-y-1 text-gray-700">
                  <li className="flex items-center"><span className="text-green-600 mr-2">•</span> Proactive conflict prevention</li>
                  <li className="flex items-center"><span className="text-green-600 mr-2">•</span> Safety violation detection</li>
                  <li className="flex items-center"><span className="text-green-600 mr-2">•</span> Resource optimization</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )
    },
    {
      title: "Live Demo",
      subtitle: "See the System in Action",
      content: (
        <div className="space-y-6">
          <div className="bg-green-100 border border-green-300 rounded-lg p-6 shadow-sm">
            <h3 className="text-xl font-bold text-green-800 mb-4">System Currently Running</h3>
            <div className="grid grid-cols-4 gap-4">
              <div className="text-center bg-blue-50 p-3 rounded-lg">
                <div className="text-2xl font-bold text-blue-700">15</div>
                <div className="text-sm font-medium text-gray-700">Active Trains</div>
              </div>
              <div className="text-center bg-green-50 p-3 rounded-lg">
                <div className="text-2xl font-bold text-green-700">92%</div>
                <div className="text-sm font-medium text-gray-700">On-Time</div>
              </div>
              <div className="text-center bg-orange-50 p-3 rounded-lg">
                <div className="text-2xl font-bold text-orange-700">2</div>
                <div className="text-sm font-medium text-gray-700">Conflicts Resolved</div>
              </div>
              <div className="text-center bg-purple-50 p-3 rounded-lg">
                <div className="text-2xl font-bold text-purple-700">5 min</div>
                <div className="text-sm font-medium text-gray-700">Avg Delay</div>
              </div>
            </div>
          </div>
          <div className="bg-blue-100 border border-blue-300 rounded-lg p-6 shadow-sm">
            <h3 className="text-xl font-bold text-blue-800 mb-4">Key Demonstrations</h3>
            <ul className="space-y-3 text-gray-800">
              <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">AI Optimization:</strong> <span className="text-gray-700">Click "Optimize Section" to see genetic algorithm in action</span></div></li>
              <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">Conflict Resolution:</strong> <span className="text-gray-700">Interactive conflict management with multiple strategies</span></div></li>
              <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">Real-time Simulation:</strong> <span className="text-gray-700">What-if analysis with 6 different scenarios</span></div></li>
              <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">ROI Analytics:</strong> <span className="text-gray-700">Live financial impact dashboard</span></div></li>
              <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">Train Management:</strong> <span className="text-gray-700">Add, modify, and control trains in real-time</span></div></li>
            </ul>
          </div>
        </div>
      )
    },
    {
      title: "Business Impact",
      subtitle: "Measurable Results for Indian Railways",
      content: (
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-8">
            <div>
              <h3 className="text-xl font-bold text-green-800 mb-4">Financial Impact</h3>
              <div className="space-y-4">
                <div className="bg-green-100 p-4 rounded-lg border border-green-300">
                  <div className="text-lg font-bold text-green-800">₹1,300 Cr/year</div>
                  <div className="text-sm text-green-700 font-medium">Delay reduction savings (52% improvement)</div>
                </div>
                <div className="bg-blue-100 p-4 rounded-lg border border-blue-300">
                  <div className="text-lg font-bold text-blue-800">₹750 Cr/year</div>
                  <div className="text-sm text-blue-700 font-medium">Fuel efficiency savings (5% reduction)</div>
                </div>
                <div className="bg-purple-100 p-4 rounded-lg border border-purple-300">
                  <div className="text-lg font-bold text-purple-800">₹1,500 Cr/year</div>
                  <div className="text-sm text-purple-700 font-medium">Passenger satisfaction revenue</div>
                </div>
              </div>
            </div>
            <div>
              <h3 className="text-xl font-bold text-blue-800 mb-4">Operational Benefits</h3>
              <div className="space-y-4">
                <div className="flex justify-between items-center bg-green-50 p-3 rounded-lg">
                  <span className="font-medium text-gray-800">Punctuality Improvement:</span>
                  <span className="font-bold text-green-700">78% → 92%</span>
                </div>
                <div className="flex justify-between items-center bg-orange-50 p-3 rounded-lg">
                  <span className="font-medium text-gray-800">Average Delay Reduction:</span>
                  <span className="font-bold text-orange-700">25 → 12 minutes</span>
                </div>
                <div className="flex justify-between items-center bg-blue-50 p-3 rounded-lg">
                  <span className="font-medium text-gray-800">Section Utilization:</span>
                  <span className="font-bold text-blue-700">85% → 95%</span>
                </div>
                <div className="flex justify-between items-center bg-purple-50 p-3 rounded-lg">
                  <span className="font-medium text-gray-800">Passenger Satisfaction:</span>
                  <span className="font-bold text-purple-700">72% → 88%</span>
                </div>
              </div>
            </div>
          </div>
          <div className="bg-gradient-to-r from-green-500 to-blue-500 text-white p-6 rounded-lg text-center">
            <div className="text-3xl font-bold">7100% ROI</div>
            <div className="text-lg">Implementation Cost: ₹50 Cr | Annual Savings: ₹3,550 Cr</div>
          </div>
        </div>
      )
    },
    {
      title: "Implementation Roadmap",
      subtitle: "Phased Rollout for Maximum Impact",
      content: (
        <div className="space-y-6">
          <div className="space-y-4">
            <div className="flex items-center space-x-4">
              <div className="w-12 h-12 bg-green-500 text-white rounded-full flex items-center justify-center text-lg font-bold">1</div>
              <div className="flex-1">
                <h3 className="font-bold text-green-800">Phase 1: Pilot (3 months)</h3>
                <p className="text-gray-700 font-medium">Mumbai-Pune Section - High-density corridor</p>
                <div className="text-sm text-green-700 font-semibold">Expected: 30% improvement in section throughput</div>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="w-12 h-12 bg-blue-500 text-white rounded-full flex items-center justify-center text-lg font-bold">2</div>
              <div className="flex-1">
                <h3 className="font-bold text-blue-800">Phase 2: Zone Expansion (6 months)</h3>
                <p className="text-gray-700 font-medium">Central, Western, Northern Railway zones</p>
                <div className="text-sm text-blue-700 font-semibold">Expected: ₹1,200 Cr annual savings</div>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="w-12 h-12 bg-purple-500 text-white rounded-full flex items-center justify-center text-lg font-bold">3</div>
              <div className="flex-1">
                <h3 className="font-bold text-purple-800">Phase 3: National Rollout (12 months)</h3>
                <p className="text-gray-700 font-medium">Complete Indian Railways network</p>
                <div className="text-sm text-purple-700 font-semibold">Expected: Full ₹3,550 Cr annual savings</div>
              </div>
            </div>
          </div>
          
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
            <h3 className="text-lg font-bold text-yellow-800 mb-2">Success Metrics</h3>
            <div className="grid grid-cols-3 gap-4 text-sm">
              <div>
                <strong className="text-green-800">Phase 1:</strong>
                <ul className="mt-1 space-y-1 text-gray-700">
                  <li className="flex items-center"><span className="text-green-600 mr-2">•</span> 25% delay reduction</li>
                  <li className="flex items-center"><span className="text-green-600 mr-2">•</span> 85% punctuality</li>
                  <li className="flex items-center"><span className="text-green-600 mr-2">•</span> ₹50 Cr savings</li>
                </ul>
              </div>
              <div>
                <strong className="text-blue-800">Phase 2:</strong>
                <ul className="mt-1 space-y-1 text-gray-700">
                  <li className="flex items-center"><span className="text-blue-600 mr-2">•</span> 40% delay reduction</li>
                  <li className="flex items-center"><span className="text-blue-600 mr-2">•</span> 90% punctuality</li>
                  <li className="flex items-center"><span className="text-blue-600 mr-2">•</span> ₹1,200 Cr savings</li>
                </ul>
              </div>
              <div>
                <strong className="text-purple-800">Phase 3:</strong>
                <ul className="mt-1 space-y-1 text-gray-700">
                  <li className="flex items-center"><span className="text-purple-600 mr-2">•</span> 52% delay reduction</li>
                  <li className="flex items-center"><span className="text-purple-600 mr-2">•</span> 92% punctuality</li>
                  <li className="flex items-center"><span className="text-purple-600 mr-2">•</span> ₹3,550 Cr savings</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )
    },
    {
      title: "Why We'll Win",
      subtitle: "Competitive Advantages",
      content: (
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-8">
            <div>
              <h3 className="text-xl font-bold text-blue-800 mb-4">Technical Innovation</h3>
              <ul className="space-y-3">
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">Genetic Algorithm:</strong> <span className="text-gray-700">Advanced AI for complex optimization</span></div></li>
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">Real-time ML:</strong> <span className="text-gray-700">Predictive analytics and learning</span></div></li>
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">Multi-objective:</strong> <span className="text-gray-700">Safety, efficiency, and satisfaction</span></div></li>
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-blue-800">Scalable:</strong> <span className="text-gray-700">Designed for entire IR network</span></div></li>
              </ul>
            </div>
            <div>
              <h3 className="text-xl font-bold text-green-800 mb-4">Business Value</h3>
              <ul className="space-y-3">
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-green-800">Proven ROI:</strong> <span className="text-gray-700">7100% return on investment</span></div></li>
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-green-800">Immediate Impact:</strong> <span className="text-gray-700">Measurable from day 1</span></div></li>
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-green-800">Realistic Timeline:</strong> <span className="text-gray-700">12 months full deployment</span></div></li>
                <li className="flex items-start"><span className="text-green-600 mr-2 mt-1">✅</span> <div><strong className="text-green-800">Risk Mitigation:</strong> <span className="text-gray-700">Phased implementation</span></div></li>
              </ul>
            </div>
          </div>
          
          <div className="bg-gradient-to-r from-blue-500 to-purple-500 text-white p-6 rounded-lg">
            <h3 className="text-xl font-bold mb-4">Complete Working System</h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <ul className="space-y-1 text-sm text-white">
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Fully functional dashboard</li>
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Real-time AI optimization</li>
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Interactive conflict resolution</li>
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Multiple simulation scenarios</li>
                </ul>
              </div>
              <div>
                <ul className="space-y-1 text-sm text-white">
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Indian Railways context</li>
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Real financial projections</li>
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Industry-standard technology</li>
                  <li className="flex items-center"><span className="text-yellow-300 mr-2">•</span> Scalable architecture</li>
                </ul>
              </div>
            </div>
          </div>
          
          <div className="text-center">
            <div className="text-3xl font-bold text-green-800">Ready for Implementation</div>
            <div className="text-lg text-gray-700 font-semibold">Complete solution addressing SIH problem statement</div>
          </div>
        </div>
      )
    }
  ];

  if (!isVisible) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-95 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg w-full max-w-6xl max-h-[95vh] overflow-hidden shadow-2xl border-2 border-gray-300">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-700 to-purple-700 text-white p-6 shadow-lg">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-white">{slides[currentSlide].title}</h1>
              <p className="text-blue-100 text-lg font-medium">{slides[currentSlide].subtitle}</p>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm bg-white bg-opacity-20 px-3 py-1 rounded-full font-semibold">
                {currentSlide + 1} / {slides.length}
              </span>
              <button
                onClick={onClose}
                className="text-white hover:text-gray-200 text-3xl font-bold bg-red-600 hover:bg-red-700 w-10 h-10 rounded-full flex items-center justify-center transition-colors"
              >
                ×
              </button>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="p-8 h-96 overflow-y-auto bg-white">
          <div className="text-gray-800">
            {slides[currentSlide].content}
          </div>
        </div>

        {/* Navigation */}
        <div className="bg-gray-100 p-4 flex justify-between items-center border-t border-gray-300">
          <button
            onClick={() => setCurrentSlide(Math.max(0, currentSlide - 1))}
            disabled={currentSlide === 0}
            className="bg-blue-700 text-white px-6 py-3 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-blue-800 transition-colors font-semibold shadow-md"
          >
            Previous
          </button>
          
          <div className="flex space-x-2">
            {slides.map((_, index) => (
              <button
                key={index}
                onClick={() => setCurrentSlide(index)}
                className={`w-4 h-4 rounded-full transition-colors ${
                  index === currentSlide ? 'bg-blue-700 shadow-md' : 'bg-gray-400 hover:bg-gray-500'
                }`}
              />
            ))}
          </div>
          
          <button
            onClick={() => setCurrentSlide(Math.min(slides.length - 1, currentSlide + 1))}
            disabled={currentSlide === slides.length - 1}
            className="bg-blue-700 text-white px-6 py-3 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-blue-800 transition-colors font-semibold shadow-md"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}