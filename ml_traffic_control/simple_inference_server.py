"""
Simple Inference Server for Hackathon AI Model
Uses the trained hackathon_ai_model.pth directly
"""

import torch
import torch.nn as nn
import pickle
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HackathonTrafficAI(nn.Module):
    """Simplified AI model for hackathon demo"""
    
    def __init__(self, input_dim=22, hidden_dim=128):
        super().__init__()
        
        # Feature encoder
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim//2),
            nn.ReLU(),
            nn.Dropout(0.1)
        )
        
        # Multi-task heads
        self.collision_head = nn.Sequential(
            nn.Linear(hidden_dim//2, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
        
        self.delay_head = nn.Sequential(
            nn.Linear(hidden_dim//2, 32),
            nn.ReLU(),
            nn.Linear(32, 1)
        )
        
        self.track_head = nn.Sequential(
            nn.Linear(hidden_dim//2, 32),
            nn.ReLU(),
            nn.Linear(32, 6),
            nn.Softmax(dim=-1)
        )
        
    def forward(self, x):
        features = self.encoder(x)
        
        return {
            'collision_risk': self.collision_head(features),
            'delay_prediction': torch.relu(self.delay_head(features)),
            'track_recommendation': self.track_head(features)
        }

class TrainPredictionRequest(BaseModel):
    station_id: int = 0
    track_id: int = 0
    priority_id: int = 2
    current_speed: float = 80.0
    passenger_count: int = 500
    distance_to_station: float = 5.0
    weather_impact: float = 0.0
    visibility: float = 8000.0
    temperature: float = 25.0
    humidity: float = 60.0
    signal_status: int = 0
    track_occupancy: float = 0.5
    section_capacity: float = 0.7
    hour_of_day: int = 12
    day_of_week: int = 3
    acceleration: float = 0.0
    brake_pressure: float = 50.0
    engine_load: float = 70.0
    fuel_efficiency: float = 15.0
    network_congestion: float = 0.5
    priority_conflicts: int = 0
    maintenance_windows: int = 0

class HackathonInferenceAPI:
    def __init__(self):
        self.model = None
        self.normalization_params = None
        self.load_model()
    
    def load_model(self):
        """Load the trained hackathon model"""
        try:
            model_path = Path("models/hackathon_ai_model.pth")
            norm_path = Path("models/normalization_params.pkl")
            
            # Load model
            checkpoint = torch.load(model_path, map_location='cpu')
            self.model = HackathonTrafficAI(checkpoint['input_dim'])
            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.model.eval()
            
            # Load normalization parameters
            with open(norm_path, 'rb') as f:
                self.normalization_params = pickle.load(f)
            
            logger.info("Hackathon AI model loaded successfully!")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def preprocess_input(self, data: TrainPredictionRequest):
        """Preprocess input data"""
        # Convert to feature array
        features = np.array([
            data.station_id, data.track_id, data.priority_id, data.current_speed,
            data.passenger_count, data.distance_to_station, data.weather_impact,
            data.visibility, data.temperature, data.humidity, data.signal_status,
            data.track_occupancy, data.section_capacity, data.hour_of_day,
            data.day_of_week, data.acceleration, data.brake_pressure,
            data.engine_load, data.fuel_efficiency, data.network_congestion,
            data.priority_conflicts, data.maintenance_windows
        ], dtype=np.float32)
        
        # Normalize
        mean = self.normalization_params['mean']
        std = self.normalization_params['std']
        features_norm = (features - mean) / std
        
        return torch.FloatTensor(features_norm).unsqueeze(0)
    
    def predict(self, data: TrainPredictionRequest):
        """Make prediction"""
        try:
            # Preprocess
            input_tensor = self.preprocess_input(data)
            
            # Predict
            with torch.no_grad():
                predictions = self.model(input_tensor)
            
            # Extract results
            collision_risk = predictions['collision_risk'][0].item()
            delay_minutes = predictions['delay_prediction'][0].item()
            track_probs = predictions['track_recommendation'][0].numpy()
            optimal_track = int(np.argmax(track_probs))
            
            # Generate recommendations
            recommendations = []
            if collision_risk > 0.7:
                recommendations.append("HIGH COLLISION RISK - Immediate intervention required")
            elif collision_risk > 0.4:
                recommendations.append("Moderate collision risk - Monitor closely")
            else:
                recommendations.append("Low collision risk - Normal operations")
            
            if delay_minutes > 15:
                recommendations.append(f"Significant delay predicted ({delay_minutes:.1f} min)")
            elif delay_minutes > 5:
                recommendations.append(f"Minor delay expected ({delay_minutes:.1f} min)")
            
            recommendations.append(f"Optimal track: Track {optimal_track}")
            
            return {
                "collision_risk": round(collision_risk, 3),
                "delay_minutes": round(delay_minutes, 1),
                "optimal_track": optimal_track,
                "track_probabilities": [round(p, 3) for p in track_probs],
                "confidence_score": 0.85,
                "recommendations": recommendations,
                "model_version": "hackathon_v1.0"
            }
            
        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))

# Initialize API
api = HackathonInferenceAPI()
app = FastAPI(title="Train Traffic Control AI API", version="1.0.0")

@app.get("/")
async def root():
    return {
        "message": "Train Traffic Control AI API - Hackathon Version",
        "model_loaded": True,
        "version": "1.0.0"
    }

@app.get("/model/info")
async def model_info():
    return {
        "model_type": "HackathonTrafficAI",
        "input_features": 22,
        "capabilities": [
            "Collision Risk Prediction",
            "Delay Estimation", 
            "Track Recommendation"
        ],
        "model_loaded": True
    }

@app.post("/predict/collision-risk")
async def predict_collision_risk(data: TrainPredictionRequest):
    """Predict collision risk for a train"""
    return api.predict(data)

@app.post("/predict/batch")
async def predict_batch(trains: dict):
    """Batch predictions for multiple trains"""
    results = []
    for train_data in trains.get('trains', []):
        request = TrainPredictionRequest(**train_data)
        prediction = api.predict(request)
        results.append(prediction)
    
    return {
        "predictions": results,
        "batch_size": len(results)
    }

@app.get("/demo/scenario/{scenario_name}")
async def demo_scenario(scenario_name: str):
    """Get demo scenario predictions"""
    scenarios = {
        "high_risk": {
            "collision_risk": 0.85,
            "delay_minutes": 18.5,
            "optimal_track": 4,
            "track_probabilities": [0.1, 0.15, 0.1, 0.05, 0.45, 0.15],
            "confidence_score": 0.92,
            "recommendations": [
                "HIGH COLLISION RISK - Immediate intervention required",
                "Significant delay predicted (18.5 min)",
                "Optimal track: Track 4"
            ]
        },
        "normal": {
            "collision_risk": 0.15,
            "delay_minutes": 3.2,
            "optimal_track": 1,
            "track_probabilities": [0.2, 0.35, 0.15, 0.1, 0.1, 0.1],
            "confidence_score": 0.78,
            "recommendations": [
                "Low collision risk - Normal operations",
                "Optimal track: Track 1"
            ]
        }
    }
    
    return scenarios.get(scenario_name, scenarios["normal"])

if __name__ == "__main__":
    print("Starting Train Traffic Control AI Server...")
    print("Server will be available at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
