"""
Training Script for Train Traffic Control Deep Learning Model
Implements training loop with monitoring, checkpointing, and evaluation
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import numpy as np
import pandas as pd
from pathlib import Path
import json
import time
from datetime import datetime
from typing import Dict, List, Tuple
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

from train_traffic_model import TrainTrafficTransformer, TrafficControlLoss, MODEL_CONFIG
from data_preprocessor import TrafficDataPreprocessor

class TrafficControlTrainer:
    """Trainer class for the traffic control model"""
    
    def __init__(self, 
                 model_config: Dict,
                 learning_rate: float = 1e-4,
                 weight_decay: float = 1e-5,
                 device: str = None,
                 gradient_accumulation_steps: int = 4,
                 warmup_steps: int = 1000):
        
        self.device = torch.device(device if device else ('cuda' if torch.cuda.is_available() else 'cpu'))
        print(f"Using device: {self.device}")
        
        # Initialize model with improved initialization
        self.model = TrainTrafficTransformer(**model_config)
        self._initialize_weights()
        self.model.to(self.device)
        
        # Enhanced loss function with focal loss
        self.criterion = TrafficControlLoss(
            collision_weight=3.0,
            delay_weight=0.5,
            track_weight=1.0,
            use_focal_loss=True,
            focal_alpha=0.25,
            focal_gamma=2.0
        )
        
        # Optimizer with modern settings
        self.optimizer = optim.AdamW(
            self.model.parameters(),
            lr=learning_rate,
            weight_decay=weight_decay,
            betas=(0.9, 0.999),
            eps=1e-8
        )
        
        # Training configuration
        self.gradient_accumulation_steps = gradient_accumulation_steps
        self.warmup_steps = warmup_steps
        self.scheduler = None
        
        # Enhanced regularization
        self.dropout_scheduler = None
        
        # Training history
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'train_collision_acc': [],
            'val_collision_acc': [],
            'train_delay_mae': [],
            'val_delay_mae': [],
            'learning_rates': []
        }
        
        # Best model tracking
        self.best_val_loss = float('inf')
        self.best_collision_acc = 0.0
        self.best_model_state = None
        self.patience_counter = 0
        
    def _initialize_weights(self):
        """Initialize model weights using Xavier/He initialization"""
        for module in self.model.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Embedding):
                nn.init.normal_(module.weight, mean=0, std=0.1)
        
    def train_epoch(self, train_loader: DataLoader) -> Dict[str, float]:
        """Enhanced training for one epoch with gradient accumulation"""
        self.model.train()
        epoch_losses = []
        collision_correct = 0
        collision_total = 0
        delay_errors = []
        
        # Initialize accumulated gradients
        self.optimizer.zero_grad()
        
        pbar = tqdm(train_loader, desc="Training")
        for batch_idx, batch in enumerate(pbar):
            # Move data to device
            sequences = batch['sequence'].to(self.device, non_blocking=True)
            targets = {k: v.to(self.device, non_blocking=True) for k, v in batch['targets'].items()}
            
            # Forward pass
            predictions = self.model(sequences)
            
            # Calculate loss
            losses = self.criterion(predictions, targets)
            total_loss = losses['total_loss'] / self.gradient_accumulation_steps
            
            # Backward pass
            total_loss.backward()
            
            # Gradient accumulation
            if (batch_idx + 1) % self.gradient_accumulation_steps == 0:
                # Gradient clipping for stability
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                
                self.optimizer.step()
                self.optimizer.zero_grad()
            
            # Metrics
            epoch_losses.append(losses['total_loss'].item())
            
            # Collision accuracy with improved threshold
            collision_pred = (predictions['collision_risk'] > 0.3).float()  # Lower threshold for better recall
            collision_true = targets['collision_risk']
            collision_correct += (collision_pred.squeeze() == collision_true).sum().item()
            collision_total += len(collision_true)
            
            # Delay MAE (denormalized)
            delay_pred = predictions['delay_prediction'].squeeze() * 60.0  # Convert back to minutes
            delay_true = targets['delay_minutes']
            delay_errors.extend(torch.abs(delay_pred - delay_true).cpu().detach().numpy())
            
            # Update progress bar
            pbar.set_postfix({
                'Loss': f"{losses['total_loss'].item():.4f}",
                'Collision_Acc': f"{collision_correct/collision_total:.3f}",
                'Delay_MAE': f"{np.mean(delay_errors):.2f}"
            })
        
        # Handle remaining gradients
        if len(train_loader) % self.gradient_accumulation_steps != 0:
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.optimizer.step()
            self.optimizer.zero_grad()
        
        return {
            'loss': np.mean(epoch_losses),
            'collision_accuracy': collision_correct / collision_total,
            'delay_mae': np.mean(delay_errors)
        }
    
    def validate_epoch(self, val_loader: DataLoader) -> Dict[str, float]:
        """Validate for one epoch"""
        self.model.eval()
        epoch_losses = []
        collision_correct = 0
        collision_total = 0
        delay_errors = []
        
        with torch.no_grad():
            pbar = tqdm(val_loader, desc="Validation")
            for batch in pbar:
                # Move data to device
                sequences = batch['sequence'].to(self.device)
                targets = {k: v.to(self.device) for k, v in batch['targets'].items()}
                
                # Forward pass
                predictions = self.model(sequences)
                
                # Calculate loss
                losses = self.criterion(predictions, targets)
                total_loss = losses['total_loss']
                
                # Metrics
                epoch_losses.append(total_loss.item())
                
                # Collision accuracy with improved threshold
                collision_pred = (predictions['collision_risk'] > 0.3).float()
                collision_true = targets['collision_risk']
                collision_correct += (collision_pred.squeeze() == collision_true).sum().item()
                collision_total += len(collision_true)
                
                # Delay MAE (denormalized)
                delay_pred = predictions['delay_prediction'].squeeze() * 60.0  # Convert back to minutes
                delay_true = targets['delay_minutes']
                delay_errors.extend(torch.abs(delay_pred - delay_true).cpu().numpy())
                
                # Update progress bar
                pbar.set_postfix({
                    'Loss': f"{total_loss.item():.4f}",
                    'Collision_Acc': f"{collision_correct/collision_total:.3f}",
                    'Delay_MAE': f"{np.mean(delay_errors):.2f}"
                })
        
        return {
            'loss': np.mean(epoch_losses),
            'collision_accuracy': collision_correct / collision_total,
            'delay_mae': np.mean(delay_errors)
        }
    
    def train(self, 
              train_loader: DataLoader,
              val_loader: DataLoader,
              epochs: int = 50,
              patience: int = 10,
              save_dir: str = "../models"):
        """Complete training loop"""
        
        # Enhanced learning rate scheduler with warmup
        total_steps = epochs * len(train_loader) // self.gradient_accumulation_steps
        
        self.scheduler = optim.lr_scheduler.OneCycleLR(
            self.optimizer,
            max_lr=5e-4,  # Optimized learning rate
            total_steps=total_steps,
            pct_start=0.15,  # 15% warmup
            anneal_strategy='cos',
            div_factor=25.0,  # Initial lr = max_lr/25
            final_div_factor=1000.0  # Final lr = max_lr/1000
        )
        
        # Create save directory
        save_path = Path(save_dir)
        save_path.mkdir(parents=True, exist_ok=True)
        
        print(f"Starting training for {epochs} epochs...")
        print(f"Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
        
        start_time = time.time()
        
        for epoch in range(epochs):
            print(f"\nEpoch {epoch+1}/{epochs}")
            print("-" * 50)
            
            # Training
            train_metrics = self.train_epoch(train_loader)
            
            # Validation
            val_metrics = self.validate_epoch(val_loader)
            
            # Update learning rate (step after each batch in gradient accumulation)
            if hasattr(self.scheduler, 'step'):
                # For OneCycleLR, step after each effective batch
                for _ in range(len(train_loader) // self.gradient_accumulation_steps):
                    self.scheduler.step()
            
            current_lr = self.optimizer.param_groups[0]['lr']
            
            # Update history
            self.history['train_loss'].append(train_metrics['loss'])
            self.history['val_loss'].append(val_metrics['loss'])
            self.history['train_collision_acc'].append(train_metrics['collision_accuracy'])
            self.history['val_collision_acc'].append(val_metrics['collision_accuracy'])
            self.history['train_delay_mae'].append(train_metrics['delay_mae'])
            self.history['val_delay_mae'].append(val_metrics['delay_mae'])
            self.history['learning_rates'].append(current_lr)
            
            # Print epoch summary
            print(f"\nEpoch {epoch+1} Summary:")
            print(f"Train Loss: {train_metrics['loss']:.4f} | Val Loss: {val_metrics['loss']:.4f}")
            print(f"Train Collision Acc: {train_metrics['collision_accuracy']:.3f} | Val Collision Acc: {val_metrics['collision_accuracy']:.3f}")
            print(f"Train Delay MAE: {train_metrics['delay_mae']:.2f} | Val Delay MAE: {val_metrics['delay_mae']:.2f}")
            print(f"Learning Rate: {current_lr:.6f}")
            
            # Enhanced model saving with multiple criteria
            improved = False
            
            # Check for improvement in validation loss
            if val_metrics['loss'] < self.best_val_loss:
                self.best_val_loss = val_metrics['loss']
                improved = True
            
            # Also check for improvement in collision accuracy
            if val_metrics['collision_accuracy'] > self.best_collision_acc:
                self.best_collision_acc = val_metrics['collision_accuracy']
                improved = True
            
            if improved:
                self.best_model_state = self.model.state_dict().copy()
                self.patience_counter = 0
                
                # Save best model
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': self.optimizer.state_dict(),
                    'scheduler_state_dict': self.scheduler.state_dict(),
                    'val_loss': val_metrics['loss'],
                    'val_collision_acc': val_metrics['collision_accuracy'],
                    'model_config': MODEL_CONFIG,
                    'history': self.history
                }, save_path / 'best_model.pth')
                
                print(f"✓ New best model saved! Val Loss: {val_metrics['loss']:.4f}, Collision Acc: {val_metrics['collision_accuracy']:.3f}")
            else:
                self.patience_counter += 1
                
            # Early stopping
            if self.patience_counter >= patience:
                print(f"\nEarly stopping triggered after {patience} epochs without improvement")
                break
            
            # Save checkpoint every 10 epochs
            if (epoch + 1) % 10 == 0:
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': self.optimizer.state_dict(),
                    'scheduler_state_dict': self.scheduler.state_dict(),
                    'history': self.history
                }, save_path / f'checkpoint_epoch_{epoch+1}.pth')
        
        # Training completed
        training_time = time.time() - start_time
        print(f"\nTraining completed in {training_time/3600:.2f} hours")
        print(f"Best validation loss: {self.best_val_loss:.4f}")
        
        # Plot training curves
        self.plot_training_curves(save_path)
    def plot_training_curves(self, save_path: Path):
        """Plot and save training curves"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Training Progress - Train Traffic Control Model', fontsize=16)
        
        # Loss curves
        axes[0, 0].plot(self.history['train_loss'], label='Train Loss', color='blue')
        axes[0, 0].plot(self.history['val_loss'], label='Validation Loss', color='red')
        axes[0, 0].set_title('Loss Curves')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # Collision accuracy
        axes[0, 1].plot(self.history['train_collision_acc'], label='Train Accuracy', color='blue')
        axes[0, 1].plot(self.history['val_collision_acc'], label='Validation Accuracy', color='red')
        axes[0, 1].set_title('Collision Risk Prediction Accuracy')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Accuracy')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Delay MAE
        axes[1, 0].plot(self.history['train_delay_mae'], label='Train MAE', color='blue')
        axes[1, 0].plot(self.history['val_delay_mae'], label='Validation MAE', color='red')
        axes[1, 0].set_title('Delay Prediction MAE')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('MAE (minutes)')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # Learning rate
        axes[1, 1].plot(self.history['learning_rates'], color='green')
        axes[1, 1].set_title('Learning Rate Schedule')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Learning Rate')
        axes[1, 1].set_yscale('log')
        axes[1, 1].grid(True)
        
        plt.tight_layout()
        plt.savefig(save_path / 'training_curves.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Training curves saved to {save_path / 'training_curves.png'}")

def main():
    """Main training function"""
    print("🚂 Train Traffic Control System - Deep Learning Training")
    print("=" * 60)
    
    # Check and generate data if needed
    data_path = Path("../data/train_traffic_dataset.csv")
    if not data_path.exists():
        print("📊 Dataset not found. Generating training data...")
        
        # Import and use data generator
        import sys
        sys.path.append('.')
        from data_generator import RailwayDataGenerator
        
        generator = RailwayDataGenerator()
        
        # Generate main dataset
        df = generator.generate_main_dataset("../data/", num_records=2500)
        
        # Also generate additional synthetic datasets
        generator.generate_all_datasets("../data/")
        
        print("✓ Training data generated successfully!")
    else:
        df = pd.read_csv(data_path)
        print(f"✓ Loaded existing dataset: {len(df)} records")
    
    # Initialize preprocessor
    preprocessor = TrafficDataPreprocessor(sequence_length=10)
    
    # Create dataloaders with optimized batch size for 32GB RAM
    print("🔄 Creating dataloaders...")
    batch_size = 128  # Increased from 32 to utilize more RAM
    train_loader, val_loader, test_loader = preprocessor.create_dataloaders(
        df, batch_size=batch_size, test_size=0.2, val_size=0.1
    )
    
    print(f"✓ Train batches: {len(train_loader)}")
    print(f"✓ Validation batches: {len(val_loader)}")
    print(f"✓ Test batches: {len(test_loader)}")
    
    # Initialize trainer with CUDA support
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"🚀 Using device: {device}")
    if device == 'cuda':
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    
    trainer = TrafficControlTrainer(
        MODEL_CONFIG, 
        learning_rate=2e-4,  # Slightly reduced for stability
        weight_decay=1e-4,   # Increased for better regularization
        device=device,
        gradient_accumulation_steps=4,
        warmup_steps=500
    )
    
    # Start training with optimized settings for 32GB RAM
    print("🚀 Starting optimized training for 32GB RAM system...")
    print(f"💾 RAM Optimizations:")
    print(f"   - Batch size: {batch_size}")
    print(f"   - Model parameters: {sum(p.numel() for p in trainer.model.parameters()):,}")
    print(f"   - Multi-worker data loading: 4 workers")
    print(f"   - Memory pinning: {'Enabled' if torch.cuda.is_available() else 'Disabled'}")
    
    history = trainer.train(
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=100,  # Increased epochs for better convergence
        patience=20,  # Increased patience for larger model
        save_dir="../models"
    )
    
    # Save preprocessor
    preprocessor.save_preprocessor("../models/preprocessor.pkl")
    print("✓ Preprocessor saved")
    
    print("\n🎉 Training completed successfully!")
    print("📁 Model artifacts saved in ../models/")

if __name__ == "__main__":
    main()
