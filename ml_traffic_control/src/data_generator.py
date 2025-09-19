"""
Synthetic Data Generator for Train Traffic Control System
Generates realistic railway operational data for model training
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import json

class RailwayDataGenerator:
    def __init__(self, seed: int = 42):
        np.random.seed(seed)
        random.seed(seed)
        
        # Railway network configuration
        self.stations = ['Station_A', 'Station_B', 'Station_C', 'Station_D', 
                        'Station_E', 'Station_F', 'Station_G', 'Station_H']
        self.tracks_per_station = {station: random.randint(3, 6) for station in self.stations}
        self.train_types = ['Express', 'Passenger', 'Goods', 'Freight', 'Local']
        self.priority_weights = {'Express': 1.0, 'Passenger': 0.8, 'Local': 0.6, 
                               'Goods': 0.4, 'Freight': 0.3}
        
        # Add missing mappings for main dataset generation
        self.station_mapping = {station: i for i, station in enumerate(self.stations)}
        self.priority_mapping = {priority: i for i, priority in enumerate(self.train_types)}
        
        # Operational parameters
        self.base_speeds = {'Express': 120, 'Passenger': 80, 'Local': 60, 
                           'Goods': 50, 'Freight': 40}  # km/h
        self.station_distances = self._generate_network_topology()
        
    def _generate_network_topology(self) -> Dict[Tuple[str, str], float]:
        """Generate realistic distances between stations"""
        distances = {}
        for i, station1 in enumerate(self.stations):
            for j, station2 in enumerate(self.stations):
                if i != j:
                    # Generate realistic distances (10-150 km between stations)
                    distance = np.random.uniform(15, 120)
                    distances[(station1, station2)] = distance
        return distances
    
    def generate_real_time_positions(self, num_records: int = 5000) -> pd.DataFrame:
        """Generate real-time train position data"""
        data = []
        
        for _ in range(num_records):
            train_id = f"T{random.randint(1000, 9999)}"
            timestamp = datetime.now() - timedelta(
                hours=random.randint(0, 72),
                minutes=random.randint(0, 59)
            )
            
            # GPS coordinates (approximate Indian railway network)
            lat = np.random.uniform(8.0, 37.0)  # India latitude range
            lon = np.random.uniform(68.0, 97.0)  # India longitude range
            
            train_type = random.choice(self.train_types)
            base_speed = self.base_speeds[train_type]
            
            # Add realistic speed variations
            speed = max(0, np.random.normal(base_speed, base_speed * 0.2))
            
            current_station = random.choice(self.stations)
            next_station = random.choice([s for s in self.stations if s != current_station])
            
            data.append({
                'Train_ID': train_id,
                'Timestamp': timestamp,
                'GPS_Lat': lat,
                'GPS_Lon': lon,
                'Speed_KMH': round(speed, 1),
                'Direction': random.choice(['North', 'South', 'East', 'West']),
                'Current_Track': random.randint(1, self.tracks_per_station[current_station]),
                'Next_Station': next_station,
                'Distance_to_Station': np.random.uniform(0.5, 50.0),
                'Signal_Status': random.choice(['Green', 'Yellow', 'Red']),
                'Brake_Status': random.choice(['Normal', 'Applied', 'Emergency']),
                'Engine_Status': random.choice(['Normal', 'Warning', 'Critical'])
            })
        
        return pd.DataFrame(data)
    
    def generate_track_infrastructure(self) -> pd.DataFrame:
        """Generate track infrastructure data"""
        data = []
        track_id = 1
        
        for station_a in self.stations:
            for station_b in self.stations:
                if station_a != station_b:
                    distance = self.station_distances.get((station_a, station_b), 50.0)
                    
                    data.append({
                        'Track_ID': f"TRK_{track_id:04d}",
                        'Station_A': station_a,
                        'Station_B': station_b,
                        'Length_KM': round(distance, 2),
                        'Max_Speed': random.choice([80, 100, 120, 160]),
                        'Track_Type': random.choice(['Single', 'Double', 'Multiple']),
                        'Electrified': random.choice(['Y', 'N']),
                        'Grade_Percent': round(np.random.uniform(-3.0, 3.0), 2),
                        'Signal_Points': random.randint(2, 8),
                        'Switch_Points': random.randint(0, 3),
                        'Maintenance_Window': random.choice(['Night', 'Weekend', 'Monthly'])
                    })
                    track_id += 1
        
        return pd.DataFrame(data)
    
    def generate_historical_incidents(self, num_incidents: int = 1000) -> pd.DataFrame:
        """Generate historical incident data"""
        data = []
        
        incident_causes = ['Signal_Failure', 'Track_Obstruction', 'Weather', 
                          'Human_Error', 'Mechanical_Failure', 'Communication_Loss']
        severity_levels = ['Minor', 'Moderate', 'Major', 'Critical']
        
        for i in range(num_incidents):
            incident_date = datetime.now() - timedelta(days=random.randint(1, 1095))  # 3 years
            
            data.append({
                'Incident_ID': f"INC_{i+1:05d}",
                'Date': incident_date.date(),
                'Time': incident_date.time(),
                'Location': random.choice(self.stations),
                'Severity_Level': random.choice(severity_levels),
                'Trains_Involved': random.randint(1, 3),
                'Cause_Category': random.choice(incident_causes),
                'Weather_Conditions': random.choice(['Clear', 'Rain', 'Fog', 'Storm', 'Snow']),
                'Resolution_Time': random.randint(15, 480),  # minutes
                'Injuries': random.randint(0, 10),
                'Damage_Cost': random.randint(10000, 5000000)  # INR
            })
        
        return pd.DataFrame(data)
    
    def generate_weather_data(self, num_records: int = 10000) -> pd.DataFrame:
        """Generate weather and environmental data"""
        data = []
        
        for _ in range(num_records):
            timestamp = datetime.now() - timedelta(
                days=random.randint(0, 365),
                hours=random.randint(0, 23)
            )
            
            station = random.choice(self.stations)
            
            # Seasonal temperature variations
            month = timestamp.month
            if month in [12, 1, 2]:  # Winter
                temp_base = 15
            elif month in [3, 4, 5]:  # Spring
                temp_base = 25
            elif month in [6, 7, 8, 9]:  # Monsoon/Summer
                temp_base = 30
            else:  # Post-monsoon
                temp_base = 22
            
            temperature = np.random.normal(temp_base, 5)
            
            data.append({
                'Timestamp': timestamp,
                'Station': station,
                'Temperature': round(temperature, 1),
                'Humidity': random.randint(30, 95),
                'Wind_Speed': round(np.random.exponential(10), 1),
                'Precipitation': round(max(0, np.random.exponential(2)), 1),
                'Visibility': random.randint(100, 10000),  # meters
                'Weather_Type': random.choice(['Clear', 'Cloudy', 'Rain', 'Thunderstorm', 'Fog']),
                'Track_Conditions': random.choice(['Dry', 'Wet', 'Slippery']),
                'Fog_Level': random.choice(['None', 'Light', 'Moderate', 'Dense'])
            })
        
        return pd.DataFrame(data)
    
    def generate_passenger_load_data(self, num_records: int = 8000) -> pd.DataFrame:
        """Generate passenger load and demand data"""
        data = []
        
        for _ in range(num_records):
            train_id = f"T{random.randint(1000, 9999)}"
            station = random.choice(self.stations)
            
            # Peak hours effect
            hour = random.randint(0, 23)
            is_peak = hour in [7, 8, 9, 17, 18, 19, 20]
            peak_multiplier = 1.5 if is_peak else 1.0
            
            # Weekend effect
            day_of_week = random.randint(1, 7)
            weekend_multiplier = 0.7 if day_of_week in [6, 7] else 1.0
            
            base_load = random.randint(50, 300)
            boarding = int(base_load * peak_multiplier * weekend_multiplier * random.uniform(0.8, 1.2))
            alighting = int(boarding * random.uniform(0.6, 1.1))
            
            data.append({
                'Train_ID': train_id,
                'Station': station,
                'Boarding_Count': max(0, boarding),
                'Alighting_Count': max(0, alighting),
                'Occupancy_Percentage': min(100, random.randint(20, 120)),
                'Peak_Hours': is_peak,
                'Day_of_Week': day_of_week,
                'Special_Events': random.choice([None, 'Festival', 'Holiday', 'Sports']),
                'Holiday_Factor': random.uniform(0.5, 2.0)
            })
        
        return pd.DataFrame(data)
    
    def generate_signal_data(self, num_records: int = 3000) -> pd.DataFrame:
        """Generate signal and communication system data"""
        data = []
        
        for i in range(num_records):
            signal_id = f"SIG_{i+1:04d}"
            station = random.choice(self.stations)
            
            # Signal reliability decreases with age
            last_maintenance_days = random.randint(1, 365)
            reliability = max(0.5, 1.0 - (last_maintenance_days / 365) * 0.3)
            
            data.append({
                'Signal_ID': signal_id,
                'Location': station,
                'Status': random.choices(['Active', 'Maintenance', 'Failed'], 
                                       weights=[0.85, 0.10, 0.05])[0],
                'Last_Maintenance': datetime.now() - timedelta(days=last_maintenance_days),
                'Communication_Quality': round(reliability * 100, 1),
                'Response_Time': round(np.random.exponential(2), 2),  # seconds
                'Failure_History': random.randint(0, 10),
                'Backup_Systems_Available': random.choice(['Y', 'N'])
            })
        
        return pd.DataFrame(data)
    
    def generate_all_datasets(self, output_dir: str = "data/"):
        """Generate all synthetic datasets and save to files"""
        # Ensure output directory exists
        import os
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            print(f"Error creating directory {output_dir}: {e}")
            return None
        
        datasets = {
            'real_time_positions': self.generate_real_time_positions(),
            'track_infrastructure': self.generate_track_infrastructure(),
            'historical_incidents': self.generate_historical_incidents(),
            'weather_data': self.generate_weather_data(),
            'passenger_load': self.generate_passenger_load_data(),
            'signal_communication': self.generate_signal_data()
        }
        
        for name, df in datasets.items():
            try:
                # Ensure proper path separator
                filepath = os.path.join(output_dir, f"{name}.csv")
                df.to_csv(filepath, index=False)
                print(f"Generated {name}: {len(df)} records -> {filepath}")
            except Exception as e:
                print(f"Error saving {name}: {e}")
                continue
        
        return datasets
    
    def generate_main_dataset(self, output_dir: str = "data/", num_records: int = 2500):
        """Generate the main train_traffic_dataset.csv file"""
        import os
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            print(f"Error creating directory {output_dir}: {e}")
            return None
        
        print(f"Generating main train traffic dataset with {num_records} records...")
        
        data = []
        train_counter = 1000
        
        for i in range(num_records):
            train_id = f"T{train_counter + (i % 500)}"  # Reuse some train IDs
            station = random.choice(list(self.station_mapping.keys()))
            
            # Generate realistic arrival/departure times
            base_time = random.randint(0, 1440)  # 0-24 hours in minutes
            arrival_minutes = base_time
            departure_minutes = arrival_minutes + random.randint(2, 30)  # 2-30 min stop
            
            track_no = random.randint(1, self.tracks_per_station.get(station, 4))
            priority = random.choice(list(self.priority_mapping.keys()))
            
            # Generate delay based on priority and random factors
            if priority == 'Express':
                delay_prob = 0.1
                max_delay = 15
            elif priority == 'Passenger':
                delay_prob = 0.2
                max_delay = 30
            else:
                delay_prob = 0.3
                max_delay = 60
            
            delay_minutes = 0
            if random.random() < delay_prob:
                delay_minutes = random.randint(1, max_delay)
            
            # Generate collision risk based on multiple factors
            risk_factors = 0
            
            # High delay increases risk
            if delay_minutes > 20:
                risk_factors += 0.3
            elif delay_minutes > 10:
                risk_factors += 0.1
            
            # Peak hours increase risk
            hour = (arrival_minutes // 60) % 24
            if hour in [7, 8, 9, 17, 18, 19, 20]:
                risk_factors += 0.2
            
            # Track congestion (simulate)
            if track_no <= 2:  # Busy tracks
                risk_factors += 0.1
            
            # Random base risk
            risk_factors += random.uniform(0, 0.3)
            
            # More balanced collision risk distribution
            collision_risk = 1 if risk_factors > 0.4 else 0
            
            data.append({
                'Train_ID': train_id,
                'Station': station,
                'Arrival_Minutes': arrival_minutes,
                'Departure_Minutes': departure_minutes,
                'Track_No': track_no,
                'Priority': priority,
                'Delay_Minutes': delay_minutes,
                'Collision_Risk': collision_risk
            })
        
        df = pd.DataFrame(data)
        try:
            filepath = os.path.join(output_dir, "train_traffic_dataset.csv")
            df.to_csv(filepath, index=False)
            print(f"Generated main dataset: {len(df)} records -> {filepath}")
        except Exception as e:
            print(f"Error saving main dataset: {e}")
            return None
        
        return df

if __name__ == "__main__":
    generator = RailwayDataGenerator()
    datasets = generator.generate_all_datasets()
    print("\nAll synthetic datasets generated successfully!")
