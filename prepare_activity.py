"""Import an updated PortWatch daily CSV; preserve the combined Mumbai/JNPA group."""
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import json,sys,os
import joblib
import sklearn
ROOT=Path(__file__).resolve().parent
GROUPS={'kolkata':['port207','port442'],'paradip':['port883'],'vizag':['port1367'],'chennai':['port235'],'kamarajar':['port534'],'voc':['port1331'],'cochin':['port583'],'mangalore':['port811'],'mormugao':['port709'],'mumbai':['port776'],'kandla':['port540']}
def prepare(path):
    d=pd.read_csv(path,usecols=['date','portid','portcalls_dry_bulk','import_dry_bulk','export_dry_bulk']); d['date']=pd.to_datetime(d.date,utc=True).dt.tz_localize(None).dt.normalize()
    if d.duplicated(['date','portid']).any(): raise ValueError('Duplicate port/date rows; resolve before import')
    out=[]
    for key,ids in GROUPS.items():
        a=d[d.portid.isin(ids)].copy(); cols=['portcalls_dry_bulk','import_dry_bulk','export_dry_bulk']; a[cols]=a[cols].apply(pd.to_numeric,errors='coerce'); a=a.dropna(subset=cols); a=a[(a[cols]>=0).all(axis=1)]
        counts=a.groupby('date').portid.nunique(); a=a.groupby('date')[cols].sum(); a=a.loc[counts[counts==len(ids)].index]; a['port']=key; out.append(a.reset_index())
    return pd.concat(out,ignore_index=True)
def features(a,i):
    return [a[i-1],a[i-2],a[i-4],np.mean(a[i-4:i]),np.mean(a[i-12:i]),np.sin(2*np.pi*i/52.18),np.cos(2*np.pi*i/52.18)]
def train(d, save_models=False):
    result={}
    eval_rows=[]; metric_rows=[]
    for key,group in d.groupby('port'):
        daily=group.set_index('date').sort_index(); w=daily.portcalls_dry_bulk.resample('W-FRI').agg(['sum','count']); w=w[w['count']==7]['sum']; gaps=w.index.to_series().diff().dt.days.ne(7); w=w.loc[gaps[gaps].index[-1]:]; a=w.to_numpy(float)
        if len(a)<80: continue
        x=np.array([features(a,i) for i in range(12,len(a))]); y=a[12:]; c=int(len(y)*.7); v=int(len(y)*.85)
        model=RandomForestRegressor(n_estimators=100,min_samples_leaf=4,random_state=42,n_jobs=1); model.fit(x[:c],y[:c]); val=model.predict(x[c:v]); base=x[c:v,3]; use=mean_absolute_error(y[c:v],val)<mean_absolute_error(y[c:v],base)
        val_rf=float(mean_absolute_error(y[c:v],val)); val_base=float(mean_absolute_error(y[c:v],base)); model.fit(x[:v],y[:v]); rf_test=model.predict(x[v:]); pred=rf_test if use else x[v:,3]; mae=float(mean_absolute_error(y[v:],pred)); naive=float(mean_absolute_error(y[v:],x[v:,3])); 
        for t,actual,rf,baseline,chosen in zip(w.index[12+v:],y[v:],rf_test,x[v:,3],pred):
            eval_rows.append({'port':key,'date':str(t.date()),'actual':actual,'random_forest':rf,'baseline':baseline,'selected':chosen})
        metric_rows.append({'port':key,'method':'Random Forest' if use else '4-week mean baseline','train_rows':c,'validation_rows':v-c,'test_rows':len(y)-v,'validation_rf_mae':val_rf,'validation_baseline_mae':val_base,'test_rf_mae':float(mean_absolute_error(y[v:],rf_test)),'test_baseline_mae':naive,'selected_test_mae':mae,'selected_test_rmse':float(np.sqrt(mean_squared_error(y[v:],pred))),'selected_test_r2':float(r2_score(y[v:],pred))})
        model.fit(x,y); hist=list(a); future=[]
        if save_models:
            (ROOT/'models').mkdir(exist_ok=True); joblib.dump({'model':model,'selected_method':'Random Forest' if use else '4-week mean baseline','sklearn_version':sklearn.__version__,'last_week':str(w.index[-1].date()),'features':'lag1,lag2,lag4,mean4,mean12,season_sin,season_cos'}, ROOT/'models'/f'traffic_{key}.joblib',compress=3)
        for j in range(1,5):
            f=features(hist,len(hist)); p=max(0,float(model.predict([f])[0]) if use else f[3]); hist.append(p); future.append({'date':str((w.index[-1]+pd.Timedelta(weeks=j)).date()),'calls':round(p,1)})
        result[key]={'method':'Random Forest' if use else '4-week mean baseline','mae':round(mae,2),'baseline_mae':round(naive,2),'weeks':len(w),'test_weeks':len(y)-v,'as_of':str(w.index[-1].date()),'start':str(w.index[0].date()),'history':[{'date':str(t.date()),'calls':int(n)} for t,n in w.iloc[-16:].items()],'forecast':future,'last_daily_date':str(daily.index[-1].date()),'last_7_calls':int(daily.portcalls_dry_bulk.tail(7).sum()),'last_7_import_est':float(daily.import_dry_bulk.tail(7).sum()),'last_7_export_est':float(daily.export_dry_bulk.tail(7).sum())}
    if len(result)!=len(GROUPS): raise ValueError('Insufficient continuous coverage for one or more groups')
    if save_models:
        (ROOT/'results').mkdir(exist_ok=True)
        pd.DataFrame(eval_rows).to_csv(ROOT/'results'/'traffic_test_predictions.csv',index=False)
        pd.DataFrame(metric_rows).to_csv(ROOT/'results'/'traffic_metrics.csv',index=False)
    return result
if __name__=='__main__':
    d=prepare(sys.argv[1] if len(sys.argv)>1 else ROOT/'datasets/raw/india-daily-port-activity-data-and-shipment-estimates.csv'); r=train(d,save_models=True); d.to_csv(ROOT/'data'/'activity_clean.csv.tmp',index=False); (ROOT/'data'/'activity_forecasts.json.tmp').write_text(json.dumps(r,indent=2,allow_nan=False)); os.replace(ROOT/'data'/'activity_clean.csv.tmp',ROOT/'data'/'activity_clean.csv'); os.replace(ROOT/'data'/'activity_forecasts.json.tmp',ROOT/'data'/'activity_forecasts.json'); print('Imported',len(d),'group-days; trained and evaluated',len(r),'groups'); print([(k,x['method'],x['mae'],x['baseline_mae']) for k,x in r.items()])
