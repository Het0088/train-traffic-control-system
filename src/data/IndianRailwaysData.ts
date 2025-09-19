// Indian Railways Specific Data and Context
export const INDIAN_RAILWAYS_DATA = {
  // Real Indian Railway Zones
  zones: [
    { id: 'CR', name: 'Central Railway', headquarters: 'Mumbai' },
    { id: 'WR', name: 'Western Railway', headquarters: 'Mumbai' },
    { id: 'NR', name: 'Northern Railway', headquarters: 'New Delhi' },
    { id: 'SR', name: 'Southern Railway', headquarters: 'Chennai' },
    { id: 'ER', name: 'Eastern Railway', headquarters: 'Kolkata' },
    { id: 'NCR', name: 'North Central Railway', headquarters: 'Allahabad' }
  ],

  // Major Railway Sections
  sections: [
    { id: 'MUMBAI_PUNE', name: 'Mumbai-Pune Section', length: 163, type: 'High Density' },
    { id: 'DELHI_AGRA', name: 'Delhi-Agra Section', length: 195, type: 'Express Corridor' },
    { id: 'CHENNAI_BANGALORE', name: 'Chennai-Bangalore Section', length: 362, type: 'IT Corridor' },
    { id: 'KOLKATA_HOWRAH', name: 'Kolkata-Howrah Section', length: 45, type: 'Urban Network' }
  ],

  // Real Train Categories
  trainTypes: {
    rajdhani: { priority: 10, speed: 130, punctualityTarget: 95 },
    shatabdi: { priority: 9, speed: 150, punctualityTarget: 90 },
    vande_bharat: { priority: 10, speed: 160, punctualityTarget: 98 },
    express: { priority: 7, speed: 100, punctualityTarget: 80 },
    passenger: { priority: 5, speed: 60, punctualityTarget: 70 },
    freight: { priority: 3, speed: 50, punctualityTarget: 60 },
    emu: { priority: 6, speed: 90, punctualityTarget: 85 }
  },

  // Performance Benchmarks (Current Indian Railways)
  currentPerformance: {
    punctuality: 78, // Current IR punctuality
    averageDelay: 25, // minutes
    sectionUtilization: 85,
    passengerSatisfaction: 72
  },

  // Target Improvements with AI
  targetImprovement: {
    punctuality: 92, // +14% improvement
    averageDelay: 12, // -52% improvement
    sectionUtilization: 95, // +10% improvement
    passengerSatisfaction: 88 // +16% improvement
  }
};

// Indian Railways Challenges
export const IR_CHALLENGES = {
  infrastructure: [
    'Limited track capacity on high-density routes',
    'Single line sections causing bottlenecks',
    'Platform congestion at major stations',
    'Signal system limitations'
  ],
  operational: [
    'Manual coordination between controllers',
    'Lack of real-time optimization',
    'Reactive rather than proactive management',
    'Limited cross-sectional coordination'
  ],
  economic: [
    'Revenue loss due to delays',
    'Increased fuel consumption',
    'Passenger compensation costs',
    'Operational inefficiencies'
  ]
};

// ROI Calculations
export const ROI_PROJECTIONS = {
  delayReduction: {
    currentLoss: '₹2,500 crores annually', // Due to delays
    projectedSaving: '₹1,300 crores annually', // 52% reduction
    implementation: '₹50 crores', // System deployment
    roi: '2600%' // Over 5 years
  },
  fuelSavings: {
    currentConsumption: '₹15,000 crores annually',
    projectedSaving: '₹750 crores annually', // 5% efficiency gain
    roi: '1500%'
  },
  passengerSatisfaction: {
    increasedRevenue: '₹500 crores annually', // Better service
    brandValue: '₹1,000 crores' // Improved reputation
  }
};