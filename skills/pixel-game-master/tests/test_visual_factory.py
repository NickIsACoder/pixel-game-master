import json, tempfile, unittest, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import visual_factory as v

class VisualTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.p=Path(self.tmp.name); self.style=json.loads((Path(__file__).resolve().parents[1]/'assets/art-style.template.json').read_text()); self.style['palette']=['#112233','#ffffff']; self.style['characterFramePx']=[16,16]; self.s=self.p/'style.json';v.write(self.s,self.style); self.l=self.p/'lock.json';v.lock_style(self.s,self.l)
        self.im=Image.new('RGBA',(16,16));ImageDraw.Draw(self.im).rectangle((4,4,11,11),fill='#112233'); self.im.save(self.p/'hero.png');self.a={'id':'hero','path':'hero.png','kind':'character','size':[16,16],'source':'test','license':'original','stage':'candidate'}
    def tearDown(self): self.tmp.cleanup()
    def reg(self,a=None,prev=None,n='registry'):
        m=self.p/(n+'-manifest.json');v.write(m,{'schema':1,'assets':[a or self.a]});return v.registry(self.p,m,self.l,self.p/(n+'.json'),prev)
    def test_lock(self):
        self.assertTrue(v.verify_style(self.s,self.l));self.style['lighting']='right';self.s.write_text(json.dumps(self.style));self.assertFalse(v.verify_style(self.s,self.l)); self.assertRaises(FileExistsError,v.lock_style,self.s,self.l)
    def test_tamper(self):
        l=v.read(self.l);l['style']['lighting']='right';self.l.write_text(json.dumps(l));self.assertRaises(ValueError,v.load_lock,self.l)
    def test_empty_palette(self):
        self.style['palette']=[];self.assertRaises(ValueError,v.validate_style,self.style)
    def test_registry_version(self):
        self.assertEqual(self.reg()['summary']['failed'],0);prev=self.p/'registry.json';self.assertEqual(self.reg(prev=prev,n='second')['assets'][0]['version'],1);self.im.putpixel((5,5),(255,255,255,255));self.im.save(self.p/'hero.png');self.assertEqual(self.reg(prev=prev,n='third')['assets'][0]['version'],2)
    def test_registry_palette_alpha(self):
        self.im.putpixel((5,5),(255,0,0,128));self.im.save(self.p/'hero.png');a=self.reg()['assets'][0];self.assertIn('partial alpha',a['issues']);self.assertTrue(any('outside palette' in x for x in a['issues']))
    def test_registry_approval(self):
        self.a.update(stage='approved',reviewedBy='tester',reviewedAt='2026-01-01');self.assertEqual(self.reg()['summary']['failed'],0);self.im.putpixel((5,5),(255,255,255,255));self.im.save(self.p/'hero.png');self.assertTrue(self.reg(prev=self.p/'registry.json',n='second')['summary']['failed'])
    def test_registry_unreviewed(self):
        self.a['stage']='approved';self.assertEqual(self.reg()['summary']['failed'],1)
    def test_registry_path(self):
        self.a['path']='../escape.png';self.assertRaises(ValueError,self.reg)
    def test_nine_slice(self):
        self.im.putpixel((0,0),(255,255,255,255));self.im.putpixel((15,15),(17,34,51,255));self.im.save(self.p/'hero.png');o=self.p/'slice';v.nine_slice(self.p/'hero.png',o,[3,3,3,3],[40,30]);im=v.image_read(o/'preview.png');self.assertEqual(im.size,(40,30));self.assertEqual(im.getpixel((0,0)),(255,255,255,255));self.assertEqual(im.getpixel((39,29)),(17,34,51,255));self.assertEqual(len(list(o.glob('*.png'))),11)
    def test_bad_slice(self): self.assertRaises(ValueError,v.nine_slice,self.p/'hero.png',self.p/'slice',[8,3,8,3],[40,30])
    def test_diff(self):
        self.im.putpixel((0,0),(255,0,0,0));self.im.putpixel((5,5),(255,255,255,255));self.im.save(self.p/'after.png');r=v.visual_diff(self.p/'hero.png',self.p/'after.png',self.p/'diff');self.assertEqual(r['changed_pixels'],1);self.assertFalse(r['passed']);self.assertTrue(v.visual_diff(self.p/'hero.png',self.p/'after.png',self.p/'diff2',max_ratio=.01)['passed'])
    def test_diff_size(self):
        Image.new('RGBA',(2,2)).save(self.p/'after.png');self.assertRaises(ValueError,v.visual_diff,self.p/'hero.png',self.p/'after.png',self.p/'diff')
    def test_brief(self):
        p=self.p/'providers.json';v.write(p,{'providers':[{'id':'x','enabled':True,'paid':True,'kinds':['character']},{'id':'y','enabled':False,'kinds':['character']}]});r=v.brief(self.l,'character','hero',self.p/'brief.json',provider=p);self.assertEqual(len(r['provider_candidates']),1);self.assertIn('no generation',r['status']);self.assertIn('16, 16',r['requirements'])

if __name__=='__main__': unittest.main()
