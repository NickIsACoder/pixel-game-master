import copy, json, sys, tempfile, unittest
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import workflow as w
BASE=Path(__file__).resolve().parents[1]
class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name); self.project=self.root/'game';self.project.mkdir();w.init(self.project)
        self.answers={k:'示例' for k in w.QUESTIONS};self.answers.update(engine='maker',asset_mode='external')
        self.plan=w.read(BASE/'assets/workflow/plan.example.json')
    def setup_plan(self):
        w.patch(self.project,self.answers);w.approve(self.project,'brief');w.set_plan(self.project,self.plan);w.approve(self.project,'plan')
    def evidence(self,name):
        p=self.root/(name+'.txt');p.write_text('fixture evidence '+name);return p
    def delivery(self,which=('hero_walk','panel_main')):
        src=self.root/'art';src.mkdir(exist_ok=True); m={'profile':self.plan['profile'],'assets':[]}
        for a in self.plan['assets']:
            if a['id'] not in which:continue
            e={k:v for k,v in a.items() if k not in ('purpose','visual_description')};e.update(source='test fixture',license='test fixture only',review='approved');m['assets'].append(e)
            im=Image.new('RGBA',a['size']);d=ImageDraw.Draw(im)
            if a['id']=='hero_walk':
                for y in range(4):
                    for x in range(8):d.rectangle((x*64+20,y*64+16,x*64+43,y*64+56),fill='#779966')
            else:d.rectangle((2,2,45,45),fill='#779966')
            im.save(src/a['file'])
        mf=self.root/'manifest.json';mf.write_text(json.dumps(m));return src,mf
    def test_missing_and_resume(self):
        w.patch(self.project,{'engine':'maker','name':'茶攤'});st=w.status(self.project);self.assertNotIn('engine',st['missing_questions']);self.assertNotIn('name',st['missing_questions']);self.assertEqual(st['phase'],'requirements')
        with self.assertRaises(ValueError):w.approve(self.project,'brief')
        with self.assertRaises(FileExistsError):w.init(self.project)
    def test_approval_gates(self):
        with self.assertRaises(ValueError):w.set_plan(self.project,self.plan)
        w.patch(self.project,self.answers);self.assertEqual(w.status(self.project)['phase'],'confirm_brief');w.approve(self.project,'brief');w.set_plan(self.project,self.plan);self.assertEqual(w.status(self.project)['phase'],'confirm_plan');self.assertEqual(w.status(self.project)['ready'],[])
        with self.assertRaises(ValueError):w.complete(self.project,'core',[self.evidence('core')])
    def test_cycle_and_invalid_grid(self):
        p=copy.deepcopy(self.plan);p['tasks'][0]['depends_on']=['integration']
        with self.assertRaisesRegex(ValueError,'cyclic'):w.validate_plan(p)
        p=copy.deepcopy(self.plan);p['assets'][0]['size']=[511,256]
        with self.assertRaisesRegex(ValueError,'grid size'):w.validate_plan(p)
    def test_partial_delivery_and_resume(self):
        self.setup_plan();self.assertEqual(w.status(self.project)['ready'],['core']);w.complete(self.project,'core',[self.evidence('core')]);self.assertEqual(w.status(self.project)['phase'],'waiting_assets')
        req=w.requests(self.project,self.root/'batch');self.assertEqual(set(req['assets']),{'hero_walk','panel_main'});txt=(self.root/'batch/prompts.md').read_text();self.assertIn('512×256',txt);self.assertIn('10 FPS',txt)
        src,mf=self.delivery(('hero_walk',));self.assertTrue(w.receive(self.project,src,mf)['passed']);self.assertEqual(w.status(self.project)['ready'],['hero']);w.complete(self.project,'hero',[self.evidence('hero')]);self.assertEqual(w.status(self.project)['needed_assets'],['panel_main']);src,mf=self.delivery(('panel_main',));w.receive(self.project,src,mf);w.complete(self.project,'hud',[self.evidence('hud')]);w.complete(self.project,'integration',[self.evidence('integration')]);self.assertEqual(w.status(self.project)['phase'],'scope_complete')
        (src/'hero_walk.png').write_bytes(b'changed');st=w.status(self.project);self.assertIn('hero_walk',st['stale_assets']);self.assertIn('integration',st['stale_tasks']);self.assertEqual(st['needed_assets'],['hero_walk'])
    def test_reject_unapproved_or_wrong_spec(self):
        self.setup_plan();src,mf=self.delivery();m=w.read(mf);m['assets'][0]['review']='pending';mf.write_text(json.dumps(m));r=w.receive(self.project,src,mf);self.assertFalse(r['passed']);self.assertNotIn('hero_walk',w.state(self.project)['receipts']);self.assertIn('panel_main',w.state(self.project)['receipts']);m['assets'][0]['size']=[1,1];mf.write_text(json.dumps(m));
        with self.assertRaisesRegex(ValueError,'specification differs'):w.receive(self.project,src,mf)
    def test_revision_archives(self):
        self.setup_plan();w.complete(self.project,'core',[self.evidence('core')]);
        with self.assertRaises(ValueError):w.patch(self.project,{'style':'new'})
        w.revise(self.project);self.assertTrue((self.project/'.pgm/workflow-r1.json').exists());self.assertFalse(w.state(self.project)['brief_approved']);self.assertEqual(w.state(self.project)['done'],{});self.assertTrue((self.root/'core.txt').exists())
    def test_evidence_change(self):
        self.setup_plan();e=self.evidence('core');w.complete(self.project,'core',[e]);e.write_text('changed');self.assertIn('core',w.status(self.project)['ready']);self.assertIn('core',w.status(self.project)['stale_tasks'])
    def test_duplicate_delivery(self):
        self.setup_plan();src,mf=self.delivery();m=w.read(mf);m['assets'].append(m['assets'][0]);mf.write_text(json.dumps(m));
        with self.assertRaisesRegex(ValueError,'duplicate'):w.receive(self.project,src,mf)
if __name__=='__main__':unittest.main()
