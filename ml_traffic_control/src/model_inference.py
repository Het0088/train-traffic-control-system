"""
Model Inference Script for Train Traffic Control System
Loads the trained model and provides easy-to-use prediction interface
"""

import torch
import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

from train_traffic_model import TrainTrafficTransformer, MODEL_CONFIG
from data_preprocessor import TrafficDataPreprocessor

class TrainTrafficPredictor:
    """Easy-to-use interface for train traffic predictions"""
    
    def __init__(self, model_path: str = "../models/best_model.pth", 
                 preprocessor_path: str = "../models/enhanced_preprocessor.pkl"):
        """
        Initialize the predictor with trained model and preprocessor
        
        Args:
            model_path: Path to the trained model checkpoint
            preprocessor_path: Path to the saved preprocessor
        """
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"🚀 Loading model on device: {self.device}")
        
        # Load model
        self.model = self._load_model(model_path)
        
        # Load preprocessor
        self.preprocessor = self._load_preprocessor(preprocessor_path)
        
        # Station and priority mappings for easy reference
        self.stations = ['Station_A', 'Station_B', 'Station_C', 'Station_D', 
                        'Station_E', 'Station_F', 'Station_G', 'Station_H']
        self.priorities = ['Express', 'Passenger', 'Local', 'Goods', 'Freight']
        self.tracks = [1, 2, 3, 4, 5, 6]
        
        print("✅ Model and preprocessor loaded successfully!")
        
    def _load_model(self, model_path: str) -> TrainTrafficTransformer:
        """Load the trained model"""
        if not Path(model_path).exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        checkpoint = torch.load(model_path, map_location=self.device)
        model = TrainTrafficTransformer(**MODEL_CONFIG)
        model.load_state_dict(checkpoint['model_state_dict'])
        model.to(self.device)
        model.eval()
        
        print(f"✅ Model loaded from {model_path}")
        print(f"   - Validation Loss: {checkpoint.get('val_loss', 'N/A'):.4f}")
        print(f"   - Validation Accuracy: {checkpoint.get('val_collision_acc', 'N/A'):.3f}")
        print(f"   - Epoch: {checkpoint.get('epoch', 'N/A')}")
        
        return model
    
    def _load_preprocessor(self, preprocessor_path: str) -> TrafficDataPreprocessor:
        """Load the preprocessor"""
        if not Path(preprocessor_path).exists():
            raise FileNotFoundError(f"Preprocessor file not found: {preprocessor_path}")
        
        preprocessor = TrafficDataPreprocessor()
        preprocessor.load_preprocessor(preprocessor_path)
        
        print(f"✅ Preprocessor loaded from {preprocessor_path}")
        return preprocessor
    
    def predict_single_train(self, 
                           train_data: Dict,
                           sequence_length: int = 10) -> Dict[str, float]:
        """
        Predict for a single train scenario
        
        Args:
            train_data: Dictionary with train information
            sequence_length: Length of sequence to use for prediction
            
        Returns:
            Dictionary with predictions
        """
        # Create a sequence by repeating the train data
        sequence_data = []
        for i in range(sequence_length):
            # Add some variation to make it more realistic
            data_point = train_data.copy()
            data_point['Arrival_Minutes'] = train_data['Arrival_Minutes'] + i * 2
            data_point['Departure_Minutes'] = train_data['Departure_Minutes'] + i * 2
            sequence_data.append(data_point)
        
        # Convert to DataFrame
        df = pd.DataFrame(sequence_data)
        
        # Process through preprocessor
        df_processed = self.preprocessor.engineer_features(df)
        sequences, _ = self.preprocessor.create_sequences(df_processed)
        
        if len(sequences) == 0:
            raise ValueError("Could not create valid sequence from input data")
        
        # Use the first sequence
        sequence_tensor = torch.FloatTensor(sequences[0:1]).to(self.device)
        
        # Make prediction
        with torch.no_grad():
            predictions = self.model(sequence_tensor)
        
        # Process results
        results = {
            'collision_risk': float(predictions['collision_risk'].cpu().numpy()[0, 0]),
            'collision_probability': f"{float(predictions['collision_risk'].cpu().numpy()[0, 0]) * 100:.1f}%",
            'delay_prediction_minutes': float(predictions['delay_prediction'].cpu().numpy()[0, 0] * 60),
            'recommended_track': int(torch.argmax(predictions['track_recommendation'], dim=1).cpu().numpy()[0]) + 1,
            'track_probabilities': predictions['track_recommendation'].cpu().numpy()[0].tolist()
        }
        
        # Add risk level
        risk_score = results['collision_risk']
        if risk_score < 0.2:
            results['risk_level'] = 'LOW'
        elif risk_score < 0.5:
            results['risk_level'] = 'MEDIUM'
        elif risk_score < 0.8:
            results['risk_level'] = 'HIGH'
        else:
            results['risk_level'] = 'CRITICAL'
        
        return results
    
    def predict_batch(self, train_scenarios: List[Dict]) -> List[Dict]:
        """Predict for multiple train scenarios"""
        results = []
        for i, scenario in enumerate(train_scenarios):
            try:
                prediction = self.predict_single_train(scenario)
                prediction['scenario_id'] = i
                results.append(prediction)
            except Exception as e:
                print(f"⚠️ Error predicting scenario {i}: {e}")
                results.append({'scenario_id': i, 'error': str(e)})
        
        return results
    
    def create_sample_scenario(self, 
                             station: str = 'Station_A',
                             track: int = 1,
                             priority: str = 'Express',
                             arrival_time: str = '08:30',
                             departure_time: str = '08:35') -> Dict:
        """Create a sample train scenario for testing"""
        
        # Convert time to minutes from midnight
        arrival_hour, arrival_min = map(int, arrival_time.split(':'))
        departure_hour, departure_min = map(int, departure_time.split(':'))
        
        arrival_minutes = arrival_hour * 60 + arrival_min
        departure_minutes = departure_hour * 60 + departure_min
        
        scenario = {
            'Train_ID': f'TRAIN_{np.random.randint(1000, 9999)}',
            'Station': station,
            'Track_No': track,
            'Priority': priority,
            'Arrival_Minutes': arrival_minutes,
            'Departure_Minutes': departure_minutes,
            'Delay_Minutes': np.random.randint(0, 30),  # Random delay
            'Collision_Risk': 0  # Will be predicted
        }
        
        return scenario
    
    def visualize_predictions(self, results: List[Dict], save_path: Optional[str] = None):
        """Visualize prediction results"""
        if not results:
            print("No results to visualize")
            return
        
        # Filter out error results
        valid_results = [r for r in results if 'error' not in r]
        if not valid_results:
            print("No valid results to visualize")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Train Traffic Control Predictions', fontsize=16)
        
        # Collision Risk Distribution
        risks = [r['collision_risk'] for r in valid_results]
        axes[0, 0].hist(risks, bins=20, alpha=0.7, color='red')
        axes[0, 0].set_title('Collision Risk Distribution')
        axes[0, 0].set_xlabel('Risk Score')
        axes[0, 0].set_ylabel('Frequency')
        
        # Risk Levels
        risk_levels = [r['risk_level'] for r in valid_results]
        risk_counts = pd.Series(risk_levels).value_counts()
        axes[0, 1].pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%')
        axes[0, 1].set_title('Risk Level Distribution')
        
        # Delay Predictions
        delays = [r['delay_prediction_minutes'] for r in valid_results]
        axes[1, 0].hist(delays, bins=20, alpha=0.7, color='blue')
        axes[1, 0].set_title('Predicted Delays (Minutes)')
        axes[1, 0].set_xlabel('Delay (Minutes)')
        axes[1, 0].set_ylabel('Frequency')
        
        # Track Recommendations
        tracks = [r['recommended_track'] for r in valid_results]
        track_counts = pd.Series(tracks).value_counts().sort_index()
        axes[1, 1].bar(track_counts.index, track_counts.values, color='green')
        axes[1, 1].set_title('Track Recommendations')
        axes[1, 1].set_xlabel('Track Number')
        axes[1, 1].set_ylabel('Frequency')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"📊 Visualization saved to {save_path}")
        else:
            plt.show()
    
    def generate_report(self, results: List[Dict]) -> str:
        """Generate a detailed report of predictions"""
        valid_results = [r for r in results if 'error' not in r]
        
        if not valid_results:
            return "No valid predictions to report."
        
        report = []
        report.append("🚂 TRAIN TRAFFIC CONTROL PREDICTION REPORT")
        report.append("=" * 50)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Scenarios: {len(results)}")
        report.append(f"Valid Predictions: {len(valid_results)}")
        report.append("")
        
        # Summary Statistics
        risks = [r['collision_risk'] for r in valid_results]
        delays = [r['delay_prediction_minutes'] for r in valid_results]
        
        report.append("📊 SUMMARY STATISTICS")
        report.append("-" * 30)
        report.append(f"Average Collision Risk: {np.mean(risks):.3f}")
        report.append(f"Max Collision Risk: {np.max(risks):.3f}")
        report.append(f"Average Predicted Delay: {np.mean(delays):.1f} minutes")
        report.append(f"Max Predicted Delay: {np.max(delays):.1f} minutes")
        report.append("")
        
        # Risk Level Breakdown
        risk_levels = [r['risk_level'] for r in valid_results]
        risk_counts = pd.Series(risk_levels).value_counts()
        
        report.append("⚠️ RISK LEVEL BREAKDOWN")
        report.append("-" * 30)
        for level, count in risk_counts.items():
            percentage = (count / len(valid_results)) * 100
            report.append(f"{level}: {count} scenarios ({percentage:.1f}%)")
        report.append("")
        
        # High Risk Scenarios
        high_risk = [r for r in valid_results if r['collision_risk'] > 0.5]
        if high_risk:
            report.append("🚨 HIGH RISK SCENARIOS")
            report.append("-" * 30)
            for i, scenario in enumerate(high_risk[:5]):  # Show top 5
                report.append(f"Scenario {scenario.get('scenario_id', i)}:")
                report.append(f"  Risk: {scenario['collision_probability']}")
                report.append(f"  Recommended Track: {scenario['recommended_track']}")
                report.append(f"  Predicted Delay: {scenario['delay_prediction_minutes']:.1f} min")
                report.append("")
        
        return "\n".join(report)

