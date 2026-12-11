"""Read source-labelled snapshots. Missing values remain null."""
from pathlib import Path
import json
import pandas as pd
DATA=Path(__file__).resolve().parent/'data'
PORT_NAMES={'kandla':'Deendayal (Kandla)','mumbai':'Mumbai','jnpa':'JNPA (Nhava Sheva)','mormugao':'Mormugao','mangalore':'New Mangalore','cochin':'Cochin','voc':'V.O. Chidambaranar (Tuticorin)','kamarajar':'Kamarajar (Ennore)','chennai':'Chennai','vizag':'Visakhapatnam','paradip':'Paradip','kolkata':'Kolkata / Haldia'}
def read(name): return json.loads((DATA/name).read_text())
def records(df): return json.loads(df.to_json(orient='records'))
def refs(): return read('freight_observations.json')
def outlook(group):
    d=read('hybrid_outlook.json')[group]
    # Descriptive residual quantiles from the saved chronological held-out predictions.
    # Not a calibrated prediction interval; omit when historical evaluation is unavailable.
    path=DATA.parent/'results'/'hybrid_rolling_predictions.csv'
    if path.is_file():
        rows=pd.read_csv(path); rows=rows[rows.series==group]
        for h,forecast in enumerate(d['forecast'],1):
            g=rows[rows.horizon==h]; residual=(g.actual-g.selected).dropna()
            if len(residual)>=20:
                lo,hi=residual.quantile([.1,.9]); forecast['error_low']=round(max(0,forecast['value']+lo),2); forecast['error_high']=round(max(0,forecast['value']+hi),2)
    return d

def traffic(port):
    if port not in PORT_NAMES: raise ValueError('Select a supported port')
    group='mumbai' if port=='jnpa' else port
    result=read('activity_forecasts.json')[group]
    result={**result,'outlook':outlook(group),'group_label':'Mumbai + JNPA combined' if group=='mumbai' else 'Kolkata + Haldia combined' if group=='kolkata' else PORT_NAMES[port],'source':'https://portwatch.imf.org/','detention':read('detention_benchmarks.json').get(port,[])}
    monthly=pd.read_csv(DATA/'monthly_cargo.csv'); result['monthly']=records(monthly[(monthly.port==port)&monthly.month.str.startswith('2026')].sort_values('month'))
    a=pd.read_csv(DATA/'india_12_ports_live_marine_wind.csv'); result['weather_snapshot']=records(a[a.port==PORT_NAMES[port]])
    return result

def references():
    return {'freight':refs(),'berths':records(pd.read_csv(DATA/'berth_reference.csv')),'classes':records(pd.read_csv(DATA/'verified_vessel_classes.csv')),'import_outlook':outlook('imports'),'fuel':records(pd.read_csv(DATA/'bunker_fuel_prices.csv')),'turnaround':records(pd.read_csv(DATA/'india_major_ports_turnaround_2021_2026.csv')),'traffic_groups':len(read('activity_forecasts.json'))}
