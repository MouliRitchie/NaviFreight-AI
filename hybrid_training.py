"""Source-derived import activity forecast and multi-horizon traffic evaluation."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from prepare_activity import features, GROUPS
from generate_results import save
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent

def weekly(d,col):
    w=d.set_index('date')[col].sort_index().resample('W-FRI').agg(['sum','count']); w=w.loc[w['count']==7,'sum']; gaps=w.index.to_series().diff().dt.days.ne(7)
    return w.loc[gaps[gaps].index[-1]:]

def fit_series(w,key,unit):
    a=w.to_numpy(float); x=np.array([features(a,i) for i in range(12,len(a))]); y=a[12:]; c=int(len(y)*.7); v=int(len(y)*.85)
    if len(a)<80: raise ValueError('Insufficient complete weeks')
    model=RandomForestRegressor(n_estimators=100,min_samples_leaf=4,random_state=42,n_jobs=1)
    model.fit(x[:c],y[:c]); vr=mean_absolute_error(y[c:v],model.predict(x[c:v])); vb=mean_absolute_error(y[c:v],x[c:v,3]); use=vr<vb
    method='Random Forest' if use else '4-week mean baseline'; model.fit(x[:v],y[:v])
    def rollout(hist,n,kind):
        hist=list(hist); out=[]
        for _ in range(n):
            f=features(hist,len(hist)); p=max(0,float(model.predict([f])[0]) if kind else float(f[3])); hist.append(p); out.append(p)
        return out
    rows=[]
    for i in range(12+v,len(a)):
        n=min(4,len(a)-i); rf=rollout(a[:i],n,True); base=rollout(a[:i],n,False)
        for h in range(n): rows.append(dict(series=key,unit=unit,origin=str(w.index[i-1].date()),date=str(w.index[i+h].date()),horizon=h+1,actual=a[i+h],random_forest=rf[h],baseline=base[h],selected=rf[h] if use else base[h]))
    p=pd.DataFrame(rows); metrics=[]
    for h,g in p.groupby('horizon'):
        metrics.append(dict(series=key,unit=unit,horizon=int(h),method=method,n=len(g),mae=float(mean_absolute_error(g.actual,g.selected)),rmse=float(np.sqrt(mean_squared_error(g.actual,g.selected))),r2=float(r2_score(g.actual,g.selected)),rf_mae=float(mean_absolute_error(g.actual,g.random_forest)),baseline_mae=float(mean_absolute_error(g.actual,g.baseline))))
    model.fit(x,y); fut=rollout(a,4,use); quant=np.quantile(a[-52:],[.25,.75]); forecast=[dict(date=str((w.index[-1]+pd.Timedelta(weeks=j+1)).date()),value=round(z,2),activity_band='Above recent typical range' if z>quant[1] else 'Below recent typical range' if z<quant[0] else 'Within recent typical range') for j,z in enumerate(fut)]
    info=dict(series=key,unit=unit,method=method,start=str(w.index[0].date()),as_of=str(w.index[-1].date()),weeks=len(a),train_rows=c,validation_rows=v-c,test_rows=len(y)-v,validation_rf_mae=float(vr),validation_baseline_mae=float(vb),metrics=metrics,typical_low=float(quant[0]),typical_high=float(quant[1]),history=[dict(date=str(t.date()),value=float(z)) for t,z in w.tail(16).items()],forecast=forecast)
    if key=='imports': joblib.dump({'model':model,'selected_method':method,'sklearn_version':sklearn.__version__,'last_week':info['as_of'],'target':'aggregate import_dry_bulk weekly tonnes'},ROOT/'models'/'import_activity.joblib',compress=3)
    return info,p,metrics

def run():
    d=pd.read_csv(ROOT/'data/activity_clean.csv',parse_dates=['date']); counts=d.groupby('date').port.nunique(); daily=d.groupby('date',as_index=False).import_dry_bulk.sum(); daily=daily[daily.date.isin(counts[counts==len(GROUPS)].index)]
    series={'imports':(weekly(daily,'import_dry_bulk'),'estimated tonnes/week')}; series.update({k:(weekly(g,'portcalls_dry_bulk'),'calls/week') for k,g in d.groupby('port')}); outputs={}; preds=[]; metrics=[]
    for k,(w,u) in series.items():
        info,p,m=fit_series(w,k,u); outputs[k]=info; preds.append(p); metrics.extend(m)
    p=pd.concat(preds,ignore_index=True); m=pd.DataFrame(metrics); p.to_csv(ROOT/'results/hybrid_rolling_predictions.csv',index=False); m.to_csv(ROOT/'results/hybrid_horizon_metrics.csv',index=False); (ROOT/'data/hybrid_outlook.json').write_text(json.dumps(outputs,indent=2,allow_nan=False))
    z=p[(p.series=='imports')&(p.horizon==1)]; fig,ax=plt.subplots(figsize=(10,4)); ax.plot(pd.to_datetime(z.date),z.actual/1e6,label='Source estimates'); ax.plot(pd.to_datetime(z.date),z.selected/1e6,'--',label='Selected model'); ax.plot(pd.to_datetime(z.date),z.baseline/1e6,':',label='Baseline'); ax.set(title='Import activity | held-out one-week predictions',ylabel='Million tonnes/week'); ax.legend(); save(fig,'import_test.png')
    a=pd.DataFrame(outputs['imports']['history']); b=pd.DataFrame(outputs['imports']['forecast']); fig,ax=plt.subplots(figsize=(9,4)); ax.plot(pd.to_datetime(a.date),a.value/1e6,label='Historical estimates'); z=pd.concat([a.tail(1),b]); ax.plot(pd.to_datetime(z.date),z.value/1e6,'--o',label='Forecast'); ax.set(title='Selected Indian major-port groups: import activity outlook',ylabel='Million tonnes/week'); ax.legend(); save(fig,'import_forecast.png')
    z=m[m.series=='imports']; fig,ax=plt.subplots(figsize=(8,4)); ax.plot(z.horizon,z.mae/1e6,'o-',label='Selected'); ax.plot(z.horizon,z.baseline_mae/1e6,'s--',label='Baseline'); ax.set(title='Import activity: error by forecast horizon',xlabel='Weeks ahead',ylabel='MAE (million tonnes)',xticks=[1,2,3,4]); ax.legend(); save(fig,'import_horizon_errors.png')
    z=m[m.series!='imports']; fig,ax=plt.subplots(figsize=(10,5)); z.pivot(index='series',columns='horizon',values='mae').plot.bar(ax=ax); ax.set(title='Port traffic: rolling-origin errors by horizon',ylabel='MAE (calls/week)',xlabel='Port group'); save(fig,'traffic_horizon_errors.png')
    print('Hybrid targets:',len(outputs),'rolling predictions:',len(p),'horizon metrics:',len(m)); print(m[m.series=='imports'].to_string(index=False))
if __name__=='__main__': run()
