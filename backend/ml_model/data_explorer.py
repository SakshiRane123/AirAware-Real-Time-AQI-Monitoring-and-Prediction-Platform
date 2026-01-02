"""
STEP 1: Dataset Analysis
Location: backend/ml_model/data_explorer.py
Purpose: Understand your 29K rows dataset
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime
import json

class DataExplorer:
    def __init__(self, dataset_path='../datasets/raw/'):
        """Initialize with path to your dataset"""
        self.dataset_path = dataset_path
        self.df = None
        self.report = {}
    
    def load_dataset(self, filename='aqi_data.csv'):
        """Load your CSV file"""
        print("📂 Loading dataset...")
        
        file_path = os.path.join(self.dataset_path, filename)
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            print("Please place your dataset at: datasets/raw/aqi_data.csv")
            return False
        
        # Load CSV
        self.df = pd.read_csv(file_path)
        
        print(f"✅ Loaded {len(self.df):,} rows with {len(self.df.columns)} columns")
        print(f"📅 Date range (if available):")
        
        return True
    
    def analyze_dataset(self):
        """Perform comprehensive analysis"""
        if self.df is None:
            print("❌ No data loaded. Call load_dataset() first.")
            return
        
        print("\n" + "="*60)
        print("📊 DATASET ANALYSIS REPORT")
        print("="*60)
        
        # 1. Basic Info
        print("\n1️⃣ BASIC INFORMATION:")
        print(f"   • Total Rows: {self.df.shape[0]:,}")
        print(f"   • Total Columns: {self.df.shape[1]}")
        print(f"   • Memory Usage: {self.df.memory_usage().sum() / 1024**2:.2f} MB")
        
        # 2. Column Details
        print("\n2️⃣ COLUMNS DETAILS:")
        print("   Index | Column Name | Data Type | Missing Values | % Missing")
        print("   " + "-"*60)
        
        for i, col in enumerate(self.df.columns, 1):
            missing = self.df[col].isnull().sum()
            missing_pct = (missing / len(self.df)) * 100
            dtype = str(self.df[col].dtype)
            print(f"   {i:6d} | {col:15} | {dtype:10} | {missing:14,} | {missing_pct:6.1f}%")
        
        # 3. City Analysis
        print("\n3️⃣ CITY ANALYSIS:")
        if 'City' in self.df.columns or 'city' in self.df.columns:
            city_col = 'City' if 'City' in self.df.columns else 'city'
            unique_cities = self.df[city_col].nunique()
            print(f"   • Unique Cities: {unique_cities}")
            
            # Top 10 cities by data points
            city_counts = self.df[city_col].value_counts().head(10)
            print(f"   • Top 10 Cities by Data Points:")
            for city, count in city_counts.items():
                print(f"     - {city}: {count:,} rows")
        
        # 4. Date Analysis
        print("\n4️⃣ TEMPORAL ANALYSIS:")
        date_cols = [col for col in self.df.columns if 'date' in col.lower() or 'time' in col.lower()]
        if date_cols:
            print(f"   • Date columns found: {date_cols}")
            for col in date_cols[:2]:  # Check first 2 date columns
                try:
                    self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                    min_date = self.df[col].min()
                    max_date = self.df[col].max()
                    print(f"   • {col}: {min_date} to {max_date}")
                    print(f"     Time span: {(max_date - min_date).days} days")
                except:
                    print(f"   • {col}: Could not parse as date")
        
        # 5. AQI Analysis
        print("\n5️⃣ AQI ANALYSIS:")
        aqi_cols = [col for col in self.df.columns if 'aqi' in col.lower()]
        if aqi_cols:
            for col in aqi_cols:
                print(f"   • {col}:")
                if self.df[col].dtype in [np.float64, np.int64]:
                    print(f"     - Min: {self.df[col].min():.1f}")
                    print(f"     - Max: {self.df[col].max():.1f}")
                    print(f"     - Mean: {self.df[col].mean():.1f}")
                    print(f"     - Std: {self.df[col].std():.1f}")
                else:
                    print(f"     - Type: {self.df[col].dtype}")
                    print(f"     - Unique values: {self.df[col].nunique()}")
        
        # 6. Save Report
        self.save_report()
    
    def save_report(self, output_path='../datasets/processed/dataset_report.json'):
        """Save analysis report"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'rows': len(self.df),
            'columns': len(self.df.columns),
            'columns_list': list(self.df.columns),
            'dtypes': {col: str(dtype) for col, dtype in self.df.dtypes.items()},
            'missing_values': {col: int(self.df[col].isnull().sum()) for col in self.df.columns},
            'memory_mb': self.df.memory_usage().sum() / 1024**2
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📄 Report saved to: {output_path}")
    
    def show_sample_data(self, n=5):
        """Show sample rows"""
        print(f"\n📝 SAMPLE DATA (First {n} rows):")
        print(self.df.head(n).to_string())
    
    def detect_issues(self):
        """Detect common data issues"""
        print("\n🔍 DATA QUALITY CHECK:")
        
        issues = []
        
        # Check for duplicate rows
        duplicates = self.df.duplicated().sum()
        if duplicates > 0:
            issues.append(f"⚠️  {duplicates:,} duplicate rows found")
        
        # Check for constant columns
        for col in self.df.columns:
            unique_vals = self.df[col].nunique()
            if unique_vals == 1:
                issues.append(f"⚠️  Column '{col}' has only 1 unique value")
            elif unique_vals == 0:
                issues.append(f"❌ Column '{col}' has no values")
        
        # Check for extreme outliers in numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols[:5]:  # Check first 5 numeric columns
            if self.df[col].std() > self.df[col].mean() * 10:
                issues.append(f"⚠️  Column '{col}' may have outliers")
        
        if issues:
            for issue in issues:
                print(f"   {issue}")
        else:
            print("   ✅ No major issues detected")

# Quick run function
def quick_analysis():
    """Run quick analysis on your dataset"""
    print("🚀 Starting AQI Dataset Analysis...")
    
    explorer = DataExplorer()
    
    # Try to load dataset
    if explorer.load_dataset():
        explorer.show_sample_data(3)
        explorer.analyze_dataset()
        explorer.detect_issues()
        
        print("\n" + "="*60)
        print("✅ ANALYSIS COMPLETE!")
        print("="*60)
        print("\nNext steps:")
        print("1. Review the analysis above")
        print("2. Check datasets/processed/dataset_report.json")
        print("3. Run data preprocessing")
    else:
        print("\n❌ Please place your dataset at: datasets/raw/aqi_data.csv")
        print("   Your dataset should be named 'aqi_data.csv'")

if __name__ == "__main__":
    quick_analysis()