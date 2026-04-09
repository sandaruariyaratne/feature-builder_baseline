import pandas as pd
import json
import numpy as np

class TransformationLayer:
    def __init__(self, baseline_path="baseline_stats.json"):
        self.baseline_path = baseline_path
        self.baselines = self._load_baselines()

    def _load_baselines(self):
        """Loads the Median and IQR values calculated by the BaselineBuilder."""
        try:
            with open(self.baseline_path, 'r') as f:
                # ✅ Corrected from .dump() to .load()
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️ Warning: {self.baseline_path} not found. Ensure BaselineBuilder has run.")
            return {}
        except Exception as e:
            print(f"❌ Error loading baseline JSON: {e}")
            return {}

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Applies Robust Scaling and Anomaly Weighting to the aggregated features.
        """
        if df.empty:
            return df
        
        # Ensure we are using the most current version of the baseline file
        self.baselines = self._load_baselines()
        
        scaled_df = df.copy()
        
        print(f"Transforming {len(df.columns)} features using Robust Scaling...")

        for col in df.columns:
            if col in self.baselines:
                median = self.baselines[col]['median']
                iqr = self.baselines[col]['iqr']
                
                # 1. Apply Robust Scaling: (x - Median) / IQR
                # This centers your performance data around 0
                scaled_values = (df[col] - median) / iqr
                
                # 2. Apply Anomaly Weighting (The Square Logic)
                # sign(x) ensures that drops in performance stay negative 
                # and spikes stay positive, but both get magnified.
                weighted_values = np.sign(scaled_values) * (scaled_values**2)
                
                scaled_df[col] = weighted_values
            else:
                # If the metric wasn't in the 7-day baseline, we leave it raw
                # but print a warning so you know to rebuild the baseline.
                print(f"⏩ Metric '{col}' not found in baseline. Skipping scaling.")
        
        return scaled_df