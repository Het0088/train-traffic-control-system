import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os
from pathlib import Path

# Create data directory
os.makedirs('data', exist_ok=True)
np.random.seed(42)
random.seed(42)

print("🚂 Generating Enhanced AI Training Dataset for Train Traffic Control")
print("=" * 70)

# Enhanced data generation with more realistic patterns
stations = ['Delhi', 'Mumbai', 'Kolkata', 'Chennai', 'Bangalore', 'Hyderabad', 'Pune', 'Ahmedabad']
train_types = ['Express', 'Superfast', 'Local', 'Freight', 'Passenger']
priorities = [1, 2, 3, 4, 5]  # 1=Highest priority

# Load existing data if available
existing_data_path = Path('../data')
if existing_data_path.exists():
    print(f"📁 Loading existing data from {existing_data_path}")
    try:
        existing_files = list(existing_data_path.glob('*.csv'))
        for file in existing_files:
            print(f"   ✓ Found: {file.name}")
    except Exception as e:
        print(f"   ⚠️ Could not access existing data: {e}")

# Generate comprehensive train traffic dataset
print("\n🎲 Generating comprehensive train traffic dataset...")
traffic_data = []

for i in range(10000):  # Increased dataset size for better training
    timestamp = datetime.now() - timedelta(hours=random.randint(0, 168))  # Week of data
    
    # Station and track information
    station_id = random.randint(0, len(stations)-1)
    track_id = random.randint(0, 5)
    priority_id = random.randint(0, len(priorities)-1)
    
    # Train characteristics
    train_id = f"T{random.randint(10000, 99999)}"
    train_type = random.choice(train_types)
    
    # Speed and position (realistic patterns)
    base_speed = {'Express': 110, 'Superfast': 130, 'Local': 60, 'Freight': 80, 'Passenger': 70}[train_type]
    current_speed = max(0, np.random.normal(base_speed, 15))
    
    # Distance and timing
    distance_to_station = np.random.exponential(10)  # km
    scheduled_arrival = timestamp + timedelta(minutes=distance_to_station/current_speed*60 + np.random.normal(0, 10))
    
    # Weather and environmental factors
    weather_impact = np.random.choice([0, 1, 2], p=[0.7, 0.2, 0.1])  # 0=none, 1=minor, 2=major
    visibility = random.randint(100, 10000) if weather_impact < 2 else random.randint(50, 500)
    
    # Track and signal status
    signal_status = np.random.choice([0, 1, 2], p=[0.8, 0.15, 0.05])  # 0=green, 1=yellow, 2=red
    track_occupancy = random.uniform(0, 1)
    
    # Passenger load (affects priority)
    passenger_count = random.randint(50, 1200) if train_type != 'Freight' else 0
    
    # Calculate collision risk based on multiple factors
    risk_factors = [
        signal_status * 0.3,
        (track_occupancy > 0.8) * 0.2,
        weather_impact * 0.15,
        (current_speed > base_speed * 1.2) * 0.1,
        (distance_to_station < 2) * 0.25
    ]
    collision_risk = min(1.0, sum(risk_factors) + np.random.normal(0, 0.1))
    
    # Delay calculation (minutes)
    delay_factors = weather_impact * 5 + signal_status * 3 + (track_occupancy > 0.7) * 8
    delay_minutes = max(0, delay_factors + np.random.normal(0, 5))
    
    # Optimal track recommendation
    track_scores = np.random.rand(6)
    track_scores[track_id] *= (1 - collision_risk)  # Current track gets penalty if risky
    optimal_track = np.argmax(track_scores)
    
    traffic_data.append({
        # Core identifiers
        'train_id': train_id,
        'timestamp': timestamp,
        'station_id': station_id,
        'track_id': track_id,
        'priority_id': priority_id,
        
        # Train characteristics
        'train_type': train_type,
        'current_speed': round(current_speed, 1),
        'passenger_count': passenger_count,
        'distance_to_station': round(distance_to_station, 2),
        
        # Environmental factors
        'weather_impact': weather_impact,
        'visibility': visibility,
        'temperature': np.random.normal(25, 10),
        'humidity': random.randint(30, 90),
        
        # Infrastructure status
        'signal_status': signal_status,
        'track_occupancy': round(track_occupancy, 3),
        'section_capacity': random.uniform(0.3, 0.9),
        
        # Timing information
        'hour_of_day': timestamp.hour,
        'day_of_week': timestamp.weekday(),
        'scheduled_arrival': scheduled_arrival,
        
        # Target variables for ML
        'collision_risk': round(max(0, min(1, collision_risk)), 3),
        'delay_minutes': round(delay_minutes, 1),
        'optimal_track': optimal_track,
        
        # Additional features for enhanced predictions
        'acceleration': np.random.normal(0, 2),
        'brake_pressure': random.uniform(0, 100),
        'engine_load': random.uniform(20, 95),
        'fuel_efficiency': np.random.normal(15, 3),
        
        # Network congestion factors
        'network_congestion': random.uniform(0, 1),
        'priority_conflicts': random.randint(0, 5),
        'maintenance_windows': random.randint(0, 3)
    })

