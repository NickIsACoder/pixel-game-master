import sys, tempfile, unittest, json, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import map_factory as f
from PIL import Image

class MapTests(unittest.TestCase):
    def test_determinism(self):
        self.assertEqual(f.generate(seed=1),f.generate(seed=1))
        self.assertNotEqual(f.generate(seed=1)['objects'],f.generate(seed=2)['objects'])
    def test_sizes_and_seeds(self):
        for w,h in [(64,48),(65,49),(96,64),(128,96),(256,256)]:
            for seed in [0,42,123]:
                with self.subTest(w=w,h=h,seed=seed):
                    self.assertTrue(f.validate(f.generate(w,h,seed))['ok'])
    def test_all_road_masks(self):
        for m in range(16):
            self.assertEqual(f.mask(0,0,{(dx,dy) for dx,dy,b in f.DIRS if b&m}),m)
    def test_astar(self):
        c=[[0,1,0],[0,1,0],[0,0,0]]
        p=f.astar(c,[0,0],[2,0]); self.assertEqual(len(p)-1,6)
        self.assertEqual(f.astar(c,[0,0],[0,0]),[[0,0]])
        self.assertIsNone(f.astar(c,[0,0],[1,0])); self.assertIsNone(f.astar([[0,1,0]],[0,0],[2,0]))
        self.assertIsNone(f.astar(c,[-1,0],[2,0]))
    def test_bridge_collision(self):
        m=f.generate(); river=m['river']; x=river['x']; layers=m['layers']
        for y in range(m['height']):
            self.assertEqual(layers['collision'][y][x],0 if y in m['roadRows'] else 1)
    def test_validation_detects_damage(self):
        m=f.generate(); m['layers']['collision'][4][4]=1
        self.assertFalse(f.validate(m)['ok'])
    def test_bounds(self):
        for kwargs in [{'w':63},{'h':47},{'tile':17},{'chunk':0}]:
            with self.assertRaises(ValueError): f.generate(**kwargs)
    def test_export(self):
        m=f.generate(65,49,1,16,16)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'map'; f.export(m,out)
            root=ET.parse(out/'world.tmx').getroot(); self.assertEqual(root.attrib['orientation'],'orthogonal')
            for e in root.findall('tileset/image'): self.assertTrue((out/e.attrib['source']).is_file())
            for e in root.findall('layer'):
                k=e.attrib['name']; actual=[int(v.strip()) for v in e.find('data').text.split(',')]; expected=[57 if k=='collision' and v else v for row in m['layers'][k] for v in row]; self.assertEqual(actual,expected)
            index=json.loads((out/'chunks/index.json').read_text()); self.assertEqual(sum(c['width']*c['height'] for c in index),65*49)
            for c in index:
                j=json.loads((out/'chunks'/c['file']).read_text())
                for k,layer in m['layers'].items(): self.assertEqual(j['layers'][k],[r[c['x']:c['x']+c['width']] for r in layer[c['y']:c['y']+c['height']]])
            with Image.open(out/'preview.png') as im: self.assertEqual(im.size,(65*16,49*16))
            with self.assertRaises(FileExistsError): f.export(m,out)
if __name__=='__main__': unittest.main()
