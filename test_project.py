import unittest, math, json
from pathlib import Path
import pandas as pd
import engine, actual_data
class ProjectTests(unittest.TestCase):
    def test_traffic_all_ports(self):
        for p in actual_data.PORT_NAMES:
            d=actual_data.traffic(p); self.assertEqual(len(d['forecast']),4); self.assertEqual(len(d['weather_snapshot']),72); self.assertTrue(all(x['calls']>=0 for x in d['forecast']))
    def test_combined_group(self): self.assertEqual(actual_data.traffic('mumbai')['forecast'],actual_data.traffic('jnpa')['forecast'])
    def test_invalid_port(self):
        with self.assertRaises(ValueError): actual_data.traffic('unknown')
    def test_reference_rows(self):
        r=actual_data.references(); self.assertEqual(len(r['freight']),4); self.assertEqual(set(x['port'] for x in r['berths']),set(actual_data.PORT_NAMES)); self.assertEqual(len(r['fuel']),6)
    def test_screen(self):
        p={'cargo_t':50000,'capacity_t':52000,'dwt_t':55000,'loa_m':190,'beam_m':32,'draft_m':12,'cargo_confirmed':True}
        for s in ('origin','destination'): p.update({s+'_loa':200,s+'_beam':35,s+'_draft':13,s+'_dwt':60000})
        self.assertEqual(engine.screen(p)['status'],'Passes entered dimensional screening'); p['destination_draft']=11; self.assertEqual(engine.screen(p)['status'],'Does not pass screening')
    def test_invalid_numbers(self):
        with self.assertRaises(ValueError): engine.number({'x':float('nan')},'x')
    def test_plan(self):
        x={'name':'test calculation','hire_usd_day':10000,'transit_days':10,'waiting_days':2,'port_days':1,'start_delay_days':3,'fuel_t_day':20,'port_fuel_t_day':2,'fuel_usd_t':500,'port_charges_usd':20000,'holding_usd_day':1000,'dimensions_confirmed':True}
        d=engine.compare({'cargo_t':10000,'deadline_days':20,'options':[x]}); self.assertEqual(d['options'][0]['cost_usd'],256000); self.assertEqual(d['options'][0]['days'],16); self.assertEqual(d['recommendation'],x['name']); x['dimensions_confirmed']=False; self.assertIsNone(engine.compare({'cargo_t':10000,'deadline_days':20,'options':[x]})['recommendation'])
    def test_results(self):
        d=pd.read_csv('results/traffic_metrics.csv'); p=pd.read_csv('results/traffic_test_predictions.csv'); self.assertEqual(len(d),11)
        for r in d.itertuples():
            g=p[p.port==r.port]; self.assertEqual(len(g),r.test_rows); self.assertAlmostEqual((g.actual-g.selected).abs().mean(),r.selected_test_mae)
    def test_hybrid_metrics(self):
        d=pd.read_csv('results/hybrid_horizon_metrics.csv'); p=pd.read_csv('results/hybrid_rolling_predictions.csv'); self.assertEqual(len(d),48)
        self.assertTrue((pd.to_datetime(p.date)-pd.to_datetime(p.origin)).dt.days.eq(7*p.horizon).all())
        for r in d.itertuples():
            g=p[(p.series==r.series)&(p.horizon==r.horizon)]; self.assertEqual(len(g),r.n); self.assertAlmostEqual((g.actual-g.selected).abs().mean(),r.mae,places=5)
    def test_import_outlook(self):
        d=actual_data.references()['import_outlook']; self.assertEqual(len(d['forecast']),4); self.assertEqual(d['unit'],'estimated tonnes/week'); self.assertEqual(len(d['metrics']),4)
    def test_voyage(self):
        p={'distance_nm':2400,'speed_kn':10,'cargo_t':50000,'dwt_t':60000,'capacity_t':55000,'waiting_days':2,'port_days':1,'hire_usd_day':10000,'fuel_t_day':20,'port_fuel_t_day':2,'fuel_usd_t':500,'port_charges_usd':20000,'extra_wait_days':2,'input_source':'Unit test arithmetic only'}
        d=engine.voyage_cost(p); self.assertEqual(d['sailing_days'],10); self.assertEqual(d['total_usd'],253000); self.assertEqual(d['extra_wait_cost_usd'],22000); self.assertEqual(d['vessel_class'],'Handymax')
        p['cargo_t']=61000
        with self.assertRaises(ValueError): engine.voyage_cost(p)
    def test_plan_capacity(self):
        x={'name':'test calculation','hire_usd_day':10000,'transit_days':10,'waiting_days':2,'port_days':1,'start_delay_days':3,'fuel_t_day':20,'port_fuel_t_day':2,'fuel_usd_t':500,'port_charges_usd':20000,'holding_usd_day':1000,'dimensions_confirmed':True,'dwt_t':30000,'capacity_t':20000}
        d=engine.compare({'cargo_t':25000,'deadline_days':20,'options':[x]}); self.assertIsNone(d['recommendation']); self.assertFalse(d['options'][0]['capacity_fits'])
    def test_class_boundaries(self):
        self.assertEqual([engine.classify(n) for n in [9999,10000,40000,65000,100000]],['Below reference range','Handysize','Handymax','Panamax','Capesize'])
    def test_delay(self):
        p={'waiting_days':2,'hire_usd_day':10000,'port_fuel_t_day':2,'fuel_usd_t':500}
        self.assertEqual(engine.delay_cost(p)['cost_usd'],22000)
        p['waiting_days']=-1
        with self.assertRaises(ValueError): engine.delay_cost(p)
    def test_error_ranges(self):
        d=actual_data.outlook('imports'); rows=pd.read_csv('results/hybrid_rolling_predictions.csv')
        for h,f in enumerate(d['forecast'],1):
            g=rows[(rows.series=='imports')&(rows.horizon==h)]; q=(g.actual-g.selected).quantile([.1,.9]); self.assertAlmostEqual(f['error_low'],round(max(0,f['value']+q.iloc[0]),2)); self.assertAlmostEqual(f['error_high'],round(max(0,f['value']+q.iloc[1]),2))
if __name__=='__main__': unittest.main(verbosity=2)
