"""
Data Preprocessing Pipeline for Train Traffic Control System
Handles feature engineering, normalization, and sequence preparation
"""

import pandas as pd
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from typing import Dict, List, Tuple, Optional
import pickle
import os
from datetime import datetime

class TrainTrafficDataset(Dataset):
    """PyTorch Dataset for train traffic data"""
    
    def __init__(self, 
                 sequences: np.ndarray, 
                 targets: Dict[str, np.ndarray],
                 sequence_length: int = 10):
        self.sequences = torch.FloatTensor(sequences)
        self.targets = {k: torch.FloatTensor(v) for k, v in targets.items()}
        self.sequence_length = sequence_length
        
    def __len__(self):
        return len(self.sequences)
    
    def __getitem__(self, idx):
        return {
            'sequence': self.sequences[idx],
            'targets': {k: v[idx] for k, v in self.targets.items()}
        }

class TrafficDataPreprocessor:
    """Comprehensive data preprocessing for train traffic control"""
    
    def __init__(self, sequence_length: int = 10):
        self.sequence_length = sequence_length
        self.scalers = {}
        self.encoders = {}
        self.feature_names = []
        self.is_fitted = False
        
        # Station and priority mappings
        self.station_mapping = {
            'Station_A': 0, 'Station_B': 1, 'Station_C': 2, 'Station_D': 3,
            'Station_E': 4, 'Station_F': 5, 'Station_G': 6, 'Station_H': 7
        }
        
        self.priority_mapping = {
            'Express': 0, 'Passenger': 1, 'Local': 2, 'Goods': 3, 'Freight': 4
        }
        
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create additional features from raw data"""
        df = df.copy()
        
        # Time-based features
        if 'Arrival_Minutes' in df.columns and 'Departure_Minutes' in df.columns:
            df['Dwell_Time'] = df['Departure_Minutes'] - df['Arrival_Minutes']
            df['Arrival_Hour'] = (df['Arrival_Minutes'] // 60) % 24
            df['Departure_Hour'] = (df['Departure_Minutes'] // 60) % 24
            
            # Peak hour indicator
            df['Is_Peak_Hour'] = ((df['Arrival_Hour'].isin([7, 8, 9, 17, 18, 19, 20])) | 
                                 (df['Departure_Hour'].isin([7, 8, 9, 17, 18, 19, 20]))).astype(int)
        
        # Track utilization features
        if 'Track_No' in df.columns:
            track_counts = df.groupby(['Station', 'Track_No']).size().reset_index(name='Track_Usage_Count')
            df = df.merge(track_counts, on=['Station', 'Track_No'], how='left')
            df['Track_Usage_Count'] = df['Track_Usage_Count'].fillna(0)
        
        # Priority-based features
        if 'Priority' in df.columns:
            priority_weights = {'Express': 1.0, 'Passenger': 0.8, 'Local': 0.6, 'Goods': 0.4, 'Freight': 0.3}
            df['Priority_Weight'] = df['Priority'].map(priority_weights).fillna(0.5)
        
        # Delay-based features
        if 'Delay_Minutes' in df.columns:
            df['Has_Delay'] = (df['Delay_Minutes'] > 0).astype(int)
            df['Delay_Category'] = pd.cut(df['Delay_Minutes'], 
                                        bins=[-1, 0, 5, 15, 30, float('inf')],
                                        labels=['No_Delay', 'Minor', 'Moderate', 'Major', 'Severe'])
        
        # Station congestion features
        station_congestion = df.groupby('Station').agg({
            'Train_ID': 'count',
            'Delay_Minutes': 'mean' if 'Delay_Minutes' in df.columns else lambda x: 0
        }).rename(columns={'Train_ID': 'Station_Traffic', 'Delay_Minutes': 'Avg_Station_Delay'})
        
        df = df.merge(station_congestion, left_on='Station', right_index=True, how='left')
        
        return df
    
    def create_sequences(self, df: pd.DataFrame) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """Create sequences for time-series modeling"""
        
        # Sort by train and time
        if 'Train_ID' in df.columns and 'Arrival_Minutes' in df.columns:
            df = df.sort_values(['Train_ID', 'Arrival_Minutes'])
        
        sequences = []
        targets = {'collision_risk': [], 'delay_minutes': [], 'optimal_track': []}
        
        # Enhanced sequence creation with data augmentation
        step_size = max(1, self.sequence_length // 4)  # Overlapping sequences for more data
        
        for i in range(0, len(df) - self.sequence_length + 1, step_size):
            sequence_data = df.iloc[i:i + self.sequence_length]
            
            # Skip sequences with too many missing values
            if sequence_data.isnull().sum().sum() > len(sequence_data) * 0.3:
                continue
            
            # Prepare features
            feature_sequence = self.prepare_features(sequence_data)
            sequences.append(feature_sequence)
            
            # Prepare targets (use last element of sequence)
            last_element = sequence_data.iloc[-1]
            
            # Enhanced target preparation with validation
            collision_risk = last_element.get('Collision_Risk', 0)
            delay_minutes = max(0, last_element.get('Delay_Minutes', 0))  # Ensure non-negative
            track_no = max(0, min(5, last_element.get('Track_No', 1) - 1))  # Clamp to valid range
            
            targets['collision_risk'].append(collision_risk)
            targets['delay_minutes'].append(delay_minutes)
            targets['optimal_track'].append(track_no)
        
        return np.array(sequences), {k: np.array(v) for k, v in targets.items()}
    
    def prepare_features(self, sequence_df: pd.DataFrame) -> np.ndarray:
        """Prepare feature matrix for a sequence"""
        features = []
        
        for _, row in sequence_df.iterrows():
            row_features = []
            
            # Categorical features (will be embedded)
            row_features.append(self.station_mapping.get(row.get('Station', 'Station_A'), 0))
            row_features.append(row.get('Track_No', 1) - 1)  # 0-indexed
            row_features.append(self.priority_mapping.get(row.get('Priority', 'Passenger'), 1))
            
            # Enhanced feature scaling with different strategies
            if self.is_fitted:
                # Time features
                time_features = [
                    row.get('Arrival_Minutes', 0),
                    row.get('Departure_Minutes', 0),
                    row.get('Dwell_Time', 0)
                ]
                time_scaled = self.scalers['time'].transform([time_features])[0]
                row_features.extend(time_scaled)
                
                # Count features
                count_features = [
                    row.get('Track_Usage_Count', 0),
                    row.get('Station_Traffic', 0)
                ]
                count_scaled = self.scalers['count'].transform([count_features])[0]
                row_features.extend(count_scaled)
                
                # Delay features
                delay_features = [
                    row.get('Avg_Station_Delay', 0),
                    row.get('Delay_Minutes', 0)
                ]
                delay_scaled = self.scalers['delay'].transform([delay_features])[0]
                row_features.extend(delay_scaled)
                
                # Other features
                other_features = [
                    row.get('Arrival_Hour', 0),
                    row.get('Departure_Hour', 0),
                    row.get('Priority_Weight', 0.5)
                ]
                other_scaled = self.scalers['other'].transform([other_features])[0]
                row_features.extend(other_scaled)
            else:
                # Fallback to raw features if not fitted
                raw_features = [
                    row.get('Arrival_Minutes', 0),
                    row.get('Departure_Minutes', 0),
                    row.get('Dwell_Time', 0),
                    row.get('Track_Usage_Count', 0),
                    row.get('Station_Traffic', 0),
                    row.get('Avg_Station_Delay', 0),
                    row.get('Delay_Minutes', 0),
                    row.get('Arrival_Hour', 0),
                    row.get('Departure_Hour', 0),
                    row.get('Priority_Weight', 0.5)
                ]
                row_features.extend(raw_features)
            
            # Add additional non-scaled features
            row_features.extend([
                row.get('Is_Peak_Hour', 0),
                row.get('Has_Delay', 0)
            ])
            
            # Enhanced feature engineering - add interaction terms
            if len(row_features) >= 13:  # Ensure we have enough features
                # Add interaction features for better model performance
                station_id = row_features[0]
                track_id = row_features[1]
                priority_id = row_features[2]
                
                # Station-track interaction
                row_features.append(station_id * track_id)
                # Priority-delay interaction (if delay features exist)
                if len(row_features) > 10:
                    row_features.append(priority_id * (row_features[9] if len(row_features) > 9 else 0))
            
            # Pad to ensure consistent feature dimension
            target_dim = 64
            while len(row_features) < target_dim:
                row_features.append(0.0)
            
            features.append(row_features[:target_dim])  # Truncate if too long
        
        return np.array(features)
    
    def fit_scalers(self, df: pd.DataFrame):
        """Fit enhanced scalers on training data with robust normalization"""
        
        # Prepare continuous features for scaling with different strategies
        time_features = ['Arrival_Minutes', 'Departure_Minutes', 'Dwell_Time']
        count_features = ['Track_Usage_Count', 'Station_Traffic']
        delay_features = ['Avg_Station_Delay', 'Delay_Minutes']
        other_features = ['Arrival_Hour', 'Departure_Hour', 'Priority_Weight']
        
        # Time-based features (use MinMax for bounded ranges)
        time_data = []
        for _, row in df.iterrows():
            time_row = [
                row.get('Arrival_Minutes', 0),
                row.get('Departure_Minutes', 0),
                row.get('Dwell_Time', 0)
            ]
            time_data.append(time_row)
        
        self.scalers['time'] = MinMaxScaler()
        self.scalers['time'].fit(time_data)
        
        # Count-based features (use RobustScaler for outlier resistance)
        count_data = []
        for _, row in df.iterrows():
            count_row = [
                row.get('Track_Usage_Count', 0),
                row.get('Station_Traffic', 0)
            ]
            count_data.append(count_row)
        
        self.scalers['count'] = RobustScaler()
        self.scalers['count'].fit(count_data)
        
        # Delay features (use RobustScaler due to potential outliers)
        delay_data = []
        for _, row in df.iterrows():
            delay_row = [
                row.get('Avg_Station_Delay', 0),
                row.get('Delay_Minutes', 0)
            ]
            delay_data.append(delay_row)
        
        self.scalers['delay'] = RobustScaler()
        self.scalers['delay'].fit(delay_data)
        
        # Other features (standard scaling)
        other_data = []
        for _, row in df.iterrows():
            other_row = [
                row.get('Arrival_Hour', 0),
                row.get('Departure_Hour', 0),
                row.get('Priority_Weight', 0.5)
            ]
            other_data.append(other_row)
        
        self.scalers['other'] = StandardScaler()
        self.scalers['other'].fit(other_data)
        
        self.is_fitted = True
    
    def process_data(self, df: pd.DataFrame, fit_scalers: bool = False) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """Complete data processing pipeline"""
        
        # Feature engineering
        df_processed = self.engineer_features(df)
        
        # Fit scalers if needed
        if fit_scalers:
            self.fit_scalers(df_processed)
        
        # Create sequences
        sequences, targets = self.create_sequences(df_processed)
        
        return sequences, targets
    
    def create_dataloaders(self, 
                          df: pd.DataFrame, 
                          batch_size: int = 32,
                          test_size: float = 0.2,
                          val_size: float = 0.1) -> Tuple[DataLoader, DataLoader, DataLoader]:
        """Create train, validation, and test dataloaders"""
        
        # Process data
        sequences, targets = self.process_data(df, fit_scalers=True)
        
        # Manual data splitting to avoid sklearn issues
        n_samples = len(sequences)
        print(f"Total samples: {n_samples}")
        print(f"Target shapes: {[(k, len(v)) for k, v in targets.items()]}")
        
        # Enhanced data splitting with stratification for collision risk
        collision_risks = targets['collision_risk']
        
        # Calculate split indices with stratification
        test_split = int(n_samples * test_size)
        val_split = int(n_samples * val_size)
        train_split = n_samples - test_split - val_split
        
        # Create stratified splits based on collision risk
        np.random.seed(42)
        
        # Separate positive and negative collision samples
        positive_indices = np.where(np.array(collision_risks) > 0.5)[0]
        negative_indices = np.where(np.array(collision_risks) <= 0.5)[0]
        
        # Shuffle each group
        np.random.shuffle(positive_indices)
        np.random.shuffle(negative_indices)
        
        # Calculate splits for each group
        pos_test = int(len(positive_indices) * test_size)
        pos_val = int(len(positive_indices) * val_size)
        neg_test = int(len(negative_indices) * test_size)
        neg_val = int(len(negative_indices) * val_size)
        
        # Create stratified indices
        train_idx = np.concatenate([
            positive_indices[pos_test + pos_val:],
            negative_indices[neg_test + neg_val:]
        ])
        val_idx = np.concatenate([
            positive_indices[pos_test:pos_test + pos_val],
            negative_indices[neg_test:neg_test + neg_val]
        ])
        test_idx = np.concatenate([
            positive_indices[:pos_test],
            negative_indices[:neg_test]
        ])
        
        # Shuffle final indices
        np.random.shuffle(train_idx)
        np.random.shuffle(val_idx)
        np.random.shuffle(test_idx)
        
        # Print enhanced split information
        train_pos = np.sum(np.array(collision_risks)[train_idx] > 0.5)
        val_pos = np.sum(np.array(collision_risks)[val_idx] > 0.5)
        test_pos = np.sum(np.array(collision_risks)[test_idx] > 0.5)
        
        print(f"Train samples: {len(train_idx)} (Collision: {train_pos}/{len(train_idx)} = {train_pos/len(train_idx):.2%})")
        print(f"Val samples: {len(val_idx)} (Collision: {val_pos}/{len(val_idx)} = {val_pos/len(val_idx):.2%})")
        print(f"Test samples: {len(test_idx)} (Collision: {test_pos}/{len(test_idx)} = {test_pos/len(test_idx):.2%})")
        
        # Use indices to split data consistently
        train_sequences = sequences[train_idx]
        val_sequences = sequences[val_idx]
        test_sequences = sequences[test_idx]
        
        train_targets = {k: v[train_idx] for k, v in targets.items()}
        val_targets = {k: v[val_idx] for k, v in targets.items()}
        test_targets = {k: v[test_idx] for k, v in targets.items()}
        
        # Create datasets
        train_dataset = TrainTrafficDataset(train_sequences, train_targets, self.sequence_length)
        val_dataset = TrainTrafficDataset(val_sequences, val_targets, self.sequence_length)
        test_dataset = TrainTrafficDataset(test_sequences, test_targets, self.sequence_length)
        
        # Enhanced dataloaders with better memory management
        num_workers = 6  # Increased for 32GB RAM system
        pin_memory = torch.cuda.is_available()
        
        train_loader = DataLoader(
            train_dataset, 
            batch_size=batch_size, 
            shuffle=True, 
            num_workers=num_workers, 
            pin_memory=pin_memory,
            persistent_workers=True, 
            prefetch_factor=3,  # Increased prefetch
            drop_last=True  # Ensure consistent batch sizes
        )
        
        val_loader = DataLoader(
            val_dataset, 
            batch_size=batch_size, 
            shuffle=False, 
            num_workers=num_workers, 
            pin_memory=pin_memory,
            persistent_workers=True, 
            prefetch_factor=2
        )
        
        test_loader = DataLoader(
            test_dataset, 
            batch_size=batch_size, 
            shuffle=False, 
            num_workers=num_workers, 
            pin_memory=pin_memory,
            persistent_workers=True, 
            prefetch_factor=2
        )
        
        return train_loader, val_loader, test_loader
    
    def save_preprocessor(self, filepath: str):
        """Save preprocessor state"""
        state = {
            'scalers': self.scalers,
            'encoders': self.encoders,
            'feature_names': self.feature_names,
            'sequence_length': self.sequence_length,
            'station_mapping': self.station_mapping,
            'priority_mapping': self.priority_mapping,
            'is_fitted': self.is_fitted
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(state, f)
    
    def load_preprocessor(self, filepath: str):
        """Load preprocessor state"""
        with open(filepath, 'rb') as f:
            state = pickle.load(f)
        
        self.scalers = state['scalers']
        self.encoders = state['encoders']
        self.feature_names = state['feature_names']
        self.sequence_length = state['sequence_length']
        self.station_mapping = state['station_mapping']
        self.priority_mapping = state['priority_mapping']
        self.is_fitted = state['is_fitted']

if __name__ == "__main__":
    # Test preprocessing pipeline
    print("Testing data preprocessing pipeline...")
    
    # Load sample data
    if os.path.exists('../data/train_traffic_dataset.csv'):
        df = pd.read_csv('../data/train_traffic_dataset.csv')
        print(f"Loaded dataset with {len(df)} records")
        
        # Initialize preprocessor
        preprocessor = TrafficDataPreprocessor(sequence_length=10)
        
        # Create dataloaders
        train_loader, val_loader, test_loader = preprocessor.create_dataloaders(df, batch_size=16)
        
        print(f"Created dataloaders:")
        print(f"  Train: {len(train_loader)} batches")
        print(f"  Validation: {len(val_loader)} batches")
        print(f"  Test: {len(test_loader)} batches")
        
        # Test a batch
        for batch in train_loader:
            print(f"Batch sequence shape: {batch['sequence'].shape}")
            print(f"Batch targets keys: {batch['targets'].keys()}")
            break
            
        print("Preprocessing pipeline test successful!")
    else:
        print("Dataset not found. Please run data generation first.")
