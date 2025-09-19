"""
Complete System Runner for Train Traffic Control
Orchestrates data generation, training, and inference
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
import yaml
import pandas as pd

def run_command(command, cwd=None):
    """Run shell command and return result"""
    try:
        result = subprocess.run(command, shell=True, cwd=cwd, 
                              capture_output=True, text=True, check=True)
        print(f"✓ {command}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {command}")
        print(f"Error: {e.stderr}")
        return None

def setup_environment():
    """Setup the environment and install dependencies"""
    print("🔧 Setting up environment...")
    
    # Create necessary directories
    dirs = ['data', 'models', 'logs', 'notebooks']
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"✓ Created directory: {dir_name}")
    
    # Install dependencies (optional - user can do manually)
    print("📦 Dependencies listed in requirements.txt")
    print("   Run: pip install -r requirements.txt")

def generate_data():
    """Generate synthetic training data"""
    print("🎲 Generating synthetic datasets...")
    
    result = run_command("python quick_data_gen.py")
    if result is not None:
        print("✓ Synthetic data generated successfully")
        return True
    return False

def train_model():
    """Train the deep learning model"""
    print("🧠 Training deep learning model...")
    
    # Check if data exists
    if not Path("data/train_traffic_dataset.csv").exists():
        print("❌ Training data not found. Generating data first...")
        if not generate_data():
            return False
    
    result = run_command("python src/trainer.py")
    if result is not None:
        print("✓ Model training completed")
        return True
    return False

def start_inference_server():
    """Start the inference API server"""
    print("🚀 Starting inference server...")
    
    # Check if model exists
    if not Path("models/best_model.pth").exists():
        print("❌ Trained model not found. Training model first...")
        if not train_model():
            return False
    
    print("🌐 Starting API server at http://localhost:8000")
    print("📚 API docs available at http://localhost:8000/docs")
    
    # Start server (this will run indefinitely)
    run_command("python src/inference_system.py")

def test_system():
    """Test the complete system"""
    print("🧪 Testing system components...")
    
    # Test model architecture
    print("Testing model architecture...")
    result = run_command("python src/train_traffic_model.py")
    if result is None:
        return False
    
    # Test data preprocessing
    print("Testing data preprocessing...")
    result = run_command("python src/data_preprocessor.py")
    if result is None:
        return False
    
    print("✓ All system tests passed!")
    return True

def main():
    parser = argparse.ArgumentParser(description="Train Traffic Control System")
    parser.add_argument("--mode", choices=["setup", "data", "train", "serve", "test", "all"], 
                       default="all", help="Operation mode")
    
    args = parser.parse_args()
    
    print("🚂 Train Traffic Control System (2025)")
    print("=" * 50)
    
    if args.mode in ["setup", "all"]:
        setup_environment()
    
    if args.mode in ["data", "all"]:
        generate_data()
    
    if args.mode in ["train", "all"]:
        train_model()
    
    if args.mode in ["test", "all"]:
        test_system()
    
    if args.mode == "serve":
        start_inference_server()
    
    if args.mode == "all":
        print("\n🎉 System setup complete!")
        print("Next steps:")
        print("1. Run: python run_system.py --mode serve")
        print("2. Open: http://localhost:8000/docs")
        print("3. Test the API endpoints")

if __name__ == "__main__":
    main()