df_traffic = pd.DataFrame(traffic_data)
df_traffic.to_csv('data/train_traffic_dataset.csv', index=False)
print(f"✅ Generated train_traffic_dataset.csv: {len(df_traffic):,} records")

# Generate additional supporting datasets
print("\n📊 Generating supporting datasets...")

# Historical incidents dataset
incidents = []
for i in range(1000):
    incidents.append({
        'incident_id': f"INC{i+1:04d}",
        'timestamp': datetime.now() - timedelta(days=random.randint(0, 365)),
        'station_id': random.randint(0, len(stations)-1),
        'incident_type': random.choice(['Signal_Failure', 'Track_Obstruction', 'Weather_Delay', 'Technical_Fault']),
        'severity': random.choice(['Low', 'Medium', 'High', 'Critical']),
        'resolution_time': random.randint(10, 240),  # minutes
        'trains_affected': random.randint(1, 15),
        'total_delay': random.randint(5, 180)  # minutes
    })

df_incidents = pd.DataFrame(incidents)
df_incidents.to_csv('data/historical_incidents.csv', index=False)
print(f"✅ Generated historical_incidents.csv: {len(df_incidents):,} records")

# Track infrastructure dataset
infrastructure = []
for station_idx, station in enumerate(stations):
    for track in range(6):
        infrastructure.append({
            'station_id': station_idx,
            'station_name': station,
            'track_id': track,
            'track_length': round(np.random.uniform(800, 1500), 1),  # meters
            'max_speed': random.choice([80, 100, 120, 160]),
            'electrification': random.choice(['AC', 'DC', 'Non-electrified']),
            'signaling_system': random.choice(['Automatic', 'Semi-automatic', 'Manual']),
            'capacity_rating': random.randint(15, 25),  # trains per hour
            'maintenance_score': random.uniform(0.6, 1.0),
            'safety_rating': random.choice(['A', 'B', 'C'])
        })

df_infrastructure = pd.DataFrame(infrastructure)
df_infrastructure.to_csv('data/track_infrastructure.csv', index=False)
print(f"✅ Generated track_infrastructure.csv: {len(df_infrastructure):,} records")

# Print dataset statistics
print("\n📈 Dataset Statistics:")
print(f"   • Total training samples: {len(df_traffic):,}")
print(f"   • Collision risk distribution: {df_traffic['collision_risk'].describe()}")
print(f"   • Average delay: {df_traffic['delay_minutes'].mean():.1f} minutes")
print(f"   • High-risk samples (risk > 0.7): {(df_traffic['collision_risk'] > 0.7).sum():,} ({(df_traffic['collision_risk'] > 0.7).mean()*100:.1f}%)")
print(f"   • Peak hours coverage: {df_traffic['hour_of_day'].value_counts().head(3).to_dict()}")

print("\n🎯 Enhanced AI Training Dataset Generated Successfully!")
print("   Ready for deep learning model training with:")
print("   ✓ Multi-modal features (temporal, spatial, environmental)")
print("   ✓ Realistic collision risk patterns")
print("   ✓ Comprehensive delay prediction targets")
print("   ✓ Track optimization recommendations")
print("   ✓ Historical incident patterns")
print("   ✓ Infrastructure constraints")
