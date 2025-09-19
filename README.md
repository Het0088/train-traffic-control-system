# SIH25022: AI-Powered Train Traffic Control System

## 🚆 Project Overview

**Maximizing Section Throughput Using AI-Powered Precise Train Traffic Control**

This is a comprehensive AI-powered decision support system designed for Smart India Hackathon 2025 (SIH25022) under the Ministry of Railways. The system assists section controllers in making optimized, real-time decisions for train precedence and crossings to maximize throughput and minimize overall train travel time.

## 🎯 Problem Statement (SIH25022)

**Organization**: Ministry of Railways  
**Theme**: Transportation & Logistics

Currently, experienced traffic controllers oversee operations and take real-time decisions based on operational conditions and institutional knowledge. With rising traffic volumes and higher expectations for punctuality, safety, and efficiency, manual decision-making alone is becoming insufficient. This system provides intelligent decision-support tools powered by optimization algorithms and AI to enhance precision, scalability, and responsiveness.

## ✨ Key Features

### 🤖 AI Optimization Engine
- **Advanced Algorithms**: Genetic algorithms and combinatorial optimization
- **Priority-based Scheduling**: Dynamic train prioritization based on multiple factors
- **Conflict Resolution**: Automated detection and resolution of scheduling conflicts
- **Real-time Optimization**: Continuous schedule optimization based on current conditions

### 📊 Real-time Dashboard
- **Live Train Tracking**: Real-time position and status monitoring
- **Performance Metrics**: KPIs including on-time performance, throughput, and utilization
- **Conflict Alerts**: Immediate notifications for potential conflicts
- **Interactive Controls**: User-friendly interface for manual overrides

### 🔄 Simulation & What-If Analysis
- **Scenario Testing**: Test different configurations and strategies
- **Impact Analysis**: Predict outcomes of scheduling changes
- **Emergency Planning**: Simulate emergency protocols and responses
- **Performance Comparison**: Compare different optimization strategies

### 🛡️ Safety & Security
- **Multi-layer Authentication**: Role-based access control
- **Audit Trails**: Complete logging of all decisions and changes
- **Safety Constraints**: Built-in safety rules and violation detection
- **Emergency Protocols**: Automated emergency response procedures

## 🏗️ System Architecture

```
Frontend (Next.js + React)
├── Authentication & User Management
├── Real-time Dashboard
├── Simulation Interface
└── Performance Analytics

Backend (Node.js + Express)
├── AI Optimization Engine
├── Conflict Detection System
├── Simulation Engine
├── Real-time Data Processing
└── API Integration Layer

Real-time Communication (Socket.IO)
├── Live Train Updates
├── Conflict Notifications
├── Optimization Results
└── Emergency Alerts
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18+ 
- npm or yarn
- MongoDB (optional, uses in-memory data for demo)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd train-traffic-control-system
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start the development servers**
   ```bash
   # Start both frontend and backend
   npm run dev:all

   # Or start individually
   npm run dev      # Frontend only
   npm run backend  # Backend only
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:3001
   - Demo credentials: Any username/password

## 📱 Usage Guide

### Login
- Use any username and password for demo access
- Select your role: Controller, Supervisor, or Admin

### Dashboard Overview
- **Metrics**: View real-time performance indicators
- **Train Status**: Monitor active trains and their positions
- **Conflicts**: Review and resolve scheduling conflicts
- **Quick Actions**: Access optimization and simulation tools

### AI Optimization
1. Navigate to the optimization section
2. Select trains and section parameters
3. Run optimization algorithm
4. Review recommendations and apply changes

### Simulation
1. Choose a predefined scenario or create custom one
2. Set simulation parameters
3. Run simulation and analyze results
4. Compare different strategies

## 🔧 Configuration

### Environment Variables
```env
NODE_ENV=development
PORT=3001
JWT_SECRET=your-secret-key
MONGODB_URI=mongodb://localhost:27017/train_traffic_control
FRONTEND_URL=http://localhost:3000
```

### Optimization Parameters
- **Section Capacity**: Maximum concurrent trains
- **Safety Margins**: Minimum separation times
- **Priority Weights**: Importance factors for different train types
- **Delay Thresholds**: Acceptable delay limits

## 🧪 Testing

### Running Tests
```bash
npm test                # Run all tests
npm run test:unit      # Unit tests only
npm run test:integration # Integration tests
npm run test:e2e       # End-to-end tests
```

### Test Coverage
- AI Optimization algorithms
- Conflict detection logic
- API endpoints
- User interface components

## 📈 Performance Metrics

The system tracks several key performance indicators:

- **Throughput**: Number of trains processed per hour
- **On-Time Performance**: Percentage of trains arriving on schedule
- **Average Delay**: Mean delay time across all trains
- **Section Utilization**: Percentage of track capacity used
- **Conflict Resolution Time**: Speed of conflict detection and resolution

## 🔍 API Documentation

### Authentication
```
POST /api/auth/login
POST /api/auth/logout
```

### Train Management
```
GET /api/trains          # List all trains
GET /api/trains/:id      # Get specific train
POST /api/trains         # Add new train
PUT /api/trains/:id      # Update train
```

### Optimization
```
POST /api/optimization/section    # Optimize section
GET /api/optimization/history     # Get optimization history
```

### Simulation
```
POST /api/simulation/run         # Run simulation
GET /api/simulation/realtime     # Get real-time updates
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🏆 Hackathon Submission

**Team**: [Your Team Name]
**Theme**: Transportation & Logistics
**Organization**: Ministry of Railways
**Problem Statement**: SIH25022 - Maximizing Section Throughput Using AI-Powered Precise Train Traffic Control

## 📞 Support

For questions and support:
- Create an issue on GitHub
- Contact the development team
- Check the documentation wiki

---

**Built with ❤️ for Smart India Hackathon 2025**