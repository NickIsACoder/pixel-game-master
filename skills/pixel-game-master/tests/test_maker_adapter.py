import json, sys, tempfile, unittest, wave
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import maker_adapter as m
class MakerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.src=self.root/'raw'; self.src.mkdir(); self.man=self.root/'manifest.json'
        self.profile={'tile_size':[32,32],'character_frame':[64,64],'directions':['down','left','right','up'],'palette':['#336699']}
        self.a={'id':'hero_walk','file':'hero_walk.png','kind':'character','size':[128,256],'source':'synthetic test','license':'test only','review':'approved','grid':{'cell':[64,64],'cols':2,'rows':4},'directions':self.profile['directions'],'fps':10,'action':'walk','pivot':[32,56]}
        im=Image.new('RGBA',(128,256)); d=ImageDraw.Draw(im)
        for y in range(4):
            for x in range(2): d.rectangle((x*64+20,y*64+12,x*64+40,y*64+56), fill='#336699')
        im.save(self.src/'hero_walk.png'); self.write()
    def tearDown(self): self.tmp.cleanup()
    def write(self,assets=None): self.man.write_text(json.dumps({'profile':self.profile,'assets':assets if assets is not None else [self.a]}))
    def check(self): return m.audit(self.src,self.man)
    def test_route(self):
        self.assertEqual(m.route(self.src)['engine'],'unknown'); (self.root/'.maker-mcp').mkdir(); (self.root/'.maker-mcp/config.json').write_text('{}'); self.assertEqual(m.route(self.src)['engine'],'maker')
        for k in ['assets','settings']: (self.root/k).mkdir()
        (self.root/'package.json').write_text('{}'); self.assertEqual(m.route(self.src)['engine'],'ambiguous')
    def test_stage(self):
        self.assertTrue(self.check()['passed']); dest=self.root/'out'; r=m.stage(self.src,self.man,dest); self.assertTrue((dest/r['assets'][0]['destination']).is_file()); self.assertTrue((self.src/'hero_walk.png').is_file())
        with self.assertRaises(ValueError): m.stage(self.src,self.man,dest)
    def test_grid_and_directions(self):
        self.a['grid']['cols']=3; self.a['directions']=list(reversed(self.profile['directions'])); self.write(); self.assertFalse(self.check()['passed'])
    def test_transparency(self):
        Image.new('RGB',(128,256),'#336699').save(self.src/'hero_walk.png'); self.assertFalse(self.check()['passed'])
    def test_palette_and_edge(self):
        p=self.src/'hero_walk.png'; im=Image.open(p); im.putpixel((0,0),(255,0,0,255)); im.save(p); r=self.check(); self.assertFalse(r['passed']); self.assertTrue(any('boundary' in e for e in r['assets'][0]['errors']))
    def test_path_escape(self):
        self.a['file']='../hero_walk.png'; self.write(); self.assertFalse(self.check()['passed'])
    def test_duplicates_and_review(self):
        self.a['review']='pending'; self.write([self.a,self.a]); self.assertFalse(self.check()['passed'])
    def test_audio(self):
        p=self.src/'click.wav';
        with wave.open(str(p),'wb') as w: w.setparams((1,2,44100,0,'NONE','not compressed')); w.writeframes(b'\0\0'*100)
        self.write([{'id':'click','file':'click.wav','kind':'audio','source':'test','license':'test only','review':'approved','loop_samples':[0,100]}]); self.assertTrue(self.check()['passed'])
    def test_insets(self):
        self.a.update(kind='ui',insets=[64,1,64,1]); self.write(); self.assertFalse(self.check()['passed'])
    def test_partial_alpha(self):
        p=self.src/'hero_walk.png'; im=Image.open(p); im.putpixel((20,12),(51,102,153,128)); im.save(p); self.assertFalse(self.check()['passed'])
if __name__=='__main__': unittest.main()
