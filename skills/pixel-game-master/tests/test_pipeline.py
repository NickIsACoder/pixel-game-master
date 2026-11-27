import sys, tempfile, unittest, subprocess, json
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import pixel_pipeline as p

class PipelineTests(unittest.TestCase):
    def fixture(self):
        im=Image.new('RGBA',(16,16),(255,0,255,255)); d=ImageDraw.Draw(im)
        d.rectangle((4,4,10,12),fill=(50,100,150,255)); d.point((6,6),fill=(255,0,255,255)); d.point((14,14),fill=(100,50,30,255)); return im
    def test_boundary_clean_and_interior(self):
        im=self.fixture(); out,r=p.clean(im,(255,0,255)); self.assertEqual(out.getpixel((0,0)),(0,0,0,0)); self.assertEqual(out.getpixel((6,6)),(255,0,255,255)); self.assertEqual(im.getpixel((0,0)),(255,0,255,255)); self.assertEqual(r['background_removed'],192)
    def test_strays_opt_in(self):
        im,_=p.clean(self.fixture(),(255,0,255)); self.assertEqual(len(p.inspect(im)['small_components']),1); self.assertEqual(im.getpixel((14,14))[3],255); out,r=p.clean(im,remove_small=1); self.assertEqual(out.getpixel((14,14))[3],0); self.assertEqual(r['small_pixels_removed'],1)
    def test_alpha(self):
        im=Image.new('RGBA',(2,2),(9,8,7,0)); im.putpixel((1,1),(3,4,5,80)); out,_=p.clean(im,alpha_threshold=128); self.assertEqual(out.getbbox(),None); self.assertEqual(out.getpixel((0,0)),(0,0,0,0))
    def test_palette(self):
        im=Image.new('RGBA',(2,1)); im.putpixel((0,0),(240,20,10,120)); out,n=p.remap(im,[(255,0,0),(0,0,255)]); self.assertEqual(out.getpixel((0,0)),(255,0,0,120)); self.assertEqual(n,1)
    def test_align(self):
        im=Image.new('RGBA',(16,16)); ImageDraw.Draw(im).rectangle((3,3,6,9),fill='red'); out,shift=p.align(im,(4,9),(8,12)); self.assertEqual(shift,[4,3]); self.assertEqual(out.getbbox(),(7,6,11,13)); self.assertEqual(out.size,im.size)
    def test_reject_clipping(self):
        im=Image.new('RGBA',(16,16)); ImageDraw.Draw(im).rectangle((3,3,6,9),fill='red'); self.assertRaises(ValueError,p.align,im,(4,9),(15,15))
    def test_atlas_round_trip(self):
        ims=[('a.png',Image.new('RGBA',(10,12),'red')),('b.png',Image.new('RGBA',(14,9),'blue'))]; out,m=p.atlas(ims,32,2)
        for name,im in ims:
            f=m['frames'][name]['frame']; crop=out.crop((f['x'],f['y'],f['x']+f['w'],f['y']+f['h'])); self.assertEqual(crop.tobytes(),im.tobytes())
        self.assertRaises(ValueError,p.atlas,ims,8,2)
    def test_cli(self):
        script=Path(p.__file__)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/'raw'; source.mkdir(); self.fixture().save(source/'a.png'); palette=root/'palette.json'; palette.write_text('["#326496", "#ff00ff"]'); anchors=root/'anchors.json'; anchors.write_text('{"a.png":[7,12]}')
            def run(*args,code=0):
                result=subprocess.run([sys.executable,str(script),*map(str,args)],capture_output=True,text=True); self.assertEqual(result.returncode,code,result.stderr)
            run('clean',source,root/'clean','--background','#ff00ff','--remove-small','1'); run('audit',root/'clean',root/'audit','--size',16,16,'--palette',palette,'--strict'); run('palette',root/'clean',root/'pal','--palette',palette); run('align',root/'pal',root/'aligned','--target',7,12,'--anchors',anchors); run('atlas',root/'aligned',root/'atlas'); run('clean',source,root/'clean',code=2)
            self.assertTrue((root/'audit'/'contact.png').is_file()); self.assertTrue((root/'atlas'/'atlas.json').is_file()); self.assertEqual(json.loads((root/'audit'/'report.json').read_text())[0]['flags'],[])

if __name__=='__main__': unittest.main()
