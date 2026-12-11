"""Deterministic screening and scenario cost calculations; no simulated data."""
import math
from pathlib import Path
import pandas as pd
DATA=Path(__file__).resolve().parent/'data'
def number(p,key,minimum=0,maximum=1e12,positive=False):
    try: v=float(p[key])
    except (KeyError,ValueError,TypeError): raise ValueError(f'Enter a numeric {key}.')
    if not math.isfinite(v) or not minimum<=v<=maximum or (positive and v<=0): raise ValueError(f'{key} outside valid range.')
    return v

def screen(p):
    """Compare user-confirmed ship particulars against both-port limits. Unknown is not pass."""
    cargo=number(p,'cargo_t',positive=True); capacity=number(p,'capacity_t',positive=True); dwt=number(p,'dwt_t',positive=True)
    loa=number(p,'loa_m',positive=True); beam=number(p,'beam_m',positive=True); draft=number(p,'draft_m',positive=True)
    if capacity>dwt: raise ValueError('Cargo capacity cannot exceed deadweight.')
    reasons=[]
    if cargo>capacity: reasons.append('Cargo exceeds stated usable cargo capacity')
    for side in ('origin','destination'):
        for k,v in [('loa',loa),('beam',beam),('draft',draft)]:
            if v>number(p,f'{side}_{k}',positive=True): reasons.append(f'{side}: {k} exceeds entered limit')
        if dwt>number(p,f'{side}_dwt',positive=True): reasons.append(f'{side}: deadweight exceeds entered limit')
    if p.get('cargo_confirmed') is not True: reasons.append('Cargo handling compatibility not confirmed at both ports')
    return {'status':'Does not pass screening' if reasons else 'Passes entered dimensional screening','reasons':reasons,'note':'User-entered particulars and limits only. No availability, tide, under-keel clearance or operational approval verified.'}

def compare(p):
    cargo=number(p,'cargo_t',positive=True); deadline=number(p,'deadline_days',positive=True)
    options=p.get('options');
    if not isinstance(options,list) or not 1<=len(options)<=10: raise ValueError('Provide 1–10 scenarios.')
    rows=[]
    for x in options:
        name=str(x.get('name','')).strip()[:100];
        if not name: raise ValueError('Enter a scenario name.')
        rate=number(x,'hire_usd_day'); transit=number(x,'transit_days',positive=True); waiting=number(x,'waiting_days'); port_days=number(x,'port_days'); start=number(x,'start_delay_days'); fuel=number(x,'fuel_t_day'); idle_fuel=number(x,'port_fuel_t_day'); fuel_rate=number(x,'fuel_usd_t'); charges=number(x,'port_charges_usd'); holding=number(x,'holding_usd_day');
        arrival=start+transit+waiting+port_days; cost=rate*(transit+waiting+port_days)+fuel_rate*(fuel*transit+idle_fuel*(waiting+port_days))+charges+holding*start
        dwt=number(x,'dwt_t',positive=True) if 'dwt_t' in x else None
        capacity=number(x,'capacity_t',positive=True) if 'capacity_t' in x else None
        fits=(capacity is not None and dwt is not None and cargo<=capacity<=dwt) if ('dwt_t' in x or 'capacity_t' in x) else True
        rows.append({'name':name,'class':classify(dwt) if dwt is not None else 'Not supplied','capacity_fits':fits,'cost_usd':round(cost,2),'usd_t':round(cost/cargo,2),'days':round(arrival,2),'deadline_met':arrival<=deadline,'dimensions_confirmed':x.get('dimensions_confirmed') is True,'eligible':arrival<=deadline and fits and x.get('dimensions_confirmed') is True})
    rows.sort(key=lambda x:(not x['eligible'],x['cost_usd']))
    return {'options':rows,'recommendation':next((x['name'] for x in rows if x['eligible']),None),'note':'Ranks user-entered time-charter cost scenarios by cost, deadline, capacity (when supplied) and confirmation, not predictions or bookable vessels. Fuel consumption, route duration, waiting, hire, port charges and availability must be confirmed. Do not add voyage freight to time-charter cost.'}


def classify(dwt):
    if dwt<10000: return 'Below reference range'
    if dwt<40000: return 'Handysize'
    if dwt<65000: return 'Handymax'
    if dwt<100000: return 'Panamax'
    return 'Capesize'

def voyage_cost(p):
    """Distance/speed and entered commercial values; no invented defaults."""
    distance=number(p,'distance_nm',positive=True); speed=number(p,'speed_kn',minimum=1,maximum=35)
    cargo=number(p,'cargo_t',positive=True); dwt=number(p,'dwt_t',positive=True); capacity=number(p,'capacity_t',positive=True)
    if cargo>capacity or capacity>dwt: raise ValueError('Cargo must fit usable capacity, which cannot exceed DWT.')
    sailing=distance/(24*speed); wait=number(p,'waiting_days'); port=number(p,'port_days'); hire=number(p,'hire_usd_day'); fuel=number(p,'fuel_t_day'); idle=number(p,'port_fuel_t_day'); price=number(p,'fuel_usd_t'); charges=number(p,'port_charges_usd'); uncertainty=number(p,'extra_wait_days'); source=str(p.get('input_source','')).strip()
    if not 1<=len(source)<=500: raise ValueError('Enter the source/date or assumption basis for your inputs.')
    hire_cost=hire*(sailing+wait+port); fuel_cost=price*(fuel*sailing+idle*(wait+port)); total=hire_cost+fuel_cost+charges; extra=uncertainty*(hire+idle*price)
    return {'vessel_class':classify(dwt),'sailing_days':round(sailing,3),'total_days':round(sailing+wait+port,3),'hire_usd':round(hire_cost,2),'fuel_usd':round(fuel_cost,2),'charges_usd':round(charges,2),'total_usd':round(total,2),'usd_t':round(total/cargo,2),'extra_wait_cost_usd':round(extra,2),'stress_total_usd':round(total+extra,2),'input_source':source,'note':'Time-charter scenario estimate, not a freight quote. Distance must include applicable route and positioning legs; add all relevant port/canal/other charges. Waiting time is a user assumption; no automatic clearance or booking.'}


def delay_cost(p):
    """User-entered extra waiting cost, not a waiting-time prediction."""
    days=number(p,'waiting_days'); hire=number(p,'hire_usd_day'); idle=number(p,'port_fuel_t_day'); price=number(p,'fuel_usd_t')
    daily=hire+idle*price
    return {'waiting_days':days,'daily_usd':round(daily,2),'cost_usd':round(days*daily,2)}
