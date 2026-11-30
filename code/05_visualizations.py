"""Generate final visualizations for the data-analysis-only project."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'datasets'; OUT=ROOT/'out'; RES=ROOT/'results'; FIG=ROOT/'figures'
THRESHOLD=35.0

def save(fig,name):
    fig.tight_layout(); fig.savefig(FIG/name,dpi=180,bbox_inches='tight'); plt.close(fig)

def main():
    FIG.mkdir(exist_ok=True)
    df=pd.read_pickle(OUT/'speed.pkl'); sensors=[c for c in df if c!='timestamp']
    s=df[sensors].apply(pd.to_numeric,errors='coerce').replace([np.inf,-np.inf,0],np.nan)
    network=s.mean(axis=1); valid=s.notna().sum(axis=1); cong=s.lt(THRESHOLD).sum(axis=1).div(valid.replace(0,np.nan))*100
    hour=df.timestamp.dt.hour; weekday=df.timestamp.dt.dayofweek<5
    fig,ax=plt.subplots(1,2,figsize=(12,4))
    for mask,label in [(weekday,'Weekdays'),(~weekday,'Weekends')]:
      ax[0].plot(network[mask].groupby(hour[mask]).mean(),marker='o',label=label)
      ax[1].plot(cong[mask].groupby(hour[mask]).mean(),marker='o',label=label)
    ax[0].set(title='Mean traffic speed by hour',xlabel='Hour of day',ylabel='Speed (mph)')
    ax[1].set(title='Congested sensor-reading share by hour',xlabel='Hour of day',ylabel='Readings below 35 mph (%)')
    for a in ax: a.grid(alpha=.25); a.legend(); a.set_xticks(range(0,24,2))
    save(fig,'fig1_traffic_profiles.png')
    share=s.lt(THRESHOLD).sum()/s.notna().sum()*100
    top=share.dropna().nlargest(20).sort_values()
    fig,ax=plt.subplots(figsize=(9,7)); top.plot.barh(ax=ax); ax.set(title='Top 20 congestion hotspots',xlabel='Valid readings below 35 mph (%)',ylabel='METR-LA sensor')
    save(fig,'fig2_congestion_hotspots.png')
    wx=pd.read_csv(DATA/'los_angeles_weather_2012.csv',parse_dates=['datetime']).set_index('datetime')
    daily=wx.resample('D').agg(temperature_c=('temperature_c','mean'),precipitation_mm=('precipitation_mm','sum'),wind_speed_kmh=('wind_speed_kmh','mean'))
    fig,ax=plt.subplots(3,1,figsize=(12,8),sharex=True)
    daily.temperature_c.plot(ax=ax[0]); ax[0].set_ylabel('°C'); ax[0].set_title('Daily mean temperature')
    daily.precipitation_mm.plot(ax=ax[1]); ax[1].set_ylabel('mm'); ax[1].set_title('Daily precipitation')
    daily.wind_speed_kmh.plot(ax=ax[2]); ax[2].set_ylabel('km/h'); ax[2].set_title('Daily mean wind speed'); ax[2].set_xlabel('Date')
    save(fig,'fig3_weather_trends.png')
    m=pd.read_csv(RES/'hourly_traffic_weather_analysis.csv',parse_dates=['datetime'])
    fig,ax=plt.subplots(1,2,figsize=(12,4))
    ax[0].scatter(m.precipitation_mm,m.network_mean_speed_mph,alpha=.35,s=14)
    ax[0].set(title='Hourly precipitation vs traffic speed',xlabel='Precipitation (mm/hour)',ylabel='Network mean speed (mph)')
    ax[1].scatter(m.temperature_c,m.network_mean_speed_mph,alpha=.35,s=14)
    ax[1].set(title='Temperature vs traffic speed',xlabel='Temperature (°C)',ylabel='Network mean speed (mph)')
    for a in ax: a.grid(alpha=.2)
    save(fig,'fig4_weather_traffic_relationships.png')
    rain=m.groupby('is_rainy_hour').agg(mean_speed_mph=('network_mean_speed_mph','mean'),mean_congestion_pct=('congested_reading_share_pct','mean'),hours=('datetime','count'))
    fig,ax=plt.subplots(1,2,figsize=(9,4))
    labels=['Dry','Rainy']; vals=[rain.loc[False,'mean_speed_mph'] if False in rain.index else np.nan,rain.loc[True,'mean_speed_mph'] if True in rain.index else np.nan]
    ax[0].bar(labels,vals); ax[0].set(title='Mean traffic speed: rainy vs dry hours',ylabel='Speed (mph)')
    vals=[rain.loc[False,'mean_congestion_pct'] if False in rain.index else np.nan,rain.loc[True,'mean_congestion_pct'] if True in rain.index else np.nan]
    ax[1].bar(labels,vals); ax[1].set(title='Congestion share: rainy vs dry hours',ylabel='Readings below 35 mph (%)')
    save(fig,'fig5_rainy_dry_comparison.png')
    print('Generated five data-analysis figures.')
if __name__=='__main__': main()
