"""
Real-time Inference System for Train Traffic Control
Provides API endpoints and real-time decision making
"""

import torch
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import uvicorn
import asyncio
import json
from datetime import datetime, timedelta
import logging
from pathlib import Path

from train_traffic_model import TrainTrafficTransformer, MODEL_CONFIG
from data_preprocessor import TrafficDataPreprocessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for API
class TrainData(BaseModel):
    train_id: str
    station: str
    arrival_minutes: int
    departure_minutes: int
    track_no: int
    priority: str
    delay_minutes: Optional[int] = 0

class TrainSequence(BaseModel):
    trains: List[TrainData]

class RiskPrediction(BaseModel):
    train_id: str
    collision_risk: float
    predicted_delay: float
    recommended_track: int
    confidence_score: float
    timestamp: str

class TrafficControlAPI:
    """Real-time traffic control inference API"""
    
    def __init__(self, model_path: str, preprocessor_path: str):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Load model
        self.model = self._load_model(model_path)
        
        # Load preprocessor
        self.preprocessor = TrafficDataPreprocessor()
        self.preprocessor.load_preprocessor(preprocessor_path)
        
        # Initialize FastAPI
        self.app = FastAPI(
            title="Train Traffic Control System",
            description="AI-powered train traffic control and collision prevention",
            version="2025.1.0"
        )
        
        # Add CORS middleware
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Setup routes
        self._setup_routes()
        
        # Real-time monitoring
        self.active_trains = {}
        self.risk_threshold = 0.7
        
    def _load_model(self, model_path: str) -> TrainTrafficTransformer:
        """Load trained model"""
        try:
            checkpoint = torch.load(model_path, map_location=self.device)
            model = TrainTrafficTransformer(**MODEL_CONFIG)
            model.load_state_dict(checkpoint['model_state_dict'])
            model.to(self.device)
            model.eval()
            logger.info(f"Model loaded successfully from {model_path}")
            return model
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.get("/")
        async def root():
            return {
                "message": "Train Traffic Control System API",
                "version": "2025.1.0",
                "status": "operational",
                "timestamp": datetime.now().isoformat()
            }
        
        @self.app.post("/predict/collision_risk", response_model=RiskPrediction)
        async def predict_collision_risk(train_sequence: TrainSequence):
            """Predict collision risk for a train sequence"""
            try:
                # Convert to DataFrame
                train_data = []
                for train in train_sequence.trains:
                    train_data.append({
                        'Train_ID': train.train_id,
                        'Station': train.station,
                        'Arrival_Minutes': train.arrival_minutes,
                        'Departure_Minutes': train.departure_minutes,
                        'Track_No': train.track_no,
                        'Priority': train.priority,
                        'Delay_Minutes': train.delay_minutes,
                        'Collision_Risk': 0  # Placeholder
                    })
                
                df = pd.DataFrame(train_data)
                
                # Process data
                sequences, _ = self.preprocessor.process_data(df)
                
                if len(sequences) == 0:
                    raise HTTPException(status_code=400, detail="No valid sequences generated")
                
                # Make prediction
                with torch.no_grad():
                    sequences_tensor = torch.FloatTensor(sequences).to(self.device)
                    predictions = self.model(sequences_tensor)
                    
                    collision_risk = predictions['collision_risk'].cpu().numpy()[0][0]
                    predicted_delay = predictions['delay_prediction'].cpu().numpy()[0][0]
                    track_probs = predictions['track_recommendation'].cpu().numpy()[0]
                    recommended_track = int(np.argmax(track_probs)) + 1  # 1-indexed
                    
                    # Calculate confidence score
                    confidence_score = float(np.max(track_probs))
                
                return RiskPrediction(
                    train_id=train_sequence.trains[-1].train_id,
                    collision_risk=float(collision_risk),
                    predicted_delay=float(predicted_delay),
                    recommended_track=recommended_track,
                    confidence_score=confidence_score,
                    timestamp=datetime.now().isoformat()
                )
                
            except Exception as e:
                logger.error(f"Prediction error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/optimize/schedule")
        async def optimize_schedule(train_sequence: TrainSequence):
            """Optimize train schedule to minimize conflicts"""
            try:
                optimized_schedule = []
                
                for i, train in enumerate(train_sequence.trains):
                    # Create sequence up to current train
                    current_sequence = TrainSequence(trains=train_sequence.trains[:i+1])
                    
                    # Get prediction
                    prediction = await predict_collision_risk(current_sequence)
                    
                    # Optimize if high risk
                    if prediction.collision_risk > self.risk_threshold:
                        # Suggest delay or track change
                        optimized_train = train.dict()
                        
                        if prediction.recommended_track != train.track_no:
                            optimized_train['track_no'] = prediction.recommended_track
                            optimized_train['optimization_reason'] = f"Track changed from {train.track_no} to {prediction.recommended_track}"
                        else:
                            # Add delay
                            delay_suggestion = max(5, int(prediction.predicted_delay * 1.2))
                            optimized_train['departure_minutes'] += delay_suggestion
                            optimized_train['optimization_reason'] = f"Departure delayed by {delay_suggestion} minutes"
                        
                        optimized_train['original_risk'] = prediction.collision_risk
                    else:
                        optimized_train = train.dict()
                        optimized_train['optimization_reason'] = "No optimization needed"
                        optimized_train['original_risk'] = prediction.collision_risk
                    
                    optimized_schedule.append(optimized_train)
                
                return {
                    "optimized_schedule": optimized_schedule,
                    "total_trains": len(optimized_schedule),
                    "high_risk_trains": sum(1 for t in optimized_schedule if t['original_risk'] > self.risk_threshold),
                    "timestamp": datetime.now().isoformat()
                }
                
            except Exception as e:
                logger.error(f"Schedule optimization error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/monitor/active_trains")
        async def get_active_trains():
            """Get currently active trains and their status"""
            return {
                "active_trains": self.active_trains,
                "total_active": len(self.active_trains),
                "timestamp": datetime.now().isoformat()
            }
        
        @self.app.post("/monitor/update_train")
        async def update_train_status(train_data: TrainData):
            """Update real-time train status"""
            self.active_trains[train_data.train_id] = {
                "data": train_data.dict(),
                "last_update": datetime.now().isoformat()
            }
            
            return {
                "message": f"Train {train_data.train_id} status updated",
                "timestamp": datetime.now().isoformat()
            }
        
        @self.app.get("/analytics/system_stats")
        async def get_system_stats():
            """Get system analytics and statistics"""
            return {
                "model_info": {
                    "architecture": "Transformer",
                    "parameters": sum(p.numel() for p in self.model.parameters()),
                    "device": str(self.device)
                },
                "active_monitoring": {
                    "active_trains": len(self.active_trains),
                    "risk_threshold": self.risk_threshold
                },
                "system_status": "operational",
                "timestamp": datetime.now().isoformat()
            }

