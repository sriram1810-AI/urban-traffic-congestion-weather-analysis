"""Build the final descriptive data-analysis report (no predictive models)."""
from pathlib import Path
import json
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parent.parent
RES=ROOT/'results'; FIG=ROOT/'figures'

def load(n): return json.loads((RES/n).read_text(encoding='utf-8'))
def fmt(x,d=2): return '—' if x is None else f'{x:.{d}f}'
def shade(cell, fill='D9EAF7'):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)
def table(doc, caption, headers, rows):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run(caption); r.bold=True; p.paragraph_format.keep_with_next=True
    t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=str(h); shade(c); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for rr in c.paragraphs[0].runs: rr.bold=True
    for row in rows:
        newrow=t.add_row(); trPr=newrow._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
        cells=newrow.cells
        for i,v in enumerate(row):
            cells[i].text=str(v); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for para in cells[i].paragraphs: para.paragraph_format.keep_with_next=True
    # Keep the caption and table together as far as Word pagination permits.
    doc.add_paragraph()
    return t
def figure(doc, filename, caption, width=6.2):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG/filename),width=Inches(width))
    cp=doc.add_paragraph(caption); cp.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in cp.runs: r.italic=True; r.font.size=Pt(9)
def bullet(doc, text): doc.add_paragraph(text,style='List Bullet')

eda=load('metrla_eda.json'); wx=load('weather_eda.json'); tw=load('traffic_weather_analysis.json')
doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.7); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
styles=doc.styles; styles['Normal'].font.name='Aptos'; styles['Normal'].font.size=Pt(10)
for s in ['Heading 1','Heading 2']:
    styles[s].font.name='Aptos Display'