def main():
    """Main function demonstrating model usage"""
    print("🚂 Train Traffic Control Model Inference Demo")
    print("=" * 60)
    
    try:
        # Initialize predictor
        predictor = TrainTrafficPredictor()
        
        # Create sample scenarios
        print("\n📋 Creating sample test scenarios...")
        scenarios = []
        
        # Peak hour express train
        scenarios.append(predictor.create_sample_scenario(
            station='Station_A', track=1, priority='Express', 
            arrival_time='08:30', departure_time='08:35'
        ))
        
        # Off-peak local train
        scenarios.append(predictor.create_sample_scenario(
            station='Station_C', track=3, priority='Local', 
            arrival_time='14:15', departure_time='14:20'
        ))
        
        # Evening passenger train
        scenarios.append(predictor.create_sample_scenario(
            station='Station_B', track=2, priority='Passenger', 
            arrival_time='18:45', departure_time='18:50'
        ))
        
        # Freight train
        scenarios.append(predictor.create_sample_scenario(
            station='Station_D', track=4, priority='Freight', 
            arrival_time='02:30', departure_time='02:45'
        ))
        
        # Goods train with potential conflict
        scenarios.append(predictor.create_sample_scenario(
            station='Station_A', track=1, priority='Goods', 
            arrival_time='08:32', departure_time='08:40'
        ))
        
        print(f"✅ Created {len(scenarios)} test scenarios")
        
        # Make predictions
        print("\n🔮 Making predictions...")
        results = predictor.predict_batch(scenarios)
        
        # Display results
        print("\n📊 PREDICTION RESULTS")
        print("=" * 60)
        
        for i, (scenario, result) in enumerate(zip(scenarios, results)):
            if 'error' in result:
                print(f"\n❌ Scenario {i+1}: Error - {result['error']}")
                continue
                
            print(f"\n🚂 Scenario {i+1}:")
            print(f"   Train: {scenario['Train_ID']}")
            print(f"   Station: {scenario['Station']}, Track: {scenario['Track_No']}")
            print(f"   Priority: {scenario['Priority']}")
            print(f"   Time: {scenario['Arrival_Minutes']//60:02d}:{scenario['Arrival_Minutes']%60:02d} - {scenario['Departure_Minutes']//60:02d}:{scenario['Departure_Minutes']%60:02d}")
            print(f"   🎯 PREDICTIONS:")
            print(f"      Collision Risk: {result['collision_probability']} ({result['risk_level']})")
            print(f"      Predicted Delay: {result['delay_prediction_minutes']:.1f} minutes")
            print(f"      Recommended Track: {result['recommended_track']}")
        
        # Generate report
        print("\n📝 Generating detailed report...")
        report = predictor.generate_report(results)
        print("\n" + report)
        
        # Save report
        report_path = "../models/prediction_report.txt"
        with open(report_path, 'w') as f:
            f.write(report)
        print(f"💾 Report saved to {report_path}")
        
        # Create visualization
        print("\n📊 Creating visualization...")
        predictor.visualize_predictions(results, "../models/predictions_visualization.png")
        
        print("\n🎉 Model inference demo completed successfully!")
        print("\n💡 Usage Tips:")
        print("   1. Use predictor.create_sample_scenario() to create test data")
        print("   2. Use predictor.predict_single_train() for individual predictions")
        print("   3. Use predictor.predict_batch() for multiple scenarios")
        print("   4. Check 'risk_level' for quick safety assessment")
        print("   5. Use 'recommended_track' for optimal routing")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
