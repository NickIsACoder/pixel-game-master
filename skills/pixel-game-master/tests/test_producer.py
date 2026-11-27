import unittest,tempfile,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import producer as p
class ProducerTest(unittest.TestCase):
 def task(self,k,deps=(),status='todo'):return {'id':k,'depends_on':list(deps),'status':status,'acceptance':['test passes']}
 def test_scan(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);(r/'assets').mkdir();(r/'assets'/'a.png').write_bytes(b'123');(r/'node_modules').mkdir();(r/'node_modules'/'ignored.png').write_bytes(b'x');(r/'package.json').write_text('{"creator":{"version":"3.8.0"}}');a=p.scan(r);self.assertEqual(a['file_count'],2);self.assertEqual(a['missing_meta_count'],1);self.assertEqual(a['creator_version_declared'],'3.8.0');self.assertEqual(a['asset_bytes'],3)
 def test_plan(self):
  a=p.plan({'tasks':[self.task('b',['a']),self.task('a',status='done'),self.task('c',['b'])]});self.assertEqual(a['waves'],[['a'],['b'],['c']]);self.assertEqual(a['ready'],['b'])
 def test_bad_plan(self):
  for tasks in [[self.task('a',['b']),self.task('b',['a'])],[self.task('a',['z'])],[self.task('a'),self.task('a')],[self.task('a'),self.task('b',['a'],'done')]]:
   with self.assertRaises(ValueError):p.plan({'tasks':tasks})
 def test_levels(self):
  a=p.levels(60,42,21);self.assertEqual(a,p.levels(60,42,21));self.assertNotEqual(a,p.levels(60,43,21));
  for i,l in enumerate(a['levels']):
   d=p.distances(l['collision'],(1,1));g=l['goal'];self.assertEqual(d[g['x'],g['y']],4+2*i);self.assertEqual(len(d),l['reachable_cells'])
 def test_invalid_levels(self):
  with self.assertRaises(ValueError):p.levels(0)
  with self.assertRaises(ValueError):p.levels(2,size=10)
 def test_gate(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);(r/'log').write_text('test evidence');c={'id':'unit','status':'pass','evidence':'log'};self.assertTrue(p.gate({'checks':[c]},r)['ready']);self.assertFalse(p.gate({'checks':[{**c,'evidence':'missing'}]},r)['ready']);self.assertFalse(p.gate({'checks':[{**c,'evidence':'../outside'}]},r)['ready']);self.assertFalse(p.gate({'checks':[{**c,'status':'fail'}]},r)['ready']);self.assertTrue(p.gate({'checks':[c,{'id':'device','status':'not_run','required':False}]},r)['ready'])
 def test_record(self):
  e={'id':'d1','decision':'use grid','reason':'determinism'};a=p.record({},e);self.assertEqual(a['entries'],[e]);
  with self.assertRaises(ValueError):p.record(a,e)
 def test_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'a.json';p.write(f,{'a':1});
   with self.assertRaises(FileExistsError):p.write(f,{'a':2})
   self.assertEqual(p.read(f),{'a':1})
