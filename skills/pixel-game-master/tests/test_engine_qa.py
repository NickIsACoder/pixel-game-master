import tempfile,unittest,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine_qa import audit,build_shape
class TestEngineQA(unittest.TestCase):
 def test_scene_and_meta(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);a=r/'assets';a.mkdir();(a/'test.scene').write_text('[{"__id__":0}]');(a/'test.scene.meta').write_text('{"uuid":"demo"}');self.assertTrue(audit(r)['passed']);(a/'other.prefab.meta').write_text('{"uuid":"demo"}');(a/'other.prefab').write_text('[{"__id__":9}]');self.assertEqual(len(audit(r)['errors']),2)
 def test_missing_meta_warns(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);a=r/'assets';a.mkdir();(a/'a.ts').write_text('');q=audit(r);self.assertTrue(q['passed']);self.assertEqual(len(q['warnings']),1);self.assertFalse(q['engine_verified'])
 def test_build_shape(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);self.assertFalse(build_shape(r,'web')['passed']);(r/'game.js').write_text('x');(r/'game.json').write_text('[]');self.assertFalse(build_shape(r,'wechat')['passed']);(r/'game.json').write_text('{}');self.assertTrue(build_shape(r,'wechat')['passed']);self.assertFalse(build_shape(r,'wechat')['platform_verified'])
