# Standalone Verification Script for Criteria Pollutants & ML Benchmarks
import os, glob
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error

base_dir = os.environ.get('STATION_DATA_DIR', os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../02_PROCESSED_DATA/Cleaned_Station_Data')))
if not os.path.exists(base_dir):
    base_dir = os.path.join(os.path.dirname(__file__), '../data/Cleaned_Station_Data')
files = sorted(glob.glob(os.path.join(base_dir, '*_2024_MLL.xlsx')))

results = []
for f in files:
    stn = os.path.basename(f).replace('_2024_MLL.xlsx', '')
    df = pd.read_excel(f)
    pm25_mean = df['PM2.5'].mean() if 'PM2.5' in df.columns else np.nan
    pm10_mean = df['PM10'].mean() if 'PM10' in df.columns else np.nan
    no2_mean = df['NO2'].mean() if 'NO2' in df.columns else np.nan
    so2_mean = df['SO2'].mean() if 'SO2' in df.columns else np.nan
    
    # ML model proof
    cols = [c for c in ['PM2.5', 'PM10', 'NO2', 'SO2', 'AT', 'RH', 'WS', 'BP'] if c in df.columns]
    df_clean = df[cols].dropna()
    if len(df_clean) > 100:
        X = df_clean.drop(columns=['PM2.5'])
        y = df_clean['PM2.5']
        rf = RandomForestRegressor(n_estimators=100, random_state=42)
        rf.fit(X[:int(len(X)*0.8)], y[:int(len(y)*0.8)])
        preds = rf.predict(X[int(len(X)*0.8):])
        r2 = r2_score(y[int(len(y)*0.8):], preds)
    else:
        r2 = np.nan
        
    results.append({'Station': stn, 'PM2.5_mean': round(pm25_mean,2), 'PM10_mean': round(pm10_mean,2), 'NO2_mean': round(no2_mean,2), 'RF_R2': round(r2,3)})

df_res = pd.DataFrame(results)
out_csv = os.path.join(os.path.dirname(__file__), '../results/climatology_verification_results.csv')
df_res.to_csv(out_csv, index=False)
print('Climatology Verification Executed Successfully. Output saved to:', out_csv)