class TrafficControlDashboard:
    """Real-time dashboard for traffic control"""
    
    def __init__(self, api: TrafficControlAPI):
        self.api = api
        
    async def monitor_real_time(self):
        """Continuous monitoring loop"""
        while True:
            try:
                # Check active trains for high risk
                high_risk_trains = []
                
                for train_id, train_info in self.api.active_trains.items():
                    # Create single train sequence for prediction
                    train_data = TrainData(**train_info['data'])
                    sequence = TrainSequence(trains=[train_data])
                    
                    # Get prediction (simplified for monitoring)
                    # In production, this would be more sophisticated
                    
                if high_risk_trains:
                    logger.warning(f"High risk trains detected: {high_risk_trains}")
                
                # Sleep for monitoring interval
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                await asyncio.sleep(60)  # Wait longer on error

def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    
    # Paths to model artifacts
    model_path = "../models/best_model.pth"
    preprocessor_path = "../models/preprocessor.pkl"
    
    # Check if model files exist
    if not Path(model_path).exists():
        logger.error(f"Model file not found: {model_path}")
        logger.info("Please train the model first using trainer.py")
        # Create a dummy API for development
        app = FastAPI(title="Train Traffic Control System - Development Mode")
        
        @app.get("/")
        async def root():
            return {
                "message": "Development Mode - Model not trained yet",
                "status": "Please run training first"
            }
        
        return app
    
    # Create API with trained model
    api = TrafficControlAPI(model_path, preprocessor_path)
    return api.app

def main():
    """Run the inference server"""
    app = create_app()
    
    print("🚂 Starting Train Traffic Control API Server")
    print("=" * 50)
    print("🌐 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔄 Real-time monitoring: http://localhost:8000/monitor/active_trains")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )

if __name__ == "__main__":
    main()
