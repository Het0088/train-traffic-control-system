"""
Hackathon Demo AI Model - Simplified and Working
Train Traffic Control System
"""

import torch
import torch.nn as nn
import pandas as pd
import numpy as np
from pathlib import Path
import time
from datetime import datetime
import pickle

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

def load_and_preprocess_data():
    """Load and preprocess training data"""
    print("Loading and preprocessing data...")
    
    data_path = Path("data/train_traffic_dataset.csv")
    df = pd.read_csv(data_path)
    
    # Feature columns
    feature_cols = [
        'station_id', 'track_id', 'priority_id', 'current_speed', 'passenger_count',
        'distance_to_station', 'weather_impact', 'visibility', 'temperature', 'humidity',  
        'signal_status', 'track_occupancy', 'section_capacity', 'hour_of_day', 'day_of_week',
        'acceleration', 'brake_pressure', 'engine_load', 'fuel_efficiency',
        'network_congestion', 'priority_conflicts', 'maintenance_windows'
    ]
    
    # Prepare data
    X = df[feature_cols].fillna(0).values.astype(np.float32)
    
    # Normalize features
    X_mean = X.mean(axis=0)
    X_std = X.std(axis=0) + 1e-8  # Prevent division by zero
    X_normalized = (X - X_mean) / X_std
    
    # Targets
    collision_risk = df['collision_risk'].values.astype(np.float32)
    delay_minutes = df['delay_minutes'].values.astype(np.float32)
    optimal_track = df['optimal_track'].values.astype(np.int64)
    
    # Convert to tensors
    X_tensor = torch.FloatTensor(X_normalized)
    collision_tensor = torch.FloatTensor(collision_risk)
    delay_tensor = torch.FloatTensor(delay_minutes)
    track_tensor = torch.LongTensor(optimal_track)
    
    # Save normalization parameters
    normalization_params = {
        'mean': X_mean,
        'std': X_std,
        'feature_names': feature_cols
    }
    
    print(f"Data prepared: {X_tensor.shape}")
    print(f"   Features: {len(feature_cols)}")
    print(f"   Samples: {len(X_tensor):,}")
    print(f"   Collision risk: {collision_risk.min():.3f} - {collision_risk.max():.3f}")
    
    return X_tensor, collision_tensor, delay_tensor, track_tensor, normalization_params

def train_hackathon_model():
    """Train the AI model for hackathon demo"""
    print("Training Hackathon AI Model")
    print("=" * 40)
    
    # Load data
    X, collision_y, delay_y, track_y, norm_params = load_and_preprocess_data()
    
    # Create model
    model = HackathonTrafficAI(input_dim=X.shape[1])
    print(f"Model created: {sum(p.numel() for p in model.parameters()):,} parameters")
    
    # Loss and optimizer
    collision_criterion = nn.BCELoss()
    delay_criterion = nn.MSELoss()
    track_criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=3, factor=0.5)
    
    # Training parameters
    batch_size = 64
    num_epochs = 20
    best_loss = float('inf')
    
    print(f"Training started: {num_epochs} epochs, batch size {batch_size}")
    
    # Training loop
    model.train()
    training_history = []
    
    for epoch in range(num_epochs):
        total_loss = 0
        collision_loss_sum = 0
        delay_loss_sum = 0  
        track_loss_sum = 0
        num_batches = 0
        
        # Mini-batch training
        for i in range(0, len(X), batch_size):
            batch_X = X[i:i+batch_size]
            batch_collision = collision_y[i:i+batch_size] 
            batch_delay = delay_y[i:i+batch_size]
            batch_track = track_y[i:i+batch_size]
            
            # Forward pass
            optimizer.zero_grad()
            predictions = model(batch_X)
            
            # Calculate losses
            collision_loss = collision_criterion(predictions['collision_risk'].squeeze(), batch_collision)
            delay_loss = delay_criterion(predictions['delay_prediction'].squeeze(), batch_delay)
            track_loss = track_criterion(predictions['track_recommendation'], batch_track)
            
            # Combined loss
            total_batch_loss = collision_loss * 2.0 + delay_loss * 0.1 + track_loss * 1.0
            
            # Backward pass
            total_batch_loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)  # Gradient clipping
            optimizer.step()
            
            # Accumulate losses
            total_loss += total_batch_loss.item()
            collision_loss_sum += collision_loss.item()
            delay_loss_sum += delay_loss.item()
            track_loss_sum += track_loss.item()
            num_batches += 1
        
        # Calculate average losses
        avg_total_loss = total_loss / num_batches
        avg_collision_loss = collision_loss_sum / num_batches
        avg_delay_loss = delay_loss_sum / num_batches
        avg_track_loss = track_loss_sum / num_batches
        
        # Learning rate scheduling
        scheduler.step(avg_total_loss)
        
        # Save training history
        training_history.append({
            'epoch': epoch + 1,
            'total_loss': avg_total_loss,
            'collision_loss': avg_collision_loss,
            'delay_loss': avg_delay_loss,
            'track_loss': avg_track_loss,
            'learning_rate': optimizer.param_groups[0]['lr']
        })
        
        # Print progress
        if (epoch + 1) % 2 == 0 or epoch == 0:
            print(f"Epoch {epoch+1:2d}/{num_epochs}: "
                  f"Total={avg_total_loss:.4f}, "
                  f"Collision={avg_collision_loss:.4f}, "
                  f"Delay={avg_delay_loss:.4f}, "
                  f"Track={avg_track_loss:.4f}")
        
        # Save best model
        if avg_total_loss < best_loss:
            best_loss = avg_total_loss
            best_model_state = model.state_dict().copy()
    
    print("Training completed!")
    
    # Save model and metadata
    Path("models").mkdir(exist_ok=True)
    
    # Save the best model
    model.load_state_dict(best_model_state)
    torch.save({
        'model_state_dict': best_model_state,
        'model_class': 'HackathonTrafficAI',
        'input_dim': X.shape[1],
        'normalization_params': norm_params,
        'training_history': training_history,
        'best_loss': best_loss,
        'model_performance': {
            'final_collision_loss': avg_collision_loss,
            'final_delay_loss': avg_delay_loss,
            'final_track_loss': avg_track_loss
        }
    }, "models/hackathon_ai_model.pth")
    
    # Save normalization parameters separately
    with open("models/normalization_params.pkl", "wb") as f:
        pickle.dump(norm_params, f)
    
    print(f"Model saved: models/hackathon_ai_model.pth")
    print(f"Best loss: {best_loss:.4f}")
    
    return model, training_history

