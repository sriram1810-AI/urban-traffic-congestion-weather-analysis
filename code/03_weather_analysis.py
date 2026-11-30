"""Descriptive analysis of matching-period Los Angeles hourly weather."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'datasets'; RES=ROOT/'results'; FIG=ROOT/'figures'

def clean(v):
    if isinstance(v, dict): return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v, list): return [clean(x) for x in v]
    if isinstance(v, (np.integer,)): return int(v)
    if isinstance(v, (np.floating, float)): return None if not np.isfinite(v) else float(v)
    return v

def main():
    RES.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
    f=DATA/'los_angeles_weather_2012.csv'
    w=pd.read_csv(f,parse_dates=['datetime']).sort_values('datetime')
    expected=['temperature_c','relative_humidity_pct','dew_point_c','precipitation_mm','wind_speed_kmh','wind_direction_deg','pressure_hpa','cloud_cover_pct']
    missing=[c for c in expected if c not in w]
    if missing: raise ValueError(f'Missing weather fields: {missing}')
    if w.datetime.isna().any() or w.datetime.duplicated().any(): raise ValueError('Invalid or duplicate weather timestamps')
    if not w.datetime.is_monotonic_increasing: raise ValueError('Weather timestamps are not ordered')
    stats=w[expected].describe().round(4)
    daily=w.set_index('datetime').resample('D').agg(
        temperature_c=('temperature_c','mean'), precipitation_mm=('precipitation_mm','sum'),
        wind_speed_kmh=('wind_speed_kmh','mean'), relative_humidity_pct=('relative_humidity_pct','mean'))
    fig,ax=plt.subplots(3,1,figsize=(12,8),sharex=True)
    daily.temperature_c.plot(ax=ax[0]); ax[0].set_ylabel('°C'); ax[0].set_title('Daily mean temperature')
    daily.precipitation_mm.plot(ax=ax[1]); ax[1].set_ylabel('mm'); ax[1].set_title('Daily precipitation total')
    daily.wind_speed_kmh.plot(ax=ax[2]); ax[2].set_ylabel('km/h'); ax[2].set_title('Daily mean wind speed'); ax[2].set_xlabel('Date')
    fig.tight_layout(); fig.savefig(FIG/'fig3_weather_trends.png',dpi=180,bbox_inches='tight'); plt.close(fig)
    out={'dataset':'Open-Meteo Historical Weather API (ERA5 reanalysis)','rows':len(w),
      'start':str(w.datetime.min()),'end':str(w.datetime.max()),'columns':expected,
      'missing_values':w[expected].isna().sum().astype(int).to_dict(),
      'descriptive_statistics':stats.to_dict(),
      'rainy_hours':int((w.precipitation_mm>0).sum()),'dry_hours':int((w.precipitation_mm==0).sum()),
      'total_precipitation_mm':float(w.precipitation_mm.sum()),
      'location':{'latitude':34.059753,'longitude':-118.2375,'elevation_m':91,'timezone':'America/Los_Angeles'},
      'interpretation':'Single-point gridded reanalysis; not direct observations at each traffic sensor.'}
    (RES/'weather_eda.json').write_text(json.dumps(clean(out),indent=2),encoding='utf-8')
    daily.reset_index().to_csv(RES/'weather_daily_summary.csv',index=False)
    print(f'Weather EDA complete: {len(w)} hourly rows; {out["rainy_hours"]} rainy hours')
if __name__=='__main__': main()
