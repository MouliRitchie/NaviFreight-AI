"""Generate real figures from persisted test predictions and source records."""
from pathlib import Path
import json, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
G=ROOT/'graphs'; G.mkdir(exist_ok=True)
D=ROOT/'data'; R=ROOT/'results'
def save(fig,name):
    fig.tight_layout(); fig.savefig(G/name,dpi=150,bbox_inches='tight'); plt.close(fig)
def generate():
    p=pd.read_csv(R/'traffic_test_predictions.csv',parse_dates=['date']); m=pd.read_csv(R/'traffic_metrics.csv'); d=pd.read_csv(D/'activity_clean.csv',parse_dates=['date']); f=json.loads((D/'activity_forecasts.json').read_text())
    for key,g in p.groupby('port'):
        fig,ax=plt.subplots(figsize=(9,4)); ax.plot(g.date,g.actual,label='Actual',lw=1.8); ax.plot(g.date,g.selected,label='Selected prediction',ls='--'); ax.plot(g.date,g.baseline,label='4-week mean',alpha=.65); ax.set(title=f'{key} | chronological held-out one-week test',ylabel='Dry-bulk calls / week'); ax.legend(); save(fig,f'test_{key}.png')
        a=pd.DataFrame(f[key]['history']); b=pd.DataFrame(f[key]['forecast']); fig,ax=plt.subplots(figsize=(8,3.6)); ax.plot(pd.to_datetime(a.date),a.calls,label='Observed estimates'); ab=pd.concat([a.tail(1),b]); ax.plot(pd.to_datetime(ab.date),ab.calls,'--o',label='Recursive forecast'); ax.set(title=f'{key} | four-week traffic outlook',ylabel='Calls / week'); ax.legend(); save(fig,f'forecast_{key}.png')
    fig,ax=plt.subplots(figsize=(10,5)); m.set_index('port')[['test_rf_mae','test_baseline_mae']].plot.bar(ax=ax); ax.set(title='Held-out model comparison (lower is better)',ylabel='MAE, calls / week',xlabel='Port group'); save(fig,'model_comparison.png')
    fig,ax=plt.subplots(figsize=(10,4)); m.set_index('port')[['train_rows','validation_rows','test_rows']].plot.bar(stacked=True,ax=ax); ax.set(title='Chronological split: supervised weekly rows',ylabel='Rows'); save(fig,'training_split.png')
    fig,ax=plt.subplots(figsize=(10,4)); d.groupby('port').portcalls_dry_bulk.sum().sort_values().plot.barh(ax=ax); ax.set(title='Historical estimated dry-bulk calls, 2019–2026',xlabel='Calls'); save(fig,'traffic_eda.png')
    fig,ax=plt.subplots(figsize=(9,4)); z=pd.read_csv(D/'india_major_ports_turnaround_2021_2026.csv'); z=z[~z.port.str.contains('Average')]; z.set_index('port').fy_2025_26_hrs.sort_values().plot.barh(ax=ax); ax.set(title='Reported FY 2025–26 average turnaround (not waiting time)',xlabel='Hours'); save(fig,'turnaround.png')
    print('Saved',len(list(G.glob('*.png'))),'source-derived plots')
if __name__=='__main__': generate()
