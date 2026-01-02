"""
STEP 4: Model Training with XGBoost
Location: backend/ml_model/model_trainer.py
Purpose: Train XGBoost model on your 148 features for AQI prediction
"""

import pandas as pd
import numpy as np
import pickle
import os
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ML Libraries
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb
from sklearn.ensemble import RandomForestRegressor
import matplotlib.pyplot as plt
import seaborn as sns

class AQIModelTrainer:
    def __init__(self, features_path='../datasets/processed/features/'):
        self.features_path = features_path
        self.df = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.models_dir = 'static/models/'
        self.results_dir = 'static/model_results/'
        
        # Create directories
        os.makedirs(self.models_dir, exist_ok=True)
        os.makedirs(self.results_dir, exist_ok=True)
        
        # Model configurations
        self.models = {
            'xgboost': {
                'model': xgb.XGBRegressor(random_state=42),
                'params': {
                    'n_estimators': [100, 200],
                    'max_depth': [3, 5, 7],
                    'learning_rate': [0.01, 0.1, 0.2],
                    'subsample': [0.8, 1.0]
                }
            },
            'random_forest': {
                'model': RandomForestRegressor(random_state=42),
                'params': {
                    'n_estimators': [100, 200],
                    'max_depth': [10, 20, None],
                    'min_samples_split': [2, 5]
                }
            }
        }
        
        self.best_model = None
        self.best_model_name = None
        self.scaler = StandardScaler()
        self.feature_importance = None
    
    def load_features(self, filename='engineered_features.csv'):
        """Load the engineered features dataset"""
        file_path = os.path.join(self.features_path, filename)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Features file not found at {file_path}")
        
        print(f"📂 Loading engineered features...")
        self.df = pd.read_csv(file_path)
        
        print(f"✅ Loaded {len(self.df):,} rows with {len(self.df.columns)} features")
        print(f"   • Target column: AQI (range: {self.df['AQI'].min():.1f} to {self.df['AQI'].max():.1f})")
        print(f"   • Features available: {len(self.df.columns) - 1}")  # minus target
        
        return self.df
    
    def prepare_data(self):
        """Prepare data for training"""
        print("\n🔧 Preparing data for training...")
        
        if self.df is None:
            raise ValueError("No data loaded. Call load_features() first.")
        
        # 1. Define features and target
        # Drop non-feature columns
        exclude_cols = ['City', 'Date', 'AQI_Bucket', 'AQI_Bucket_encoded', 
                       'AQI_category', 'season', 'timestamp']
        
        feature_cols = [col for col in self.df.columns 
                       if col not in exclude_cols and col != 'AQI']
        
        # Make sure we have at least 50 features
        if len(feature_cols) < 50:
            # Include more columns
            feature_cols = [col for col in self.df.columns 
                           if col != 'AQI' and self.df[col].dtype in [np.float64, np.int64]]
        
        X = self.df[feature_cols]
        y = self.df['AQI']
        
        print(f"   • Selected {len(feature_cols)} features for training")
        print(f"   • Target variable: AQI (mean: {y.mean():.1f}, std: {y.std():.1f})")
        
        # 2. Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, shuffle=True
        )
        
        print(f"   • Training set: {len(self.X_train):,} samples")
        print(f"   • Test set: {len(self.X_test):,} samples")
        
        # 3. Scale features
        print(f"   • Scaling features...")
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)
        
        # Save feature names
        self.feature_names = feature_cols
        
        return self.X_train_scaled, self.X_test_scaled, self.y_train, self.y_test
    
    def train_xgboost_simple(self):
        """Train XGBoost model with simple parameters (faster)"""
        print("\n🌳 Training XGBoost Model...")
        
        # Simple XGBoost model
        xgb_model = xgb.XGBRegressor(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1,
            verbosity=0
        )
        
        print("   • Fitting model...")
        xgb_model.fit(self.X_train_scaled, self.y_train)
        
        # Make predictions
        y_pred_train = xgb_model.predict(self.X_train_scaled)
        y_pred_test = xgb_model.predict(self.X_test_scaled)
        
        # Calculate metrics
        train_mae = mean_absolute_error(self.y_train, y_pred_train)
        test_mae = mean_absolute_error(self.y_test, y_pred_test)
        train_r2 = r2_score(self.y_train, y_pred_train)
        test_r2 = r2_score(self.y_test, y_pred_test)
        
        # Accuracy within ±20 AQI points
        train_acc_20 = np.mean(np.abs(self.y_train - y_pred_train) <= 20) * 100
        test_acc_20 = np.mean(np.abs(self.y_test - y_pred_test) <= 20) * 100
        
        print(f"   ✅ Training Complete!")
        print(f"   • Training MAE: {train_mae:.2f}")
        print(f"   • Test MAE: {test_mae:.2f}")
        print(f"   • Training R²: {train_r2:.3f}")
        print(f"   • Test R²: {test_r2:.3f}")
        print(f"   • Training Accuracy (±20 AQI): {train_acc_20:.1f}%")
        print(f"   • Test Accuracy (±20 AQI): {test_acc_20:.1f}%")
        
        # Get feature importance
        self.feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': xgb_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print(f"\n📊 Top 10 Important Features:")
        for i, row in self.feature_importance.head(10).iterrows():
            print(f"   {i+1:2d}. {row['feature']}: {row['importance']:.4f}")
        
        self.best_model = xgb_model
        self.best_model_name = 'xgboost'
        
        return xgb_model, {
            'train_mae': train_mae,
            'test_mae': test_mae,
            'train_r2': train_r2,
            'test_r2': test_r2,
            'train_acc_20': train_acc_20,
            'test_acc_20': test_acc_20,
            'y_pred_test': y_pred_test
        }
    
    def compare_models(self):
        """Compare multiple models"""
        print("\n📊 Comparing Multiple Models...")
        
        results = {}
        
        for model_name, model_config in self.models.items():
            print(f"\n   • Training {model_name}...")
            
            # Use simple training for comparison
            if model_name == 'xgboost':
                model, metrics = self.train_xgboost_simple()
                results[model_name] = metrics
                results[model_name]['model'] = model
            else:
                # For random forest
                rf_model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=20,
                    random_state=42,
                    n_jobs=-1
                )
                
                rf_model.fit(self.X_train_scaled, self.y_train)
                y_pred_test = rf_model.predict(self.X_test_scaled)
                
                test_mae = mean_absolute_error(self.y_test, y_pred_test)
                test_r2 = r2_score(self.y_test, y_pred_test)
                test_acc_20 = np.mean(np.abs(self.y_test - y_pred_test) <= 20) * 100
                
                results[model_name] = {
                    'test_mae': test_mae,
                    'test_r2': test_r2,
                    'test_acc_20': test_acc_20,
                    'model': rf_model
                }
                
                print(f"     - Test MAE: {test_mae:.2f}")
                print(f"     - Test R²: {test_r2:.3f}")
                print(f"     - Test Accuracy (±20): {test_acc_20:.1f}%")
        
        # Determine best model
        best_model_name = max(results.keys(), key=lambda x: results[x]['test_r2'])
        self.best_model = results[best_model_name]['model']
        self.best_model_name = best_model_name
        
        print(f"\n🏆 Best Model: {best_model_name}")
        print(f"   • Test R²: {results[best_model_name]['test_r2']:.3f}")
        print(f"   • Test MAE: {results[best_model_name]['test_mae']:.2f}")
        
        return results
    
    def save_model(self, city_name='all'):
        """Save the trained model and related files"""
        print(f"\n💾 Saving model...")
        
        if self.best_model is None:
            print("   ⚠️ No model to save!")
            return
        
        # Create model filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        model_filename = f"aqi_model_{city_name}_{timestamp}.pkl"
        model_path = os.path.join(self.models_dir, model_filename)
        
        # Save as latest
        latest_path = os.path.join(self.models_dir, f"aqi_model_{city_name}_latest.pkl")
        
        # Prepare model package
        model_package = {
            'model': self.best_model,
            'model_name': self.best_model_name,
            'feature_names': self.feature_names,
            'scaler': self.scaler,
            'training_date': datetime.now().isoformat(),
            'city': city_name,
            'metrics': {
                'test_r2': r2_score(self.y_test, self.best_model.predict(self.X_test_scaled)),
                'test_mae': mean_absolute_error(self.y_test, self.best_model.predict(self.X_test_scaled))
            }
        }
        
        # Save model
        with open(model_path, 'wb') as f:
            pickle.dump(model_package, f)
        
        with open(latest_path, 'wb') as f:
            pickle.dump(model_package, f)
        
        # Save feature importance
        if self.feature_importance is not None:
            importance_path = os.path.join(self.results_dir, f"feature_importance_{city_name}.csv")
            self.feature_importance.to_csv(importance_path, index=False)
            print(f"   • Feature importance saved to: {importance_path}")
        
        # Save training results
        results_data = {
            'training_date': datetime.now().isoformat(),
            'city': city_name,
            'model_used': self.best_model_name,
            'dataset_size': len(self.df),
            'features_used': len(self.feature_names),
            'train_samples': len(self.X_train),
            'test_samples': len(self.X_test),
            'test_r2': float(r2_score(self.y_test, self.best_model.predict(self.X_test_scaled))),
            'test_mae': float(mean_absolute_error(self.y_test, self.best_model.predict(self.X_test_scaled))),
            'feature_names': self.feature_names
        }
        
        results_path = os.path.join(self.results_dir, f"training_results_{city_name}.json")
        with open(results_path, 'w') as f:
            json.dump(results_data, f, indent=2)
        
        print(f"   • Model saved to: {model_path}")
        print(f"   • Latest model saved to: {latest_path}")
        print(f"   • Training results saved to: {results_path}")
        
        return model_path
    
    def plot_results(self):
        """Create visualization plots"""
        print("\n📈 Creating visualization plots...")
        
        try:
            # Make predictions
            y_pred = self.best_model.predict(self.X_test_scaled)
            
            # 1. Actual vs Predicted scatter plot
            plt.figure(figsize=(10, 6))
            plt.scatter(self.y_test, y_pred, alpha=0.6, s=20)
            plt.plot([self.y_test.min(), self.y_test.max()], 
                    [self.y_test.min(), self.y_test.max()], 'r--', lw=2)
            plt.xlabel('Actual AQI')
            plt.ylabel('Predicted AQI')
            plt.title(f'Actual vs Predicted AQI ({self.best_model_name})')
            plt.grid(True, alpha=0.3)
            
            # Add metrics text
            mae = mean_absolute_error(self.y_test, y_pred)
            r2 = r2_score(self.y_test, y_pred)
            plt.text(0.05, 0.95, f'R² = {r2:.3f}\nMAE = {mae:.1f}', 
                    transform=plt.gca().transAxes,
                    verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
            
            plot1_path = os.path.join(self.results_dir, 'actual_vs_predicted.png')
            plt.savefig(plot1_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            # 2. Feature importance plot (top 20)
            if self.feature_importance is not None:
                plt.figure(figsize=(12, 8))
                top_features = self.feature_importance.head(20)
                plt.barh(range(len(top_features)), top_features['importance'])
                plt.yticks(range(len(top_features)), top_features['feature'])
                plt.xlabel('Feature Importance')
                plt.title('Top 20 Feature Importances')
                plt.gca().invert_yaxis()
                
                plot2_path = os.path.join(self.results_dir, 'feature_importance.png')
                plt.savefig(plot2_path, dpi=300, bbox_inches='tight')
                plt.close()
            
            # 3. Residual plot
            plt.figure(figsize=(10, 6))
            residuals = self.y_test - y_pred
            plt.scatter(y_pred, residuals, alpha=0.6, s=20)
            plt.axhline(y=0, color='r', linestyle='--', lw=2)
            plt.xlabel('Predicted AQI')
            plt.ylabel('Residuals (Actual - Predicted)')
            plt.title('Residual Plot')
            plt.grid(True, alpha=0.3)
            
            plot3_path = os.path.join(self.results_dir, 'residual_plot.png')
            plt.savefig(plot3_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"   • Plots saved to {self.results_dir}")
            
        except Exception as e:
            print(f"   ⚠️ Could not create plots: {e}")
    
    def train_complete_pipeline(self, city_name='all'):
        """Run complete training pipeline"""
        print("="*60)
        print(f"🚀 TRAINING AQI PREDICTION MODEL")
        print(f"   City: {city_name}")
        print(f"   Features: {len(self.df.columns) if self.df is not None else 'Loading...'}")
        print("="*60)
        
        try:
            # 1. Load features
            self.load_features()
            
            # 2. Prepare data
            self.prepare_data()
            
            # 3. Train XGBoost (simple version)
            model, metrics = self.train_xgboost_simple()
            
            # 4. Save model
            model_path = self.save_model(city_name)
            
            # 5. Create plots
            self.plot_results()
            
            print("\n" + "="*60)
            print("✅ MODEL TRAINING COMPLETE!")
            print("="*60)
            
            print(f"\n📊 FINAL MODEL PERFORMANCE:")
            print(f"   • Model: {self.best_model_name}")
            print(f"   • Test R² Score: {metrics['test_r2']:.3f}")
            print(f"   • Test MAE: {metrics['test_mae']:.2f} AQI points")
            print(f"   • Test Accuracy (±20 AQI): {metrics['test_acc_20']:.1f}%")
            print(f"   • Features used: {len(self.feature_names)}")
            
            print(f"\n📁 Saved Files:")
            print(f"   • Model: {model_path}")
            print(f"   • Feature importance: static/model_results/feature_importance_all.csv")
            print(f"   • Training results: static/model_results/training_results_all.json")
            print(f"   • Plots: static/model_results/*.png")
            
            print(f"\n🎯 Next Steps:")
            print(f"   1. Test predictions: python -m ml_model.predictor")
            print(f"   2. Integrate with Flask API")
            print(f"   3. Deploy to production")
            
            return {
                'success': True,
                'model_path': model_path,
                'metrics': metrics,
                'feature_count': len(self.feature_names)
            }
            
        except Exception as e:
            print(f"\n❌ Training failed: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': str(e)}

# Quick training function
def train_model():
    """Quick function to train model"""
    trainer = AQIModelTrainer()
    return trainer.train_complete_pipeline()

if __name__ == "__main__":
    train_model()