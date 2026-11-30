"""Descriptive association analysis; no forecasting or machine-learning models."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, mannwhitneyu

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'datasets'; OUT=ROOT/'out'; RES=ROOT/'results'
THRESHOLD=35.0

def num(x):
    if pd.isna(x): return None
    x=float(x)
    return x if np.isfinite(x) else None

def main():
    RES.mkdir(exist_ok=True)
    traffic=pd.read_pickle(OUT/'speed.pkl')
    sensors=[c for c in traffic.columns if c!='timestamp']
    traffic['timestamp']=pd.to_datetime(traffic.timestamp)
    values=traffic[sensors].apply(pd.to_numeric,errors='coerce').replace([np.inf,-np.inf,0],np.nan)
    # Aggregate all available sensor readings into hourly network summaries.
    long=traffic[['timestamp']].join(values)
    long=long.set_index('timestamp')
    hourly_speed=long.resample('h').mean().mean(axis=1)
    hourly_valid=long.resample('h').count().sum(axis=1)
    hourly_congested=(long.lt(THRESHOLD)).resample('h').sum().sum(axis=1)
    hourly_congestion=(hourly_congested/hourly_valid.replace(0,np.nan))*100
    t=pd.DataFrame({'datetime':hourly_speed.index,'network_mean_speed_mph':hourly_speed.values,
                    'congested_reading_share_pct':hourly_congestion.values,'valid_sensor_readings':hourly_valid.values})
    w=pd.read_csv(DATA/'los_angeles_weather_2012.csv',parse_dates=['datetime'])
    if w.datetime.duplicated().any(): raise ValueError('Duplicate weather timestamps; cannot align safely')
    merged=t.merge(w,on='datetime',how='inner',validate='one_to_one')
    if len(merged)!=len(w): raise ValueError(f'Only {len(merged)} of {len(w)} weather hours matched traffic; inspect timestamp coverage')
    merged['is_rainy_hour']=merged.precipitation_mm>0
    # Descriptive group comparison. No causal claim; hourly observations are temporally dependent.
    rainy=merged.loc[merged.is_rainy_hour,'network_mean_speed_mph'].dropna()
    dry=merged.loc[~merged.is_rainy_hour,'network_mean_speed_mph'].dropna()
    group={'rainy_hours':int(len(rainy)),'dry_hours':int(len(dry)),
      'rainy_mean_speed_mph':num(rainy.mean()),'dry_mean_speed_mph':num(dry.mean()),
      'difference_rainy_minus_dry_mph':num(rainy.mean()-dry.mean()) if len(rainy) and len(dry) else None,
      'rainy_mean_congestion_share_pct':num(merged.loc[merged.is_rainy_hour,'congested_reading_share_pct'].mean()),
      'dry_mean_congestion_share_pct':num(merged.loc[~merged.is_rainy_hour,'congested_reading_share_pct'].mean())}
    tests={}
    for col in ['temperature_c','relative_humidity_pct','dew_point_c','precipitation_mm','wind_speed_kmh','pressure_hpa','cloud_cover_pct']:
      sub=merged[[col,'network_mean_speed_mph','congested_reading_share_pct']].dropna()
      if len(sub)>2:
        a=spearmanr(sub[col],sub.network_mean_speed_mph)
        b=spearmanr(sub[col],sub.congested_reading_share_pct)
        tests[col]={'spearman_weather_vs_mean_speed_rho':num(a.statistic),'p_value_speed':num(a.pvalue),
                    'spearman_weather_vs_congestion_rho':num(b.statistic),'p_value_congestion':num(b.pvalue),'n_hours':int(len(sub))}
    # Hour-of-day stratification helps reveal whether simple correlations reflect daily cycles.
    merged['hour']=merged.datetime.dt.hour
    by_hour=merged.groupby('hour').agg(mean_speed_mph=('network_mean_speed_mph','mean'),
       mean_congestion_share_pct=('congested_reading_share_pct','mean'),
       mean_precipitation_mm=('precipitation_mm','mean'),hours=('datetime','count')).reset_index()
    by_hour.to_csv(RES/'traffic_weather_hour_of_day.csv',index=False)
    merged.to_csv(RES/'hourly_traffic_weather_analysis.csv',index=False)
    summary={'analysis_type':'descriptive observational association; no predictive model or causal inference',
      'traffic_hourly_rows':len(t),'weather_hourly_rows':len(w),'matched_hourly_rows':len(merged),
      'matched_start':str(merged.datetime.min()),'matched_end':str(merged.datetime.max()),
      'traffic_aggregation':'Mean of valid sensor readings per hour across the 207 METR-LA sensors',
      'congestion_definition':f'Valid sensor readings below {THRESHOLD} mph',
      'rain_vs_dry':group,'spearman_associations':tests,
      'caveats':['Weather is one gridded reanalysis point, not sensor-specific road weather.',
        'Hourly observations are temporally dependent; p-values are descriptive and should not be interpreted as independent-sample causal evidence.',
        'Traffic and weather timestamps are naive local-clock values; merge is exact by local clock hour.',
        'Associations do not establish that weather causes traffic congestion.']}
    (RES/'traffic_weather_analysis.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print('Matched traffic-weather analysis:',len(merged),'hours')
    print('Rain/dry comparison:',group)
    print('Spearman:',tests)
if __name__=='__main__': main()
