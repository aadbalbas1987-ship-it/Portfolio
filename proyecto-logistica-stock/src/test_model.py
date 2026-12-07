import unittest,json
from decimal import Decimal as D
from pathlib import Path
from inventory import generate
from distribution import model
BASE=Path(__file__).resolve().parents[1]/'data'
def load(p):return json.loads((BASE/p).read_text())
class TestStock(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.sc=generate(load('escenarios.json'))['scenarios']
 def test_transfer_preserves_donor_floor_and_reduces_purchase(self):
  m=self.sc[0]['modes'][0]; a,z=m['states'][0],m['states'][-1]
  self.assertEqual((m['min'],m['trigger'],m['max'],z['transfer'],z['purchase_arrival']),(16,56,96,48,7))
  self.assertEqual((a['buy'],z['buy'],z['donor_after'],z['coverage']),(72,24,72,9.0))
  self.assertGreater(a['shortfall'],z['shortfall'])
  for x in m['states']:self.assertGreaterEqual(x['donor_after'],m['donor_floor'])
 def test_purchase_rounding(self):
  y=self.sc[1]['modes'][0]['states'][0]
  self.assertEqual((y['buy'],y['over_target'],y['order_by'],y['purchase_arrival']),(60,11,0,4))
 def test_censored_demand(self):
  a,b=self.sc[2]['modes']
  self.assertEqual((a['demand'],b['demand'],b['historic_unserved']),(5.0,8.0,21))
  self.assertEqual((a['states'][0]['buy'],b['states'][0]['buy']),(48,84))
  self.assertEqual((a['states'][0]['shortfall'],b['states'][0]['shortfall']),(10,25))
 def test_replenishment_does_not_count_in_transit_as_physical_on_day_zero(self):
  for sc in self.sc:
   for m in sc['modes']:
    for row in m['states']:self.assertEqual(row['balances'][0],sc['start_stock'])
class TestNetwork(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.raw=load('red.json');cls.r=model(cls.raw)
 def test_twenty_sku_location_pairs_and_varied_states(self):
  self.assertEqual(len(self.r['stock']),20)
  self.assertEqual(set(i['risk'] for i in self.r['stock']),{'normal','riesgo','sobrestock','quiebre'})
 def test_dc_reserve_and_commercial_need(self):
  for sku,(stock,floor) in self.r['dc'].items():
   rows=[x for x in self.r['stock'] if x['sku']==sku]
   units=sum(x['transfer_cd'] for x in rows)
   self.assertLessEqual(units,stock-floor)
   self.assertTrue(all(x['transfer_cd']<=x['need'] for x in rows))
   self.assertEqual(self.r['remaining_available'][sku],stock-floor-units)
 def test_same_units_stops_no_overlap_and_capacity(self):
  a,b=self.r['plans'];self.assertEqual((len(a['trips']),len(b['trips']),a['total_units'],b['total_units']),(5,2,365,365))
  for plan in (a,b):
   self.assertEqual(sorted(v for t in plan['trips'] for v in t['stops']),sorted(self.r['cargo']))
   last={}
   for t in plan['trips']:
    vid=t['vehicle'];v=self.r['fleet'][vid]
    self.assertLessEqual(t['kg'],float(v['kg']));self.assertLessEqual(t['m3'],float(v['m3']))
    self.assertGreaterEqual(t['start'],last.get(vid,0));last[vid]=t['end']
    self.assertTrue(all(h<=float(self.r['windows'][n]) for n,h in t['arrival'].items()))
    self.assertLessEqual(t['end'],9.5)
 def test_payroll_components_index_margin_no_double_count(self):
  for p in self.r['plans']:
   for t in p['trips']:
    components=t['components']
    for k in ('sueldos','cargas_y_provisiones','amortizacion','seguro','peajes','gasoil','mantenimiento','cubiertas','administracion'):
     self.assertGreater(components[k],0)
    self.assertAlmostEqual(t['cost_base']+t['cost_adjustment'],t['cost'],2)
    self.assertAlmostEqual(t['cost_base']*1.0251,t['cost'],delta=.011)
    self.assertAlmostEqual((t['price']-t['cost']-t['contingency'])/t['price'],.15,5)
  self.assertAlmostEqual(self.r['saving'],82314.30,2)
class TestContingency(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.cfg=load('contingencia.json')
  cls.v=model(load('red.json'),cls.cfg)['incident']
  cls.rows={r['id']:r for r in cls.v['plans']}
 def test_promises_not_total_dispatch(self):
  self.assertEqual(self.v['promised_count'],256)
  self.assertEqual(self.rows['van']['on_time'],187)
  self.assertEqual(self.rows['externo']['on_time'],256)
  self.assertEqual(self.rows['externo']['delivered'],365)
 def test_lateral_never_crosses_protected_stock(self):
  self.assertEqual((self.v['lateral_units'],self.v['donor_remaining']),(48,72))
  self.assertEqual(sum(r['qty'] for r in self.rows['lateral']['dispatch'] if r['origin']=='Centro'),48)
 def test_contractor_cost_in_threshold_only_once(self):
  own=self.rows[self.v['best_without_external']]
  ext=self.rows['externo']
  roof=D(str(own['internal_plus_loss']))-D(str(ext['internal_plus_loss']))
  self.assertEqual(roof,D('345185.55'))
  self.assertEqual(float(roof),self.v['break_even'])
  self.assertLess(D(str(ext['internal_plus_loss']))+D(self.cfg['external_quote']),D(str(own['internal_plus_loss'])))
  self.assertGreater(D(str(ext['internal_plus_loss']))+roof+D('.01'),D(str(own['internal_plus_loss'])))
 def test_plan_promise_and_dispatch_counters(self):
  for id_,p in self.rows.items():
   self.assertEqual(p['on_time']+sum(r['pending'] for r in p['unserved']),self.v['promised_count'])
   self.assertEqual(p['delivered'],sum(r['qty'] for r in p['dispatch']))
   self.assertTrue(all(r['arrival_hour']>=r['depart_hour'] for r in p['dispatch']))
   self.assertTrue(all(r['vehicle']=='VAN-01' or (id_=='externo' and r['vehicle']=='EXT-01') for r in p['dispatch']))
if __name__=='__main__':unittest.main(verbosity=2)