p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('UNDERSTANDING URBAN TRAFFIC CONGESTION PATTERNS AND THEIR RELATIONSHIP WITH WEATHER IN LOS ANGELES'); r.bold=True; r.font.size=Pt(19)
p=doc.add_paragraph('A descriptive data analysis of METR-LA traffic and matching-period hourly weather'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
for line in ['Team / Group: [ENTER TEAM NAME]','Team members: [ENTER NAMES]','Course: [ENTER COURSE NAME]','Instructor: [ENTER INSTRUCTOR NAME]','Submission date: [ENTER DATE]']:
    p=doc.add_paragraph(line); p.alignment=WD_ALIGN_PARAGRAPH.CENTER

doc.add_page_break(); doc.add_heading('Abstract',0)
doc.add_paragraph(
 f"This project examines urban traffic patterns in Los Angeles using {eda['number_of_sensors']} METR-LA traffic sensors recorded at five-minute intervals from {eda['start_timestamp']} to {eda['end_timestamp']}. It combines these observations with {wx['rows']} hourly Open-Meteo historical weather records covering the same calendar period. The analysis is descriptive: it identifies time-of-day and day-of-week patterns, ranks congestion hotspots, summarizes weather conditions, and examines associations between hourly network traffic summaries and weather variables. Weekday evening peak hours have a mean speed of {eda['peak_periods']['weekday_evening_peak']['mean_speed_mph']:.2f} mph and a congestion share of {eda['peak_periods']['weekday_evening_peak']['congestion_pct']:.2f}%. The most congested sensor by the project's threshold-based measure is {eda['top_congestion_hotspots'][0]['sensor_id']}, with {eda['top_congestion_hotspots'][0]['congestion_pct']:.2f}% of valid readings below 35 mph. Rainy hours have a mean network speed of {tw['rain_vs_dry']['rainy_mean_speed_mph']:.2f} mph compared with {tw['rain_vs_dry']['dry_mean_speed_mph']:.2f} mph in dry hours. These are observational comparisons, not causal estimates. The findings are limited by the use of one gridded weather point and the short study period."
)

doc.add_heading('1. Introduction',1)
doc.add_paragraph('Urban traffic congestion varies across time and location. Descriptive analysis can reveal recurring peak periods, locations with frequent low speeds, and possible relationships between traffic conditions and weather. This project focuses on describing those patterns rather than predicting future traffic or training machine-learning models.')
doc.add_heading('1.1 Aim and objectives',2)
for x in ['Describe traffic speed and congestion patterns by hour, weekday/weekend and day of week.','Identify sensor locations with the highest frequency of speeds below the defined congestion threshold.','Summarize hourly weather conditions over the same study period.','Explore whether hourly traffic summaries vary with rainfall and other weather variables.','Present evidence-based observations while distinguishing association from causation.']: bullet(doc,x)
doc.add_heading('1.2 Research questions',2)
for x in ['How do traffic speeds and congestion shares vary by time of day and day of week?','Which METR-LA sensors show the highest congestion frequency?','What weather conditions occurred during the traffic observation period?','How do hourly traffic summaries differ across weather conditions, and which weather variables show monotonic associations?']: bullet(doc,x)

doc.add_page_break(); doc.add_heading('2. Data sources and study coverage',1)
table(doc,'Table 1. Datasets used in the analysis',['Dataset','Coverage and resolution','Role'],[
 ['METR-LA traffic',f"{eda['number_of_sensors']} sensors; {eda['number_of_timestamps']:,} five-minute timestamps; 2012-03-01 to 2012-06-27",'Traffic patterns and sensor hotspot analysis'],
 ['Open-Meteo historical weather',f"{wx['rows']:,} hourly rows; 2012-03-01 00:00 to 2012-06-27 23:00",'Weather summaries and traffic-weather association analysis']])
doc.add_paragraph('The weather file represents a single gridded point at approximately 34.059753° N, 118.2375° W and 91 m elevation. Open-Meteo historical data is reanalysis, not a direct measurement at each traffic sensor. The weather and traffic records cover the same calendar period. Traffic timestamps are five-minute local-clock timestamps; weather timestamps are hourly local-clock values. Traffic observations are aggregated to hourly summaries and joined to weather on the exact hourly timestamp.')
doc.add_heading('2.1 Variables and units',2)
table(doc,'Table 2. Weather variables and reported units',['Variable','Unit'],[['2 m temperature','°C'],['Relative humidity','%'],['Dew point','°C'],['Precipitation','mm per hour'],['10 m wind speed','km/h'],['Wind direction','degrees'],['Mean sea-level pressure','hPa'],['Cloud cover','%']])

doc.add_heading('3. Data preparation and methodology',1)
for x in ['Traffic timestamps were parsed, sorted and checked for duplicates. The dataset contains 207 sensor columns and 34,272 five-minute records.','Non-finite traffic readings were treated as missing. Zero traffic speeds are treated as missing sensor dropouts in the existing METR-LA preparation convention; this assumption is stated because it affects summaries.','Congestion is operationally defined as a valid sensor speed below 35 mph. This is an analytical threshold used consistently in this report, not a universal legal or engineering definition.','For network summaries, valid sensor readings are aggregated across sensors. Hourly mean speed is computed from the valid traffic readings in each hour. Congestion share is the percentage of valid sensor readings below 35 mph.','Weather data was checked for required columns, missing values, duplicate timestamps and date coverage. The weather series contains 2,856 hourly records and no missing values in the eight analyzed variables.','Weather and traffic are aligned by exact local-clock hour after aggregating traffic from five-minute to hourly summaries. The resulting joined dataset contains the matched hourly observations.','Rainy hours are defined as hours with precipitation greater than 0 mm. Spearman rank correlations are used as descriptive measures of monotonic association.']: bullet(doc,x)
doc.add_paragraph('No forecasting, prediction, machine-learning training or causal identification is performed in this project. Statistical significance values, where reported in the machine-readable results, should be interpreted cautiously because hourly observations are temporally dependent and daily/weekly patterns may confound simple associations.')

doc.add_heading('4. Traffic analysis results',1)
peaks=eda['peak_periods']
table(doc,'Table 3. Weekday peak and off-peak summary',['Period','Mean speed (mph)','Congestion share (%)'],[
 ['Morning peak (07:00–09:59)',fmt(peaks['weekday_morning_peak']['mean_speed_mph']),fmt(peaks['weekday_morning_peak']['congestion_pct'])],
 ['Evening peak (16:00–19:59)',fmt(peaks['weekday_evening_peak']['mean_speed_mph']),fmt(peaks['weekday_evening_peak']['congestion_pct'])],
 ['Off-peak (00:00–05:59 and 22:00–23:59)',fmt(peaks['weekday_off_peak']['mean_speed_mph']),fmt(peaks['weekday_off_peak']['congestion_pct'])]])
doc.add_paragraph('The weekday evening period has the lowest mean speed and highest congestion share among the three defined periods. The morning peak is also substantially more congested than the selected off-peak hours. These time windows were defined before interpreting the results and are summarized across the available study period.')
figure(doc,'fig1_traffic_profiles.png','Figure 1. Hourly mean traffic speed and share of valid readings below 35 mph, comparing weekdays and weekends.')
doc.add_heading('4.1 Day-of-week patterns',2)
days=eda['day_of_week_speed_mph']; cong=eda['day_of_week_congestion_pct']
table(doc,'Table 4. Mean traffic speed and congestion share by day',['Day','Mean speed (mph)','Congestion share (%)'],[[d,fmt(days[d]),fmt(cong[d])] for d in days])
doc.add_paragraph(f"Across the days of week, {max(days,key=days.get)} has the highest mean speed ({max(days.values()):.2f} mph), while {min(days,key=days.get)} has the lowest ({min(days.values()):.2f} mph). The day-level differences describe this four-month sample and should not be generalized to all years without additional data.")
doc.add_heading('4.2 Congestion hotspots',2)
hot=eda['top_congestion_hotspots'][:10]
table(doc,'Table 5. Ten sensors with the highest congestion share',['Rank','Sensor ID','Mean speed (mph)','Readings below 35 mph (%)'],[[i+1,x['sensor_id'],fmt(x['mean_speed_mph']),fmt(x['congestion_pct'])] for i,x in enumerate(hot)])
doc.add_paragraph(f"Sensor {hot[0]['sensor_id']} ranks first, with {hot[0]['congestion_pct']:.2f}% of its valid readings below 35 mph and a mean speed of {hot[0]['mean_speed_mph']:.2f} mph. Sensor identifiers are retained as supplied by METR-LA; this report does not assign street names without a verified sensor-location lookup.")
figure(doc,'fig2_congestion_hotspots.png','Figure 2. Twenty sensors ranked by the percentage of valid readings below 35 mph.')

doc.add_heading('5. Weather analysis results',1)
desc=wx['descriptive_statistics']
rows=[]
for col,label,unit in [('temperature_c','Temperature','°C'),('relative_humidity_pct','Relative humidity','%'),('dew_point_c','Dew point','°C'),('precipitation_mm','Hourly precipitation','mm'),('wind_speed_kmh','Wind speed','km/h'),('pressure_hpa','Mean sea-level pressure','hPa'),('cloud_cover_pct','Cloud cover','%')]:
    z=desc[col]; rows.append([label,unit,fmt(z.get('mean')),fmt(z.get('min')),fmt(z.get('max'))])
table(doc,'Table 6. Weather descriptive statistics',['Variable','Unit','Mean','Minimum','Maximum'],rows)
doc.add_paragraph(f"The weather series contains {wx['rainy_hours']} rainy hours and {wx['dry_hours']} dry hours, with total recorded precipitation of {wx['total_precipitation_mm']:.2f} mm across the period. These statistics describe the selected reanalysis grid point, not every road segment in Los Angeles.")
figure(doc,'fig3_weather_trends.png','Figure 3. Daily temperature, precipitation and wind-speed summaries for the matching 2012 period.')

doc.add_heading('6. Traffic and weather relationship analysis',1)
r=tw['rain_vs_dry']
table(doc,'Table 7. Hourly network traffic summaries during rainy and dry hours',['Condition','Hours','Mean speed (mph)','Mean congestion share (%)'],[
 ['Dry',r['dry_hours'],fmt(r['dry_mean_speed_mph']),fmt(r['dry_mean_congestion_share_pct'])],['Rainy',r['rainy_hours'],fmt(r['rainy_mean_speed_mph']),fmt(r['rainy_mean_congestion_share_pct'])]])
doc.add_paragraph(f"In the matched hourly sample, rainy hours have a mean network speed {abs(r['difference_rainy_minus_dry_mph']):.2f} mph {'lower' if r['difference_rainy_minus_dry_mph']<0 else 'higher'} than dry hours. However, the mean congestion share is {r['rainy_mean_congestion_share_pct']:.2f}% in rainy hours and {r['dry_mean_congestion_share_pct']:.2f}% in dry hours. The differing directions of these summaries show why a single rainy-versus-dry comparison should not be interpreted as a simple causal effect. The number of rainy hours is also much smaller than the number of dry hours.")
figure(doc,'fig4_weather_traffic_relationships.png','Figure 4. Hourly network mean speed plotted against precipitation and temperature.')
figure(doc,'fig5_rainy_dry_comparison.png','Figure 5. Mean speed and congestion share in rainy versus dry hours.')
doc.add_heading('6.1 Rank associations',2)
rows=[]
for col,v in tw['spearman_associations'].items():
    rows.append([col.replace('_',' '),fmt(v['spearman_weather_vs_mean_speed_rho'],3),fmt(v['spearman_weather_vs_congestion_rho'],3),v['n_hours']])
table(doc,'Table 8. Spearman rank associations between weather variables and hourly traffic summaries',['Weather variable','ρ with mean speed','ρ with congestion share','Matched hours'],rows)
doc.add_paragraph('These are unadjusted rank associations. For example, temperature and wind speed show negative rank associations with mean speed in this sample, while humidity shows a positive association. Such results may reflect shared time-of-day or seasonal patterns rather than a direct weather relationship. A follow-up analysis controlling for hour, day and seasonal structure would be needed before making stronger claims. P-values are not used as proof of causality.')

doc.add_heading('7. Discussion',1)
doc.add_paragraph('The traffic analysis identifies pronounced weekday peak periods and substantial sensor-level variation. Evening weekday hours show the strongest congestion among the selected periods, while a small group of sensors records low speeds frequently. The weather series is temporally aligned with traffic and allows descriptive comparison at the hourly level. However, the rainy/dry summaries do not show a consistent simple pattern across mean speed and congestion share. Unadjusted correlations also may be confounded by recurring temporal patterns. Therefore, the strongest conclusions are the traffic timing and hotspot observations; the weather results should be treated as exploratory associations.')

doc.add_heading('8. Limitations',1)
for x in ['The study covers approximately four months in 2012 and may not represent other seasons or current traffic conditions.','The weather dataset is a single gridded reanalysis point, not road-level observations for all 207 sensors.','Traffic is aggregated from five-minute readings to hourly network summaries for weather alignment, which can hide short-lived congestion events and spatial variation.','The weather export contains local-clock timestamps without per-row UTC offsets. The project aligns timestamps by the supplied local clock; daylight-saving transition semantics cannot be reconstructed conclusively from the file alone.','The 35 mph congestion threshold is an operational project definition. Results may change under another threshold.','Spearman correlations and rainy/dry group comparisons are observational and unadjusted for all potential confounders. Hourly observations are temporally dependent.','METR-LA dataset redistribution/licensing terms should be confirmed independently; the DCRNN repository software licence does not automatically license the separate dataset.','The original Open-Meteo export did not preserve the exact API request URL and model selector. Retain these details in future downloads for complete reproducibility.']: bullet(doc,x)

doc.add_heading('9. Conclusion',1)
doc.add_paragraph(f"This descriptive study analyzes {eda['number_of_sensors']} METR-LA sensors and matching-period hourly weather in Los Angeles. It finds lower weekday speeds and higher congestion shares during the defined morning and evening peak windows, with the evening peak showing the strongest congestion. Sensor {hot[0]['sensor_id']} has the highest congestion share in the sensor ranking. Weather observations are successfully aligned to the same 2012 period, but the observed rainy/dry and rank-correlation patterns do not establish a causal weather effect. The project therefore provides evidence-based traffic and weather observations while clearly identifying the spatial, temporal and methodological limits of the data.")

doc.add_page_break(); doc.add_heading('10. Team contribution statement',1)
doc.add_paragraph('Complete this section with the actual team information before submission. Do not leave placeholders in the submitted copy.')
table(doc,'Table 9. Team member contributions',['Team member','Contribution'],[['[Enter member name]','[Enter actual contribution; add rows for all team members]']])

doc.add_heading('References',1)
refs=[
'Open-Meteo. Historical Weather API documentation. https://open-meteo.com/en/docs/historical-weather-api (accessed 29 November 2026).',
'Open-Meteo. Historical API specification and licensing information. https://github.com/open-meteo/open-meteo/blob/main/openapi/historical-weather.yml (accessed 29 November 2026).',
'Li, Y., Yu, R., Shahabi, C., & Liu, Y. (2018). Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting. International Conference on Learning Representations. https://arxiv.org/abs/1707.01926. (Background on METR-LA and traffic sensor data; this project does not implement DCRNN.)',
'Verma, A., et al. (2018). Spatio-Temporal Graph Convolutional Networks: A Deep Learning Framework for Traffic Forecasting. IJCAI. https://www.ijcai.org/proceedings/2018/0505.pdf. (Related traffic-data literature; no model is implemented in this project.)'
]
for x in refs: doc.add_paragraph(x,style='List Number')

out=ROOT/'Traffic_Congestion_Research_Paper.docx'; doc.save(out)
print('Built',out)
