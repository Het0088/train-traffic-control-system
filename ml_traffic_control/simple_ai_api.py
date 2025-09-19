"""
Simple AI API for Train Traffic Control
Working version for hackathon demo
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import torch
import numpy as np
import pickle
from pathlib import Path
from typing import List, Dict, Optional
import uvicorn
from datetime import datetime

app = FastAPI(title="Train AI API", version="1.0.0")

# Global model and normalization parameters
model = None
norm_params = None

class HackathonTrafficAI(torch.nn.Module):
    def __init__(self, input_dim=22, hidden_dim=128):
        super().__init__()
        
        self.encoder = torch.nn.Sequential(
            torch.nn.Linear(input_dim, hidden_dim),
            torch.nn.ReLU(),
            torch.nn.Dropout(0.2),
            torch.nn.Linear(hidden_dim, hidden_dim//2),
            torch.nn.ReLU(),
            torch.nn.Dropout(0.1)
        )
        
        self.collision_head = torch.nn.Sequential(
            torch.nn.Linear(hidden_dim//2, 32),
            torch.nn.ReLU(),
            torch.nn.Linear(32, 1),
            torch.nn.Sigmoid()
        )
        
        self.delay_head = torch.nn.Sequential(
            torch.nn.Linear(hidden_dim//2, 32),
            torch.nn.ReLU(),
            torch.nn.Linear(32, 1)
        )
        
        self.track_head = torch.nn.Sequential(
            torch.nn.Linear(hidden_dim//2, 32),
            torch.nn.ReLU(),
            torch.nn.Linear(32, 6),
            torch.nn.Softmax(dim=-1)
        )
        
    def forward(self, x):
        features = self.encoder(x)
        
        return {
            'collision_risk': self.collision_head(features),
            'delay_prediction': torch.relu(self.delay_head(features)),
            'track_recommendation': self.track_head(features)
        }

class TrainInput(BaseModel):
    station_id: int = 0
    track_id: int = 0
    priority_id: int = 2
    current_speed: float = 80.0
    passenger_count: int = 500
    distance_to_station: float = 5.0
    weather_impact: int = 0
    visibility: int = 8000
    temperature: float = 25.0
    humidity: int = 60
    signal_status: int = 0
    track_occupancy: float = 0.5
    section_capacity: float = 0.7
    hour_of_day: int = 12
    day_of_week: int = 1
    acceleration: float = 0.0
    brake_pressure: float = 50.0
    engine_load: float = 70.0
    fuel_efficiency: float = 15.0
    network_congestion: float = 0.5
    priority_conflicts: int = 0
    maintenance_windows: int = 0

def load_ai_model():
    global model, norm_params
    
    try:
        model_path = Path("models/hackathon_ai_model.pth")
        norm_path = Path("models/normalization_params.pkl")
        
        if model_path.exists():
            checkpoint = torch.load(model_path, map_location='cpu')
            model = HackathonTrafficAI(checkpoint['input_dim'])
            model.load_state_dict(checkpoint['model_state_dict'])
            model.eval()
            
            if norm_path.exists():
                with open(norm_path, 'rb') as f:
                    norm_params = pickle.load(f)
            else:
                norm_params = checkpoint['normalization_params']
            
            print("✅ AI model loaded successfully")
            return True
        else:
            print("⚠️ Model file not found, using simulation mode")
            return False
            
    except Exception as e:
        print(f"❌ Failed to load AI model: {e}")
        return False

def preprocess_input(train_data: TrainInput):
    features = np.array([
        train_data.station_id, train_data.track_id, train_data.priority_id,
        train_data.current_speed, train_data.passenger_count, train_data.distance_to_station,
        train_data.weather_impact, train_data.visibility, train_data.temperature,
        train_data.humidity, train_data.signal_status, train_data.track_occupancy,
        train_data.section_capacity, train_data.hour_of_day, train_data.day_of_week,
        train_data.acceleration, train_data.brake_pressure, train_data.engine_load,
        train_data.fuel_efficiency, train_data.network_congestion, 
        train_data.priority_conflicts, train_data.maintenance_windows
    ], dtype=np.float32)
    
    if norm_params:
        features = (features - norm_params['mean']) / norm_params['std']
    
    return torch.FloatTensor(features).unsqueeze(0)

@app.on_event("startup")
async def startup_event():
    success = load_ai_model()
    if not success:
        print("⚠️ AI model not loaded - predictions will be simulated")

@app.get("/")
async def root():
    return {
        "message": "Train Traffic Control AI API",
        "status": "running",
        "model_loaded": model is not None,
        "version": "1.0.0"
    }

@app.post("/predict/collision-risk")
async def predict_collision_risk(train_data: TrainInput):
    try:
        if model is None:
            # Fallback simulation
            collision_risk = min(1.0, max(0.0, 
                train_data.signal_status * 0.3 + 
                (train_data.track_occupancy > 0.8) * 0.2 +
                train_data.weather_impact * 0.15 + 
                np.random.normal(0, 0.1)
            ))
            delay_minutes = max(0, train_data.weather_impact * 5 + train_data.signal_status * 3 + np.random.normal(0, 2))
            optimal_track = np.random.randint(0, 6)
            track_probs = np.random.rand(6).tolist()
        else:
            # Real model prediction
            input_tensor = preprocess_input(train_data)
            
            with torch.no_grad():
                predictions = model(input_tensor)
                
                collision_risk = predictions['collision_risk'][0].item()
                delay_minutes = predictions['delay_prediction'][0].item()
                track_probs = predictions['track_recommendation'][0].tolist()
                optimal_track = int(np.argmax(track_probs))
        
        # Generate recommendations
        recommendations = []
        if collision_risk > 0.7:
            recommendations.append("🚨 HIGH COLLISION RISK - Immediate intervention required")
        elif collision_risk > 0.4:
            recommendations.append("⚠️ Moderate collision risk - Monitor closely")
        else:
            recommendations.append("✅ Low collision risk - Normal operations")
        
        if delay_minutes > 15:
            recommendations.append(f"⏰ Significant delay predicted ({delay_minutes:.1f} min)")
        elif delay_minutes > 5:
            recommendations.append(f"⏱️ Minor delay expected ({delay_minutes:.1f} min)")
        
        recommendations.append(f"🛤️ Optimal track: Track {optimal_track}")
        
        return {
            "collision_risk": round(collision_risk, 3),
            "delay_minutes": round(delay_minutes, 1),
            "optimal_track": optimal_track,
            "track_probabilities": [round(p, 3) for p in track_probs],
            "confidence_score": round(1.0 - abs(collision_risk - 0.5) * 2, 3),
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/predict/batch")
async def predict_batch(request: dict):
    """Batch predictions for multiple trains"""
    try:
        trains = request.get('trains', [])
        if not trains:
            return {"predictions": [], "batch_size": 0}
        
        results = []
        for train_data in trains:
            # Convert dict to TrainInput model
            train_input = TrainInput(**train_data)
            prediction = await predict_collision_risk(train_input)
            results.append(prediction)
        
        return {
            "batch_size": len(results),
            "predictions": results,
            "processed_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")

@app.get("/demo/scenario/{scenario_name}")
async def demo_scenario(scenario_name: str):
    scenarios = {
        "high_risk": TrainInput(
            station_id=1, track_id=2, priority_id=1, current_speed=120,
            passenger_count=800, distance_to_station=1.5, weather_impact=2,
            visibility=300, temperature=35, humidity=85, signal_status=2,
            track_occupancy=0.9, section_capacity=0.8, hour_of_day=8, day_of_week=1
        ),
        "normal": TrainInput(
            station_id=3, track_id=1, priority_id=2, current_speed=80,
            passenger_count=400, distance_to_station=5.0, weather_impact=0,
            visibility=8000, temperature=25, humidity=60, signal_status=0,
            track_occupancy=0.4, section_capacity=0.6, hour_of_day=14, day_of_week=3
        ),
        "delay_risk": TrainInput(
            station_id=2, track_id=3, priority_id=3, current_speed=60,
            passenger_count=1200, distance_to_station=8.0, weather_impact=1,
            visibility=2000, temperature=5, humidity=90, signal_status=1,
            track_occupancy=0.7, section_capacity=0.9, hour_of_day=18, day_of_week=5
        )
    }
    
    if scenario_name not in scenarios:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    return await predict_collision_risk(scenarios[scenario_name])

@app.get("/model/info")
async def model_info():
    if model is None:
        return {"status": "Model not loaded", "using_simulation": True}
    
    return {
        "model_loaded": True,
        "parameters": sum(p.numel() for p in model.parameters()),
        "capabilities": [
            "Collision Risk Prediction",
            "Delay Estimation", 
            "Track Optimization",
            "Real-time Inference"
        ]
    }

if __name__ == "__main__":
    print("🚂 Starting Train Traffic Control AI API...")
    uvicorn.run(app, host="0.0.0.0", port=8000)