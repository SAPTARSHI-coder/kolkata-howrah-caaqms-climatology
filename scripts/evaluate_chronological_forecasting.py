"""
Chronological Time-Series Forecasting Benchmark
Evaluates multi-horizon particulate forecasting (H=1h and H=24h) under a strictly chronological
train (2024) -> test (2025) split at Ballygunge, avoiding autocorrelation leakage.
"""
import os
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

def run_benchmark():
    local_data_dir = os.path.join(os.path.dirname(__file__), 'data')
    base_dir = os.environ.get('STATION_DATA_DIR', local_data_dir)
    if not os.path.exists(os.path.join(base_dir, 'BG_2024_MLL.xlsx')):
        base_dir = os.path.join(os.path.dirname(__file__), '../data/Cleaned_Station_Data')
        
    bg_2024 = os.path.join(base_dir, 'BG_2024_MLL.xlsx')
    bg_2025 = os.path.join(base_dir, 'BG_2025_MLL.xlsx')
    
    if not os.path.exists(bg_2024) or not os.path.exists(bg_2025):
        print(f"Ballygunge data not found in {base_dir}")
        return
        
    print("Loading 2024 and 2025 Ballygunge telemetry...")
    df24 = pd.read_excel(bg_2024)
    df25 = pd.read_excel(bg_2025)
    
    # Process each year to hourly
    def process_hourly(df, yr):
        df['DateTime'] = pd.to_datetime(df['DateTime'])
        df = df.set_index('DateTime').sort_index()
        num_cols = [c for c in ['PM2.5', 'AT', 'RH', 'WS', 'BP'] if c in df.columns]
        df_hourly = df[num_cols].resample('1h').mean()
        # Interpolate short gaps up to 3 hours
        df_hourly = df_hourly.interpolate(method='time', limit=3)
        df_hourly['Hour'] = df_hourly.index.hour
        df_hourly['Month'] = df_hourly.index.month
        df_hourly['Year'] = yr
        return df_hourly
        
    h24 = process_hourly(df24, 2024)
    h25 = process_hourly(df25, 2025)
    
    df_all = pd.concat([h24, h25])
    
    # Build lag features
    target_lags = [0, 1, 2, 3, 6, 12, 24]
    for lag in target_lags:
        col_name = 'PM2.5' if lag == 0 else f'PM2.5_lag_{lag}'
        if lag > 0:
            df_all[col_name] = df_all['PM2.5'].shift(lag)
            
    met_cols = ['AT', 'RH', 'WS']
    for mc in met_cols:
        if mc in df_all.columns:
            for lag in [1, 2]:
                df_all[f'{mc}_lag_{lag}'] = df_all[mc].shift(lag)
                
    results = []
    
    for H in [1, 24]:
        # Target is PM2.5 shifted forward by H
        target_col = f'PM2.5_lead_{H}'
        df_all[target_col] = df_all['PM2.5'].shift(-H)
        
        feature_cols = [f'PM2.5_lag_{l}' if l > 0 else 'PM2.5' for l in target_lags] + \
                       [c for c in df_all.columns if any(c.startswith(m) for m in met_cols)] + \
                       ['Hour', 'Month']
        feature_cols = list(dict.fromkeys(feature_cols))
        needed_cols = list(dict.fromkeys(feature_cols + [target_col, 'Year']))
        df_clean = df_all[needed_cols].dropna()
        
        train = df_clean[df_clean['Year'] == 2024]
        test = df_clean[df_clean['Year'] == 2025]
        
        X_tr, y_tr = train[feature_cols], train[target_col]
        X_te, y_te = test[feature_cols], test[target_col]
        
        # 1. Persistence baseline: pred = PM2.5 at time t
        y_pred_pers = test['PM2.5'].values
        r2_pers = r2_score(y_te, y_pred_pers)
        rmse_pers = np.sqrt(mean_squared_error(y_te, y_pred_pers))
        mae_pers = mean_absolute_error(y_te, y_pred_pers)
        results.append({
            'Horizon': f'{H}h',
            'Model': 'Naive Persistence',
            'R2': round(r2_pers, 4),
            'RMSE': round(rmse_pers, 2),
            'MAE': round(mae_pers, 2),
            'Train_N': len(train),
            'Test_N': len(test)
        })
        
        # 2. Ridge linear model
        ridge = Ridge(alpha=10.0)
        ridge.fit(X_tr, y_tr)
        y_pred_ridge = ridge.predict(X_te)
        r2_ridge = r2_score(y_te, y_pred_ridge)
        rmse_ridge = np.sqrt(mean_squared_error(y_te, y_pred_ridge))
        mae_ridge = mean_absolute_error(y_te, y_pred_ridge)
        results.append({
            'Horizon': f'{H}h',
            'Model': 'Ridge Autoregressive',
            'R2': round(r2_ridge, 4),
            'RMSE': round(rmse_ridge, 2),
            'MAE': round(mae_ridge, 2),
            'Train_N': len(train),
            'Test_N': len(test)
        })
        
        # 3. HistGradientBoosting
        hgb = HistGradientBoostingRegressor(max_iter=100, random_state=42)
        hgb.fit(X_tr, y_tr)
        y_pred_hgb = hgb.predict(X_te)
        r2_hgb = r2_score(y_te, y_pred_hgb)
        rmse_hgb = np.sqrt(mean_squared_error(y_te, y_pred_hgb))
        mae_hgb = mean_absolute_error(y_te, y_pred_hgb)
        results.append({
            'Horizon': f'{H}h',
            'Model': 'HistGradientBoosting',
            'R2': round(r2_hgb, 4),
            'RMSE': round(rmse_hgb, 2),
            'MAE': round(mae_hgb, 2),
            'Train_N': len(train),
            'Test_N': len(test)
        })
        
    res_df = pd.DataFrame(results)
    out_csv = os.path.join(os.path.dirname(__file__), '../results/forecasting_benchmark_summary.csv')
    res_df.to_csv(out_csv, index=False)
    print("Chronological Benchmark Results:")
    print(res_df.to_string(index=False))
    print(f"\nSaved benchmark outputs to {out_csv}")

if __name__ == '__main__':
    run_benchmark()