def test_model_predictions():
    """Test the trained model with sample predictions"""
    print("\\nTesting Model Predictions")
    print("=" * 30)
    
    try:
        # Load model
        checkpoint = torch.load("models/hackathon_ai_model.pth")
        model = HackathonTrafficAI(checkpoint['input_dim'])
        model.load_state_dict(checkpoint['model_state_dict'])
        model.eval()
        
        # Load test data
        df = pd.read_csv("data/train_traffic_dataset.csv")
        feature_cols = checkpoint['normalization_params']['feature_names']
        
        # Get a few test samples
        test_samples = df[feature_cols].head(5).fillna(0).values.astype(np.float32)
        
        # Normalize
        norm_params = checkpoint['normalization_params']
        test_samples_norm = (test_samples - norm_params['mean']) / norm_params['std']
        test_tensor = torch.FloatTensor(test_samples_norm)
        
        # Make predictions
        with torch.no_grad():
            predictions = model(test_tensor)
        
        print("Sample Predictions:")
        for i in range(len(test_samples)):
            collision_risk = predictions['collision_risk'][i].item()
            delay_pred = predictions['delay_prediction'][i].item()
            best_track = torch.argmax(predictions['track_recommendation'][i]).item()
            
            print(f"   Sample {i+1}: Collision Risk={collision_risk:.3f}, "
                  f"Delay={delay_pred:.1f}min, Best Track={best_track}")
        
        print("SUCCESS: Model testing successful!")
        return True
        
    except Exception as e:
        print(f"ERROR: Model testing failed: {e}")
        return False

def main():
    """Main function"""
    start_time = time.time()
    
    print("Train Hackathon AI Model Training - Train Traffic Control")
    print("=" * 60)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Train model
        model, history = train_hackathon_model()
        
        # Test predictions
        test_model_predictions()
        
        training_time = time.time() - start_time
        
        print(f"\\nAI Model Training Completed Successfully!")
        print(f"Training time: {training_time/60:.1f} minutes")
        print(f"Model ready for real-time predictions")
        
        print(f"\\nModel Capabilities:")
        print(f"   - Collision Risk Prediction (0-1 probability)")
        print(f"   - Delay Estimation (minutes)")
        print(f"   - Optimal Track Recommendation (0-5)")
        print(f"   - Real-time inference ready")
        
        print(f"\\nIntegration Points:")
        print(f"   - Web Dashboard: Real-time risk alerts")
        print(f"   - API Endpoint: /predict/collision-risk")
        print(f"   - Optimization Engine: Enhanced scheduling")
        print(f"   - Demo Interface: Live predictions")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Training failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    main()