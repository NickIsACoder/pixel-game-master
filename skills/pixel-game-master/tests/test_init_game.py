import sys, tempfile, unittest, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from init_game import create
class InitTests(unittest.TestCase):
    def test_create(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)/'starter';create(d,'茶攤');self.assertTrue((d/'assets/scripts/pgm/core.ts').is_file());self.assertFalse(json.loads((d/'project-brief.json').read_text())['engineProjectCreated'])
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)/'existing';d.mkdir();f=d/'original';f.write_text('keep')
            with self.assertRaises(FileExistsError):create(d,'game')
            self.assertEqual(f.read_text(),'keep')
