"""
Deep Learning Train Traffic Control Model
Uses Transformer architecture for sequence modeling and risk prediction
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Tuple, Optional
import math

class PositionalEncoding(nn.Module):
    """Positional encoding for transformer model"""
    
    def __init__(self, d_model: int, max_len: int = 5000):
        super().__init__()
        
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * 
                           (-math.log(10000.0) / d_model))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0).transpose(0, 1)
        
        self.register_buffer('pe', pe)
    
    def forward(self, x):
        return x + self.pe[:x.size(0), :]

class TrainTrafficTransformer(nn.Module):
    """
    Transformer-based model for train traffic control
    Predicts collision risks and suggests optimal scheduling
    """
    
    def __init__(self, 
                 input_dim: int = 64,
                 d_model: int = 256,
                 nhead: int = 8,
                 num_layers: int = 6,
                 dim_feedforward: int = 1024,
                 dropout: float = 0.1,
                 num_stations: int = 8,
                 num_tracks: int = 5,
                 num_priorities: int = 5):
        super().__init__()
        
        self.d_model = d_model
        self.num_stations = num_stations
        self.num_tracks = num_tracks
        
        # Input embeddings
        self.station_embedding = nn.Embedding(num_stations, d_model // 4)
        self.track_embedding = nn.Embedding(num_tracks, d_model // 4)
        self.priority_embedding = nn.Embedding(num_priorities, d_model // 4)
        
        # Continuous feature projection
        self.continuous_projection = nn.Linear(input_dim - 3, d_model // 4)
        
        # Feature fusion
        self.feature_fusion = nn.Linear(d_model, d_model)
        
        # Positional encoding
        self.pos_encoder = PositionalEncoding(d_model)
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            activation='gelu',
            batch_first=True
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers)
        
        # Output heads
        self.collision_risk_head = nn.Sequential(
            nn.Linear(d_model, 512),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )
        
        self.delay_prediction_head = nn.Sequential(
            nn.Linear(d_model, 512),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(256, 1)
        )
        
        self.track_recommendation_head = nn.Sequential(
            nn.Linear(d_model, 512),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(512, num_tracks),
            nn.Softmax(dim=-1)
        )
        
        # Attention mechanism for interpretability
        self.attention_weights = None
        
    def forward(self, x: torch.Tensor, mask: Optional[torch.Tensor] = None) -> Dict[str, torch.Tensor]:
        """
        Forward pass
        
        Args:
            x: Input tensor [batch_size, seq_len, features]
            mask: Attention mask [batch_size, seq_len]
            
        Returns:
            Dictionary with predictions
        """
        batch_size, seq_len, _ = x.shape
        
        # Extract categorical and continuous features
        station_ids = x[:, :, 0].long()  # Station IDs
        track_ids = x[:, :, 1].long()    # Track IDs  
        priority_ids = x[:, :, 2].long() # Priority IDs
        continuous_features = x[:, :, 3:] # Remaining features
        
        # Embeddings
        station_emb = self.station_embedding(station_ids)
        track_emb = self.track_embedding(track_ids)
        priority_emb = self.priority_embedding(priority_ids)
        continuous_emb = self.continuous_projection(continuous_features)
        
        # Concatenate embeddings
        embedded = torch.cat([station_emb, track_emb, priority_emb, continuous_emb], dim=-1)
        
        # Feature fusion
        fused = self.feature_fusion(embedded)
        
        # Add positional encoding
        fused = fused.transpose(0, 1)  # [seq_len, batch_size, d_model]
        fused = self.pos_encoder(fused)
        fused = fused.transpose(0, 1)  # [batch_size, seq_len, d_model]
        
        # Transformer encoding
        if mask is not None:
            # Convert mask to attention mask format
            attention_mask = mask.unsqueeze(1).unsqueeze(2)
            attention_mask = attention_mask.expand(batch_size, seq_len, seq_len)
            attention_mask = attention_mask.masked_fill(attention_mask == 0, float('-inf'))
            attention_mask = attention_mask.masked_fill(attention_mask == 1, 0.0)
        else:
            attention_mask = None
            
        encoded = self.transformer_encoder(fused, mask=attention_mask)
        
        # Store attention weights for interpretability
        self.attention_weights = encoded
        
        # Global pooling for sequence-level predictions
        if mask is not None:
            # Masked average pooling
            mask_expanded = mask.unsqueeze(-1).expand_as(encoded)
            encoded_masked = encoded * mask_expanded
            pooled = encoded_masked.sum(dim=1) / mask.sum(dim=1, keepdim=True)
        else:
            pooled = encoded.mean(dim=1)
        
        # Predictions
        collision_risk = self.collision_risk_head(pooled)
        delay_prediction = self.delay_prediction_head(pooled)
        track_recommendation = self.track_recommendation_head(pooled)
        
        return {
            'collision_risk': collision_risk,
            'delay_prediction': delay_prediction,
            'track_recommendation': track_recommendation,
            'encoded_features': encoded,
            'pooled_features': pooled
        }

class FocalLoss(nn.Module):
    """Focal Loss for addressing class imbalance"""
    
    def __init__(self, alpha=1, gamma=2, reduction='mean'):
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
        self.reduction = reduction
    
    def forward(self, inputs, targets):
        bce_loss = F.binary_cross_entropy(inputs, targets, reduction='none')
        pt = torch.exp(-bce_loss)
        focal_loss = self.alpha * (1 - pt) ** self.gamma * bce_loss
        
        if self.reduction == 'mean':
            return focal_loss.mean()
        elif self.reduction == 'sum':
            return focal_loss.sum()
        else:
            return focal_loss

class TrafficControlLoss(nn.Module):
    """Enhanced multi-task loss for train traffic control with focal loss and class balancing"""
    
    def __init__(self, 
                 collision_weight: float = 3.0,
                 delay_weight: float = 0.5,
                 track_weight: float = 1.0,
                 use_focal_loss: bool = True,
                 focal_alpha: float = 0.25,
                 focal_gamma: float = 2.0):
        super().__init__()
        self.collision_weight = collision_weight
        self.delay_weight = delay_weight
        self.track_weight = track_weight
        self.use_focal_loss = use_focal_loss
        
        # Loss functions
        if use_focal_loss:
            self.collision_loss_fn = FocalLoss(alpha=focal_alpha, gamma=focal_gamma)
        else:
            # Weighted BCE for class imbalance (assuming 10% positive class)
            pos_weight = torch.tensor([9.0])  # 90/10 ratio
            self.collision_loss_fn = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
        
        self.delay_loss_fn = nn.SmoothL1Loss()  # More robust than MSE
        self.track_loss_fn = nn.CrossEntropyLoss()
    
    def forward(self, predictions: Dict[str, torch.Tensor], 
                targets: Dict[str, torch.Tensor]) -> Dict[str, torch.Tensor]:
        """
        Compute enhanced multi-task loss with class balancing
        
        Args:
            predictions: Model predictions
            targets: Ground truth targets
            
        Returns:
            Dictionary with loss components
        """
        losses = {}
        
        # Collision risk loss (binary classification with focal loss)
        if 'collision_risk' in targets:
            collision_pred = predictions['collision_risk'].squeeze()
            collision_true = targets['collision_risk'].float()
            
            if self.use_focal_loss:
                collision_loss = self.collision_loss_fn(collision_pred, collision_true)
            else:
                # Apply logits for BCEWithLogitsLoss
                collision_logits = torch.logit(collision_pred.clamp(1e-7, 1-1e-7))
                collision_loss = self.collision_loss_fn(collision_logits, collision_true)
            
            losses['collision_loss'] = collision_loss * self.collision_weight
        
        # Delay prediction loss (regression with robust loss)
        if 'delay_minutes' in targets:
            delay_pred = predictions['delay_prediction'].squeeze()
            delay_true = targets['delay_minutes'].float()
            
            # Normalize delay targets for better convergence
            delay_true_norm = torch.clamp(delay_true / 60.0, 0, 5)  # Normalize to [0, 5] hours
            delay_pred_norm = torch.clamp(delay_pred / 60.0, 0, 5)
            
            delay_loss = self.delay_loss_fn(delay_pred_norm, delay_true_norm)
            losses['delay_loss'] = delay_loss * self.delay_weight
        
        # Track recommendation loss (classification)
        if 'optimal_track' in targets:
            track_loss = self.track_loss_fn(
                predictions['track_recommendation'],
                targets['optimal_track'].long()
            )
            losses['track_loss'] = track_loss * self.track_weight
        
        # Total loss with adaptive weighting
        total_loss = sum(losses.values())
        losses['total_loss'] = total_loss
        
        return losses

class TrafficControlSystem:
    """Complete traffic control system with model and inference"""
    
    def __init__(self, model_config: Dict):
        self.model = TrainTrafficTransformer(**model_config)
        self.loss_fn = TrafficControlLoss()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        
    def predict_collision_risk(self, train_data: torch.Tensor) -> float:
        """Predict collision risk for given train data"""
        self.model.eval()
        with torch.no_grad():
            train_data = train_data.to(self.device)
            predictions = self.model(train_data)
            return predictions['collision_risk'].cpu().numpy()
    
    def recommend_track(self, train_data: torch.Tensor) -> int:
        """Recommend optimal track for train"""
        self.model.eval()
        with torch.no_grad():
            train_data = train_data.to(self.device)
            predictions = self.model(train_data)
            track_probs = predictions['track_recommendation'].cpu().numpy()
            return np.argmax(track_probs, axis=-1)
    
    def predict_delay(self, train_data: torch.Tensor) -> float:
        """Predict expected delay"""
        self.model.eval()
        with torch.no_grad():
            train_data = train_data.to(self.device)
            predictions = self.model(train_data)
            return predictions['delay_prediction'].cpu().numpy()
    
    def get_attention_visualization(self, train_data: torch.Tensor) -> np.ndarray:
        """Get attention weights for visualization"""
        self.model.eval()
        with torch.no_grad():
            train_data = train_data.to(self.device)
            _ = self.model(train_data)
            if self.model.attention_weights is not None:
                return self.model.attention_weights.cpu().numpy()
        return None

# Model configuration optimized for better convergence
MODEL_CONFIG = {
    'input_dim': 64,
    'd_model': 256,  # Reduced for better convergence
    'nhead': 8,      # Reduced for stability
    'num_layers': 4, # Reduced for faster training
    'dim_feedforward': 1024, # Reduced
    'dropout': 0.1,
    'num_stations': 8,
    'num_tracks': 6,
    'num_priorities': 5
}

if __name__ == "__main__":
    # Test model initialization
    model = TrainTrafficTransformer(**MODEL_CONFIG)
    print(f"Model initialized with {sum(p.numel() for p in model.parameters())} parameters")
    
    # Test forward pass
    batch_size, seq_len, input_dim = 4, 10, 64
    test_input = torch.randn(batch_size, seq_len, input_dim)
    
    # Set categorical features to valid ranges
    test_input[:, :, 0] = torch.randint(0, 8, (batch_size, seq_len))  # stations
    test_input[:, :, 1] = torch.randint(0, 6, (batch_size, seq_len))  # tracks
    test_input[:, :, 2] = torch.randint(0, 5, (batch_size, seq_len))  # priorities
    
    predictions = model(test_input)
    print("Model test successful!")
    print(f"Collision risk shape: {predictions['collision_risk'].shape}")
    print(f"Delay prediction shape: {predictions['delay_prediction'].shape}")
    print(f"Track recommendation shape: {predictions['track_recommendation'].shape}")
