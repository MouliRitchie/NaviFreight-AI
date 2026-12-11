"""Public marine model forecasts, with source/time and no fabricated fallback."""
import json, math, urllib.request, urllib.parse, time
from datetime import datetime, timezone
# Approximate offshore sampling points, not berth or navigation coordinates.
POINTS={'kolkata':(21.5,88.1),'paradip':(20.23,86.8),'vizag':(17.65,83.4),'chennai':(13.1,80.4),'kamarajar':(13.25,80.4),'voc':(8.73,78.3),'cochin':(9.9,76.1),'mangalore':(12.92,74.72),'mormugao':(15.43,73.7),'mumbai':(18.9,72.75),'jnpa':(18.85,72.85),'kandla':(22.85,70.1)}
CACHE={}
SOURCE='https://open-meteo.com/en/docs/marine-weather-api'
def marine(port):
    if port not in POINTS: raise ValueError('Select an Indian port.')
    if port in CACHE and time.monotonic()-CACHE[port][0]<1800: return CACHE[port][1]
    lat,lon=POINTS[port]; url='https://marine-api.open-meteo.com/v1/marine?'+urllib.parse.urlencode({'latitude':lat,'longitude':lon,'hourly':'wave_height,wave_period','forecast_days':2,'timezone':'Asia/Kolkata'})
    with urllib.request.urlopen(url,timeout=10) as r: d=json.load(r)
    h=d['hourly']; now=datetime.now(timezone.utc).astimezone(__import__('zoneinfo').ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%dT%H:%M'); rows=[]
    for date,wave,period in zip(h['time'],h['wave_height'],h['wave_period']):
        if date>=now and wave is not None and math.isfinite(float(wave)):
            rows.append({'time':date,'wave_m':wave,'period_s':period})
    if not rows: raise ValueError('No marine model data at the selected point.')
    result={'source':SOURCE,'fetched_at':datetime.now(timezone.utc).isoformat(),'timezone':'Asia/Kolkata','lat':d.get('latitude',lat),'lon':d.get('longitude',lon),'forecast':rows[:24]}; CACHE[port]=(time.monotonic(),result); return result
