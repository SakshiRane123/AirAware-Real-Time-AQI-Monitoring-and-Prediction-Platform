"""
STEP 2: Data Preprocessing
Location: backend/ml_model/data_preprocessor.py
Purpose: Clean your dataset, handle missing values, prepare for ML
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json
from sklearn.impute import KNNImputer
import warnings
warnings.filterwarnings('ignore')

class DataPreprocessor:
    def __init__(self, dataset_path='../datasets/raw/'):
        self.dataset_path = dataset_path
        self.df = None
        self.processed_path = '../datasets/processed/'
        
        # Create processed directory
        os.makedirs(self.processed_path, exist_ok=True)
    
    def load_data(self, filename='aqi_data.csv'):
        """Load the dataset"""
        file_path = os.path.join(self.dataset_path, filename)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Dataset not found at {file_path}")
        
        print(f"📂 Loading {filename}...")
        self.df = pd.read_csv(file_path)
        
        # Convert Date column
        if 'Date' in self.df.columns:
            self.df['Date'] = pd.to_datetime(self.df['Date'])
        
        print(f"✅ Loaded {len(self.df):,} rows, {len(self.df.columns)} columns")
        return self.df
    
    def clean_data(self):
        """Clean the dataset - handle missing values, outliers, etc."""
        print("\n🧹 Cleaning data...")
        
        # 1. Handle missing values in AQI (our target)
        if 'AQI' in self.df.columns:
            aqi_missing = self.df['AQI'].isnull().sum()
            print(f"   • AQI missing: {aqi_missing:,} rows ({aqi_missing/len(self.df)*100:.1f}%)")
            
            # If AQI is missing, calculate it from pollutants
            self._calculate_missing_aqi()
        
        # 2. Handle missing pollutant values
        print("\n   • Handling missing pollutant values...")
        
        # Columns with high missing values (we'll handle differently)
        high_missing_cols = ['Xylene', 'Toluene', 'Benzene', 'PM10', 'NH3']
        
        for col in high_missing_cols:
            if col in self.df.columns:
                missing_pct = self.df[col].isnull().sum() / len(self.df) * 100
                if missing_pct > 50:
                    print(f"     - {col}: {missing_pct:.1f}% missing → Drop column")
                    self.df = self.df.drop(columns=[col])
                elif missing_pct > 20:
                    print(f"     - {col}: {missing_pct:.1f}% missing → Fill with median by city")
                    self._fill_with_city_median(col)
                else:
                    print(f"     - {col}: {missing_pct:.1f}% missing → Fill with overall median")
                    self.df[col] = self.df[col].fillna(self.df[col].median())
        
        # 3. Handle other pollutants with KNN imputation
        pollutant_cols = ['PM2.5', 'NO', 'NO2', 'NOx', 'CO', 'SO2', 'O3']
        available_cols = [col for col in pollutant_cols if col in self.df.columns]
        
        if len(available_cols) >= 3:
            print(f"   • Using KNN imputation for: {', '.join(available_cols)}")
            self._knn_imputation(available_cols)
        
        # 4. Handle AQI outliers (2049 seems too high)
        if 'AQI' in self.df.columns:
            q99 = self.df['AQI'].quantile(0.99)
            outliers = self.df[self.df['AQI'] > q99]
            if len(outliers) > 0:
                print(f"   • Capping {len(outliers)} AQI outliers above {q99:.0f}")
                self.df.loc[self.df['AQI'] > q99, 'AQI'] = q99
        
        # 5. Create AQI categories if missing
        if 'AQI_Bucket' in self.df.columns and self.df['AQI_Bucket'].isnull().any():
            print(f"   • Creating AQI_Bucket categories...")
            self.df['AQI_Bucket'] = self.df.apply(self._categorize_aqi, axis=1)
        
        print(f"✅ Cleaning complete. Missing values after cleaning:")
        for col in self.df.columns:
            if self.df[col].isnull().any():
                missing = self.df[col].isnull().sum()
                print(f"     - {col}: {missing:,} missing ({missing/len(self.df)*100:.1f}%)")
        
        return self.df
    
    def _calculate_missing_aqi(self):
        """Calculate AQI from pollutants when missing"""
        # Indian AQI formula (simplified): AQI = max(individual pollutant AQIs)
        # Pollutant to AQI conversion factors
        conversion_factors = {
            'PM2.5': 2.0,   # µg/m³ to AQI points (approx)
            'PM10': 1.5,
            'NO2': 1.2,
            'SO2': 1.0,
            'CO': 0.1,      # CO in mg/m³? Check your units
            'O3': 1.5
        }
        
        missing_mask = self.df['AQI'].isnull()
        if missing_mask.sum() > 0:
            print(f"     - Calculating AQI for {missing_mask.sum():,} missing rows")
            
            for idx in self.df[missing_mask].index:
                aqi_values = []
                for pollutant, factor in conversion_factors.items():
                    if pollutant in self.df.columns and not pd.isna(self.df.at[idx, pollutant]):
                        aqi_values.append(self.df.at[idx, pollutant] * factor)
                
                if aqi_values:
                    self.df.at[idx, 'AQI'] = max(aqi_values)
    
    def _fill_with_city_median(self, column):
        """Fill missing values with city-specific median"""
        if 'City' in self.df.columns:
            for city in self.df['City'].unique():
                city_mask = self.df['City'] == city
                city_median = self.df.loc[city_mask, column].median()
                
                if not pd.isna(city_median):
                    missing_in_city = city_mask & self.df[column].isnull()
                    self.df.loc[missing_in_city, column] = city_median
                else:
                    # If city median is also NaN, use overall median
                    overall_median = self.df[column].median()
                    self.df.loc[city_mask & self.df[column].isnull(), column] = overall_median
    
    def _knn_imputation(self, columns, n_neighbors=5):
        """Use KNN to impute missing values"""
        try:
            # Get numeric columns for imputation
            numeric_df = self.df[columns].select_dtypes(include=[np.number])
            
            if numeric_df.isnull().any().any():
                imputer = KNNImputer(n_neighbors=n_neighbors)
                imputed_values = imputer.fit_transform(numeric_df)
                
                for i, col in enumerate(numeric_df.columns):
                    self.df[col] = imputed_values[:, i]
        except Exception as e:
            print(f"     - KNN imputation failed: {e}")
            # Fallback: fill with median
            for col in columns:
                if col in self.df.columns:
                    self.df[col] = self.df[col].fillna(self.df[col].median())
    
    def _categorize_aqi(self, row):
        """Categorize AQI into buckets"""
        if pd.isna(row['AQI']):
            return 'Unknown'
        
        aqi = row['AQI']
        if aqi <= 50:
            return 'Good'
        elif aqi <= 100:
            return 'Satisfactory'
        elif aqi <= 200:
            return 'Moderate'
        elif aqi <= 300:
            return 'Poor'
        elif aqi <= 400:
            return 'Very Poor'
        else:
            return 'Severe'
    
    def add_time_features(self):
        """Add time-based features"""
        print("\n⏰ Adding time features...")
        
        if 'Date' in self.df.columns:
            # Basic time features
            self.df['year'] = self.df['Date'].dt.year
            self.df['month'] = self.df['Date'].dt.month
            self.df['day'] = self.df['Date'].dt.day
            self.df['day_of_week'] = self.df['Date'].dt.dayofweek
            self.df['day_of_year'] = self.df['Date'].dt.dayofyear
            self.df['week_of_year'] = self.df['Date'].dt.isocalendar().week
            self.df['quarter'] = self.df['Date'].dt.quarter
            
            # Cyclical encoding for month and day_of_week
            self.df['month_sin'] = np.sin(2 * np.pi * self.df['month'] / 12)
            self.df['month_cos'] = np.cos(2 * np.pi * self.df['month'] / 12)
            self.df['day_sin'] = np.sin(2 * np.pi * self.df['day_of_week'] / 7)
            self.df['day_cos'] = np.cos(2 * np.pi * self.df['day_of_week'] / 7)
            
            # Season feature
            self.df['season'] = self.df['month'].apply(self._get_season)
            
            print(f"   • Added {len([c for c in self.df.columns if c not in ['Date', 'AQI', 'AQI_Bucket', 'City']])} features")
        
        return self.df
    
    def _get_season(self, month):
        """Convert month to season"""
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8, 9]:
            return 'Monsoon'
        else:
            return 'Autumn'
    
    def encode_categorical(self):
        """Encode categorical variables"""
        print("\n🔢 Encoding categorical variables...")
        
        # 1. One-hot encode City
        if 'City' in self.df.columns:
            print(f"   • Encoding {self.df['City'].nunique()} cities...")
            city_dummies = pd.get_dummies(self.df['City'], prefix='city', dtype=int)
            self.df = pd.concat([self.df, city_dummies], axis=1)
        
        # 2. Encode AQI_Bucket if exists
        if 'AQI_Bucket' in self.df.columns:
            print(f"   • Encoding AQI_Bucket...")
            bucket_mapping = {
                'Good': 0,
                'Satisfactory': 1,
                'Moderate': 2,
                'Poor': 3,
                'Very Poor': 4,
                'Severe': 5,
                'Unknown': -1
            }
            self.df['AQI_Bucket_encoded'] = self.df['AQI_Bucket'].map(bucket_mapping)
        
        # 3. Encode season
        if 'season' in self.df.columns:
            season_dummies = pd.get_dummies(self.df['season'], prefix='season', dtype=int)
            self.df = pd.concat([self.df, season_dummies], axis=1)
        
        return self.df
    
    def save_processed_data(self, filename='cleaned_aqi_data.csv'):
        """Save cleaned dataset"""
        output_path = os.path.join(self.processed_path, filename)
        self.df.to_csv(output_path, index=False)
        
        # Also save a metadata file
        metadata = {
            'processing_date': datetime.now().isoformat(),
            'original_rows': len(self.df),
            'original_columns': len([c for c in self.df.columns if not c.startswith(('city_', 'season_'))]),
            'processed_columns': len(self.df.columns),
            'missing_values': int(self.df.isnull().sum().sum()),
            'cities': list(self.df['City'].unique()) if 'City' in self.df.columns else []
        }
        
        metadata_path = os.path.join(self.processed_path, 'processing_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"\n💾 Saved cleaned data to: {output_path}")
        print(f"   • Rows: {len(self.df):,}")
        print(f"   • Columns: {len(self.df.columns)}")
        print(f"   • Missing values: {self.df.isnull().sum().sum():,}")
        
        return output_path

# Quick preprocessing function
def preprocess_dataset():
    """Run complete preprocessing pipeline"""
    print("="*60)
    print("🧹 DATA PREPROCESSING PIPELINE")
    print("="*60)
    
    preprocessor = DataPreprocessor()
    
    try:
        # 1. Load data
        df = preprocessor.load_data()
        
        # 2. Clean data
        df = preprocessor.clean_data()
        
        # 3. Add time features
        df = preprocessor.add_time_features()
        
        # 4. Encode categorical
        df = preprocessor.encode_categorical()
        
        # 5. Save processed data
        output_file = preprocessor.save_processed_data()
        
        print("\n" + "="*60)
        print("✅ PREPROCESSING COMPLETE!")
        print("="*60)
        print("\nNext steps:")
        print(f"1. Cleaned data saved to: {output_file}")
        print("2. Run feature engineering: python -m ml_model.feature_engineer")
        print("3. Check datasets/processed/processing_metadata.json")
        
        return df
        
    except Exception as e:
        print(f"❌ Error during preprocessing: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    preprocess_dataset()