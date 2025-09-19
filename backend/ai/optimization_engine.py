"""
AI-Powered Train Traffic Control Optimization Engine
SIH25022: Maximizing Section Throughput Using AI-Powered Precise Train Traffic Control
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import heapq
from dataclasses import dataclass
from enum import Enum

class TrainType(Enum):
    EXPRESS = "express"
    LOCAL = "local"
    FREIGHT = "freight"
    SPECIAL = "special"
    MAINTENANCE = "maintenance"

class TrainPriority(Enum):
    HIGH = 1
    MEDIUM = 2
    LOW = 3

@dataclass
class Train:
    id: str
    train_number: str
    type: TrainType
    priority: TrainPriority
    current_position: float  # km from section start
    speed: float  # km/h
    destination: str
    scheduled_arrival: datetime
    estimated_arrival: datetime
    length: float  # meters
    passengers: int
    
class Section:
    def __init__(self, section_id: str, length: float, max_capacity: int):
        self.section_id = section_id
        self.length = length  # km
        self.max_capacity = max_capacity
        self.signals = []
        self.crossings = []
        self.platforms = []
        self.current_trains = []
        
class OptimizationEngine:
    def __init__(self):
        self.sections = {}
        self.trains = {}
        self.historical_data = None
        self.ml_model = None
        
    def load_historical_data(self, delay_data_path: str, station_data_path: str):
        """Load historical delay and station data for ML training"""
        self.delay_data = pd.read_csv(delay_data_path)
        self.station_data = pd.read_csv(station_data_path)
        
        # Preprocess data for ML model
        self.preprocess_historical_data()
        
    def preprocess_historical_data(self):
        """Preprocess historical data for pattern recognition"""
        # Convert date strings to datetime
        self.delay_data['date'] = pd.to_datetime(self.delay_data['date'])
        
        # Extract time features
        self.delay_data['hour'] = self.delay_data['date'].dt.hour
        self.delay_data['day_of_week'] = self.delay_data['date'].dt.dayofweek
        self.delay_data['month'] = self.delay_data['date'].dt.month
        
        # Calculate delay patterns
        self.delay_patterns = self.delay_data.groupby(['train_no', 'hour']).agg({
            'delay_min': ['mean', 'std', 'count']
        }).reset_index()
        
    def predict_delay(self, train_number: str, current_time: datetime) -> float:
        """Predict expected delay for a train based on historical patterns"""
        hour = current_time.hour
        day_of_week = current_time.weekday()
        
        # Simple pattern-based prediction
        historical_delays = self.delay_data[
            (self.delay_data['train_no'] == int(train_number)) &
            (self.delay_data['hour'] == hour)
        ]['delay_min']
        
        if len(historical_delays) > 0:
            return historical_delays.mean()
        else:
            # Fallback to overall average for this train
            train_delays = self.delay_data[
                self.delay_data['train_no'] == int(train_number)
            ]['delay_min']
            return train_delays.mean() if len(train_delays) > 0 else 5.0
            
    def calculate_train_precedence(self, trains: List[Train], section: Section) -> List[str]:
        """
        Calculate optimal train precedence using multi-criteria optimization
        Considers: priority, delay impact, passenger count, schedule adherence
        """
        train_scores = []
        
        for train in trains:
            # Multi-criteria scoring
            priority_score = train.priority.value
            delay_penalty = self.predict_delay(train.train_number, datetime.now())
            passenger_weight = min(train.passengers / 1000, 2.0)  # Normalize passenger count
            
            # Schedule adherence score
            time_diff = (train.estimated_arrival - train.scheduled_arrival).total_seconds() / 60
            schedule_penalty = abs(time_diff) / 60  # Hours
            
            # Combined score (lower is better)
            total_score = (
                priority_score * 0.4 +
                delay_penalty * 0.3 +
                schedule_penalty * 0.2 -
                passenger_weight * 0.1
            )
            
            train_scores.append((total_score, train.id))
            
        # Sort by score (ascending - lower score = higher priority)
        train_scores.sort(key=lambda x: x[0])
        return [train_id for _, train_id in train_scores]
        
    def optimize_crossings(self, section: Section, time_window: int = 60) -> Dict:
        """
        Optimize train crossings to maximize throughput
        Uses dynamic programming approach for optimal scheduling
        """
        current_time = datetime.now()
        end_time = current_time + timedelta(minutes=time_window)
        
        # Get all trains expected in this time window
        relevant_trains = [
            train for train in section.current_trains
            if train.estimated_arrival <= end_time
        ]
        
        # Calculate optimal crossing points
        crossing_schedule = {}
        
        for i, train1 in enumerate(relevant_trains):
            for j, train2 in enumerate(relevant_trains[i+1:], i+1):
                # Calculate optimal meeting point
                meeting_point = self.calculate_optimal_meeting_point(train1, train2, section)
                
                if meeting_point:
                    crossing_schedule[f"{train1.id}_{train2.id}"] = {
                        'location': meeting_point,
                        'estimated_time': self.calculate_crossing_time(train1, train2, meeting_point),
                        'delay_impact': self.calculate_delay_impact(train1, train2, meeting_point)
                    }
                    
        return crossing_schedule
        
    def calculate_optimal_meeting_point(self, train1: Train, train2: Train, section: Section) -> Optional[float]:
        """Calculate optimal meeting point for two trains"""
        # Simple physics-based calculation
        # More sophisticated algorithms can be implemented here
        
        relative_speed = train1.speed + train2.speed
        distance_between = abs(train1.current_position - train2.current_position)
        
        if relative_speed == 0:
            return None
            
        time_to_meet = distance_between / relative_speed
        meeting_point = train1.current_position + (train1.speed * time_to_meet)
        
        # Ensure meeting point is within section bounds
        if 0 <= meeting_point <= section.length:
            return meeting_point
        return None
        
    def calculate_crossing_time(self, train1: Train, train2: Train, meeting_point: float) -> datetime:
        """Calculate when trains will meet at the crossing point"""
        distance1 = abs(train1.current_position - meeting_point)
        time1 = distance1 / train1.speed if train1.speed > 0 else float('inf')
        
        return datetime.now() + timedelta(hours=time1)
        
    def calculate_delay_impact(self, train1: Train, train2: Train, meeting_point: float) -> float:
        """Calculate the delay impact of a crossing decision"""
        # Simplified delay calculation
        # In practice, this would consider signal delays, acceleration/deceleration, etc.
        
        base_delay = 2.0  # Base crossing delay in minutes
        priority_factor = (train1.priority.value + train2.priority.value) / 2
        
        return base_delay * priority_factor
        
    def simulate_scenario(self, scenario_params: Dict) -> Dict:
        """
        Run what-if simulation for different scenarios
        """
        results = {
            'throughput': 0,
            'average_delay': 0,
            'total_travel_time': 0,
            'conflicts_resolved': 0,
            'recommendations': []
        }
        
        # Simulate the scenario based on parameters
        # This is a simplified version - full implementation would be more complex
        
        trains = scenario_params.get('trains', [])
        section = scenario_params.get('section')
        
        if not trains or not section:
            return results
            
        # Calculate precedence
        precedence_order = self.calculate_train_precedence(trains, section)
        
        # Calculate crossings
        crossing_schedule = self.optimize_crossings(section)
        
        # Generate recommendations
        recommendations = []
        for i, train_id in enumerate(precedence_order):
            train = next(t for t in trains if t.id == train_id)
            recommendations.append({
                'train_id': train_id,
                'train_number': train.train_number,
                'priority_rank': i + 1,
                'action': 'proceed' if i < 3 else 'hold',
                'estimated_delay': self.predict_delay(train.train_number, datetime.now()),
                'reasoning': f"Priority rank {i+1} based on multi-criteria optimization"
            })
            
        results['recommendations'] = recommendations
        results['throughput'] = len([r for r in recommendations if r['action'] == 'proceed'])
        results['average_delay'] = np.mean([r['estimated_delay'] for r in recommendations])
        
        return results
        
    def get_performance_metrics(self, time_period: str = '24h') -> Dict:
        """Calculate KPIs for performance dashboard"""
        # Mock metrics - in practice, these would be calculated from real operational data
        return {
            'section_throughput': 85.2,  # trains per hour
            'average_delay': 12.5,  # minutes
            'on_time_performance': 78.3,  # percentage
            'track_utilization': 67.8,  # percentage
            'conflicts_resolved': 23,
            'fuel_efficiency_gain': 8.5,  # percentage
            'passenger_satisfaction': 82.1  # percentage
        }
