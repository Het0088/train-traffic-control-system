"""
Decision Support System Controller for Section Controllers
SIH25022: AI-Powered Train Traffic Control
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime, timedelta
import sys
import os

# Add the parent directory to the path to import ai module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai.optimization_engine import OptimizationEngine, Train, Section, TrainType, TrainPriority

app = Flask(__name__)
CORS(app)

# Initialize the optimization engine
engine = OptimizationEngine()

# Load historical data
try:
    engine.load_historical_data(
        delay_data_path='../../clean_daily_delay.csv',
        station_data_path='../../clean_station_avg.csv'
    )
except Exception as e:
    print(f"Warning: Could not load historical data: {e}")

# Mock section data for demo
demo_section = Section("SEC001", length=50.0, max_capacity=8)

# Mock train data for demo
demo_trains = [
    Train(
        id="T001", train_number="12925", type=TrainType.EXPRESS, 
        priority=TrainPriority.HIGH, current_position=10.5, speed=85.0,
        destination="New Delhi", scheduled_arrival=datetime.now() + timedelta(hours=2),
        estimated_arrival=datetime.now() + timedelta(hours=2, minutes=15),
        length=400, passengers=850
    ),
    Train(
        id="T002", train_number="13151", type=TrainType.EXPRESS,
        priority=TrainPriority.MEDIUM, current_position=25.3, speed=78.0,
        destination="Jammu Tawi", scheduled_arrival=datetime.now() + timedelta(hours=1, minutes=30),
        estimated_arrival=datetime.now() + timedelta(hours=1, minutes=45),
        length=350, passengers=720
    ),
    Train(
        id="T003", train_number="16789", type=TrainType.LOCAL,
        priority=TrainPriority.LOW, current_position=5.2, speed=45.0,
        destination="Local Station", scheduled_arrival=datetime.now() + timedelta(minutes=45),
        estimated_arrival=datetime.now() + timedelta(minutes=50),
        length=200, passengers=400
    )
]

demo_section.current_trains = demo_trains

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

@app.route('/api/section/status', methods=['GET'])
def get_section_status():
    """Get current section status with all trains"""
    trains_data = []
    for train in demo_section.current_trains:
        trains_data.append({
            "id": train.id,
            "train_number": train.train_number,
            "type": train.type.value,
            "priority": train.priority.name,
            "current_position": train.current_position,
            "speed": train.speed,
            "destination": train.destination,
            "scheduled_arrival": train.scheduled_arrival.isoformat(),
            "estimated_arrival": train.estimated_arrival.isoformat(),
            "passengers": train.passengers,
            "predicted_delay": engine.predict_delay(train.train_number, datetime.now())
        })
    
    return jsonify({
        "section_id": demo_section.section_id,
        "length": demo_section.length,
        "capacity": demo_section.max_capacity,
        "current_trains": trains_data,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/optimization/precedence', methods=['POST'])
def calculate_precedence():
    """Calculate optimal train precedence"""
    try:
        precedence_order = engine.calculate_train_precedence(demo_trains, demo_section)
        
        # Get detailed recommendations
        recommendations = []
        for i, train_id in enumerate(precedence_order):
            train = next(t for t in demo_trains if t.id == train_id)
            recommendations.append({
                "train_id": train_id,
                "train_number": train.train_number,
                "priority_rank": i + 1,
                "action": "proceed" if i < 2 else "hold",
                "estimated_delay": engine.predict_delay(train.train_number, datetime.now()),
                "reasoning": f"Priority rank {i+1} based on multi-criteria optimization",
                "confidence": 0.85 + (0.1 * (3-i)) if i < 3 else 0.75
            })
        
        return jsonify({
            "precedence_order": precedence_order,
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/optimization/crossings', methods=['POST'])
def optimize_crossings():
    """Optimize train crossings"""
    try:
        data = request.get_json() or {}
        time_window = data.get('time_window', 60)
        
        crossing_schedule = engine.optimize_crossings(demo_section, time_window)
        
        return jsonify({
            "crossing_schedule": crossing_schedule,
            "time_window_minutes": time_window,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/simulation/scenario', methods=['POST'])
def run_scenario_simulation():
    """Run what-if scenario simulation"""
    try:
        data = request.get_json()
        
        # Use demo data if no specific scenario provided
        scenario_params = {
            'trains': demo_trains,
            'section': demo_section,
            **data
        }
        
        results = engine.simulate_scenario(scenario_params)
        
        return jsonify({
            "simulation_results": results,
            "scenario_params": {
                "trains_count": len(demo_trains),
                "section_id": demo_section.section_id,
                "timestamp": datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analytics/performance', methods=['GET'])
def get_performance_metrics():
    """Get performance metrics and KPIs"""
    try:
        time_period = request.args.get('period', '24h')
        metrics = engine.get_performance_metrics(time_period)
        
        return jsonify({
            "metrics": metrics,
            "time_period": time_period,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/trains/delay-prediction', methods=['POST'])
def predict_train_delay():
    """Predict delay for a specific train"""
    try:
        data = request.get_json()
        train_number = data.get('train_number')
        
        if not train_number:
            return jsonify({"error": "train_number is required"}), 400
            
        predicted_delay = engine.predict_delay(train_number, datetime.now())
        
        return jsonify({
            "train_number": train_number,
            "predicted_delay_minutes": predicted_delay,
            "confidence": 0.82,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/controller/override', methods=['POST'])
def controller_override():
    """Handle controller override decisions"""
    try:
        data = request.get_json()
        
        override_data = {
            "train_id": data.get('train_id'),
            "action": data.get('action'),  # 'proceed', 'hold', 'reroute'
            "reason": data.get('reason'),
            "controller_id": data.get('controller_id'),
            "timestamp": datetime.now().isoformat()
        }
        
        # Log the override (in production, this would go to audit trail)
        print(f"Controller Override: {override_data}")
        
        return jsonify({
            "status": "override_accepted",
            "override_id": f"OVR_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "data": override_data
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Starting AI-Powered Train Traffic Control System")
    print("SIH25022: Decision Support System for Section Controllers")
    app.run(debug=True, host='0.0.0.0', port=5000)
