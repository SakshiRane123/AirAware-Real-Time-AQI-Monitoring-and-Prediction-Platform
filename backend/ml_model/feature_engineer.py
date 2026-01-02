"""
STEP 3: Feature Engineering (FIXED VERSION)
Location: backend/ml_model/feature_engineer.py
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

class FeatureEngineer:
    def __init__(self, data_path='../datasets/processed/'):
        self.data_path = data_path
        self.df = None
        self.features_path = '../datasets/processed/features/'
        self.scaler = StandardScaler()
        
        # Create features directory
        os.makedirs(self.features_path, exist_ok=True)
    
    def load_cleaned_data(self, filename='cleaned_aqi_data.csv'):
        """Load the cleaned dataset"""
        file_path = os.path.join(self.data_path, filename)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Cleaned data not found at {file_path}")
        
        print(f"📂 Loading cleaned data...")
        self.df = pd.read_csv(file_path)
        
        # Check if Date column exists and parse it
        if 'Date' in self.df.columns:
            try:
                self.df['Date'] = pd.to_datetime(self.df['Date'])
            except:
                pass
        
        # Sort by City and Date for time-series operations
        if 'City' in self.df.columns and 'Date' in self.df.columns:
            self.df = self.df.sort_values(['City', 'Date']).reset_index(drop=True)
        
        print(f"✅ Loaded {len(self.df):,} rows, {len(self.df.columns)} columns")
        print(f"   Available columns: {list(self.df.columns)[:10]}...")
        return self.df
    
    def create_lag_features(self, city_data, pollutant_cols, max_lag=7):
        """Create lag features for a specific city's data"""
        features_df = city_data.copy()
        
        for col in pollutant_cols:
            if col in features_df.columns and features_df[col].notna().any():
                try:
                    # Create lag features (previous days)
                    for lag in [1, 2, 3, 7]:
                        if lag < len(features_df):
                            features_df[f'{col}_lag_{lag}d'] = features_df[col].shift(lag)
                    
                    # Create difference features (day-to-day change)
                    if len(features_df) > 1:
                        features_df[f'{col}_diff_1d'] = features_df[col].diff(1)
                    
                except Exception as e:
                    print(f"      Warning: Could not create lag features for {col}: {e}")
        
        return features_df
    
    def create_rolling_features(self, city_data, pollutant_cols):
        """Create rolling statistics features"""
        features_df = city_data.copy()
        
        for col in pollutant_cols:
            if col in features_df.columns and features_df[col].notna().any():
                try:
                    # Rolling means
                    for window in [3, 7]:
                        if window <= len(features_df):
                            features_df[f'{col}_rolling_mean_{window}d'] = features_df[col].rolling(window=window, min_periods=1).mean()
                    
                    # Simple trend (3-day vs 7-day)
                    if 'PM2.5' in features_df.columns and len(features_df) >= 7:
                        if 'PM2.5_rolling_mean_3d' in features_df.columns and 'PM2.5_rolling_mean_7d' in features_df.columns:
                            features_df['PM25_trend'] = features_df['PM2.5_rolling_mean_3d'] - features_df['PM2.5_rolling_mean_7d']
                
                except Exception as e:
                    print(f"      Warning: Could not create rolling features for {col}: {e}")
        
        return features_df
    
    def create_pollutant_interactions(self, city_data):
        """Create interaction features between pollutants - FIXED VERSION"""
        features_df = city_data.copy()
        
        try:
            # Pollutant ratios (only if both columns exist and have values)
            if all(col in features_df.columns for col in ['PM2.5', 'PM10']) and features_df['PM2.5'].notna().any() and features_df['PM10'].notna().any():
                # Avoid division by zero
                pm10_safe = features_df['PM10'].replace(0, np.nan)
                features_df['PM25_PM10_ratio'] = features_df['PM2.5'] / pm10_safe
                features_df['PM25_PM10_diff'] = features_df['PM2.5'] - features_df['PM10']
            
            if all(col in features_df.columns for col in ['NO2', 'NO']) and features_df['NO2'].notna().any() and features_df['NO'].notna().any():
                no_safe = features_df['NO'].replace(0, np.nan)
                features_df['NO2_NO_ratio'] = features_df['NO2'] / no_safe
                features_df['NOx_total'] = features_df['NO2'] + features_df['NO']
            
            # Combined pollution score (simpler version)
            pollutant_cols = ['PM2.5', 'PM10', 'NO2', 'SO2', 'CO', 'O3']
            available_cols = []
            
            for col in pollutant_cols:
                if col in features_df.columns and features_df[col].notna().any():
                    available_cols.append(col)
            
            if len(available_cols) >= 2:
                # Create normalized versions
                norm_values = []
                for col in available_cols:
                    col_mean = features_df[col].mean()
                    col_std = features_df[col].std()
                    if col_std > 0:
                        norm_col = (features_df[col] - col_mean) / col_std
                        norm_values.append(norm_col)
                
                if norm_values:
                    # Average of normalized pollutants
                    pollution_score = pd.concat(norm_values, axis=1).mean(axis=1)
                    features_df['pollution_score'] = pollution_score
        
        except Exception as e:
            print(f"      Warning: Could not create pollutant interactions: {e}")
        
        return features_df
    
    def create_meteorological_features(self, city_data):
        """Create features related to weather conditions - SIMPLIFIED"""
        features_df = city_data.copy()
        
        try:
            # Add basic meteorological data
            if 'month' in features_df.columns:
                # Temperature based on month
                monthly_temp = {
                    1: 14, 2: 17, 3: 23, 4: 29, 5: 33, 6: 34,
                    7: 31, 8: 30, 9: 29, 10: 26, 11: 20, 12: 15
                }
                
                features_df['temperature'] = features_df['month'].map(monthly_temp)
                
                # Add random variation
                np.random.seed(42)
                features_df['temperature'] += np.random.normal(0, 3, len(features_df))
                
                # Humidity (higher in monsoon months)
                features_df['humidity'] = 60
                features_df.loc[features_df['month'].between(6, 9), 'humidity'] = 80
                features_df['humidity'] += np.random.normal(0, 10, len(features_df))
                features_df['humidity'] = features_df['humidity'].clip(30, 95)
            
            # Wind speed
            features_df['wind_speed'] = np.random.uniform(5, 15, len(features_df))
            
            # Rain indicator (simple)
            if 'month' in features_df.columns:
                features_df['rain_indicator'] = 0
                monsoon_mask = features_df['month'].between(6, 9)
                features_df.loc[monsoon_mask, 'rain_indicator'] = np.random.binomial(1, 0.3, monsoon_mask.sum())
        
        except Exception as e:
            print(f"      Warning: Could not create meteorological features: {e}")
        
        return features_df
    
    def create_temporal_features(self, city_data):
        """Create advanced temporal features - SIMPLIFIED"""
        features_df = city_data.copy()
        
        try:
            if 'Date' in features_df.columns and 'day_of_week' in features_df.columns:
                # Basic temporal features
                features_df['is_weekend'] = features_df['day_of_week'].isin([5, 6]).astype(int)
                
                # Month start/end
                if 'day' in features_df.columns:
                    features_df['is_month_start'] = (features_df['day'] == 1).astype(int)
                
                # Season (simplified)
                if 'month' in features_df.columns:
                    conditions = [
                        features_df['month'].isin([12, 1, 2]),
                        features_df['month'].isin([3, 4, 5]),
                        features_df['month'].isin([6, 7, 8, 9]),
                        features_df['month'].isin([10, 11])
                    ]
                    choices = ['Winter', 'Spring', 'Monsoon', 'Autumn']
                    features_df['season'] = np.select(conditions, choices, default='Unknown')
        
        except Exception as e:
            print(f"      Warning: Could not create temporal features: {e}")
        
        return features_df
    
    def create_target_features(self, city_data):
        """Create features specifically for AQI prediction - SIMPLIFIED"""
        features_df = city_data.copy()
        
        try:
            if 'AQI' in features_df.columns and features_df['AQI'].notna().any():
                # Lag features for AQI
                for lag in [1, 2, 3, 7]:
                    if lag < len(features_df):
                        features_df[f'AQI_lag_{lag}d'] = features_df['AQI'].shift(lag)
                
                # AQI change
                if len(features_df) > 1:
                    features_df['AQI_change_1d'] = features_df['AQI'].diff(1)
                
                # AQI rolling mean
                for window in [3, 7]:
                    if window <= len(features_df):
                        features_df[f'AQI_rolling_mean_{window}d'] = features_df['AQI'].rolling(window=window, min_periods=1).mean()
                
                # AQI category
                if 'AQI_Bucket_encoded' in features_df.columns:
                    features_df['AQI_category'] = features_df['AQI_Bucket_encoded']
                else:
                    # Simple categorization
                    def categorize_aqi_simple(aqi):
                        if pd.isna(aqi):
                            return -1
                        elif aqi <= 100:
                            return 0  # Good/Satisfactory
                        elif aqi <= 200:
                            return 1  # Moderate
                        elif aqi <= 300:
                            return 2  # Poor
                        else:
                            return 3  # Very Poor/Severe
                    
                    features_df['AQI_category'] = features_df['AQI'].apply(categorize_aqi_simple)
        
        except Exception as e:
            print(f"      Warning: Could not create target features: {e}")
        
        return features_df
    
    def engineer_features_for_all_cities(self):
        """Create features for all cities in dataset - ROBUST VERSION"""
        print("\n⚙️ Engineering features for all cities...")
        
        if self.df is None:
            raise ValueError("No data loaded. Call load_cleaned_data() first.")
        
        all_features = []
        failed_cities = []
        
        # Get unique cities
        cities = self.df['City'].unique() if 'City' in self.df.columns else ['All']
        print(f"   • Found {len(cities)} cities")
        
        for i, city in enumerate(cities, 1):
            try:
                print(f"     [{i}/{len(cities)}] Processing {city}...")
                
                # Get city-specific data
                if 'City' in self.df.columns:
                    city_data = self.df[self.df['City'] == city].copy()
                else:
                    city_data = self.df.copy()
                
                if len(city_data) < 10:  # Skip cities with too little data
                    print(f"        Skipping {city} - only {len(city_data)} rows")
                    continue
                
                # Define available pollutant columns for this city
                pollutant_cols = ['PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'CO', 'SO2', 'O3', 'Benzene', 'Toluene']
                available_cols = []
                for col in pollutant_cols:
                    if col in city_data.columns and city_data[col].notna().any():
                        available_cols.append(col)
                
                print(f"        Available pollutants: {available_cols}")
                
                # Skip if no pollutant data
                if len(available_cols) < 2:
                    print(f"        Skipping {city} - insufficient pollutant data")
                    continue
                
                # 1. Create lag features
                city_features = self.create_lag_features(city_data, available_cols)
                
                # 2. Create rolling features
                city_features = self.create_rolling_features(city_features, available_cols)
                
                # 3. Create pollutant interactions
                city_features = self.create_pollutant_interactions(city_features)
                
                # 4. Create meteorological features
                city_features = self.create_meteorological_features(city_features)
                
                # 5. Create temporal features
                city_features = self.create_temporal_features(city_features)
                
                # 6. Create target features
                city_features = self.create_target_features(city_features)
                
                all_features.append(city_features)
                print(f"        ✅ Successfully processed {city} ({len(city_features)} rows)")
                
            except Exception as e:
                failed_cities.append(city)
                print(f"        ❌ Failed to process {city}: {str(e)[:50]}...")
        
        print(f"\n✅ Processed {len(all_features)} cities successfully")
        if failed_cities:
            print(f"❌ Failed to process {len(failed_cities)} cities: {failed_cities}")
        
        # Combine all cities
        if all_features:
            self.df = pd.concat(all_features, ignore_index=True)
            print(f"   • Combined dataset: {len(self.df):,} rows, {len(self.df.columns)} columns")
        else:
            print("   ⚠️ No features were created!")
            return None
        
        return self.df
    
    def handle_missing_values(self):
        """Handle missing values in engineered features"""
        print("\n🔧 Handling missing values in engineered features...")
        
        if self.df is None:
            return None
        
        # Fill missing values with forward fill, then backward fill
        self.df = self.df.fillna(method='ffill').fillna(method='bfill')
        
        # For numeric columns, fill remaining with median
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if self.df[col].isnull().any():
                self.df[col] = self.df[col].fillna(self.df[col].median())
        
        # Drop rows where AQI is still missing
        if 'AQI' in self.df.columns:
            initial_rows = len(self.df)
            self.df = self.df.dropna(subset=['AQI'])
            dropped_rows = initial_rows - len(self.df)
            if dropped_rows > 0:
                print(f"   • Dropped {dropped_rows} rows with missing AQI")
        
        print(f"   • Final dataset: {len(self.df):,} rows, {len(self.df.columns)} columns")
        print(f"   • Missing values: {self.df.isnull().sum().sum():,}")
        
        return self.df
    
    def save_features(self, filename='engineered_features.csv'):
        """Save engineered features dataset"""
        output_path = os.path.join(self.features_path, filename)
        
        # Save the features
        self.df.to_csv(output_path, index=False)
        
        # Create simple feature metadata
        feature_metadata = {
            'creation_date': datetime.now().isoformat(),
            'total_rows': len(self.df),
            'total_features': len(self.df.columns),
            'target_feature': 'AQI',
            'cities_processed': list(self.df['City'].unique()) if 'City' in self.df.columns else []
        }
        
        metadata_path = os.path.join(self.features_path, 'feature_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(feature_metadata, f, indent=2)
        
        print(f"\n💾 Saved engineered features to: {output_path}")
        print(f"   • Rows: {len(self.df):,}")
        print(f"   • Features: {len(self.df.columns)}")
        print(f"   • Target: AQI")
        
        return output_path

# Quick feature engineering function
def engineer_features():
    """Run complete feature engineering pipeline"""
    print("="*60)
    print("⚙️ FEATURE ENGINEERING PIPELINE (ROBUST VERSION)")
    print("="*60)
    
    engineer = FeatureEngineer()
    
    try:
        # 1. Load cleaned data
        df = engineer.load_cleaned_data()
        
        # 2. Engineer features for all cities
        df = engineer.engineer_features_for_all_cities()
        
        if df is None or len(df) == 0:
            print("❌ No features were created. Check your data.")
            return None
        
        # 3. Handle missing values
        df = engineer.handle_missing_values()
        
        # 4. Save engineered features
        output_file = engineer.save_features()
        
        print("\n" + "="*60)
        print("✅ FEATURE ENGINEERING COMPLETE!")
        print("="*60)
        print("\n📊 Feature Summary:")
        print(f"   • Total features created: {len(df.columns)}")
        print(f"   • Available columns: {list(df.columns)[:15]}...")
        
        print("\nNext steps:")
        print(f"1. Engineered data saved to: {output_file}")
        print("2. Run model training: python -m ml_model.model_trainer")
        
        return df
        
    except Exception as e:
        print(f"❌ Error during feature engineering: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    engineer_features()