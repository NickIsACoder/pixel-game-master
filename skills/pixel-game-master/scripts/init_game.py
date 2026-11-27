"""Create a new isolated starter folder, never overwrite an existing Cocos project."""
import argparse, json, shutil, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def create(dest:Path, name:str):
    dest=dest.resolve()
    if dest.exists(): raise FileExistsError(f'destination exists: {dest}')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as d:
        stage=Path(d)/'starter';stage.mkdir()
        scripts=stage/'assets'/'scripts'/'pgm';scripts.mkdir(parents=True)
        for f in (ROOT/'runtime'/'src').glob('*.ts'): shutil.copy2(f,scripts/f.name)
        shutil.copy2(ROOT/'templates'/'cocos'/'PixelGameSession.ts',scripts/'PixelGameSession.ts')
        shutil.copytree(ROOT/'templates'/'cocos'/'v8',scripts/'v8')
        shutil.copytree(ROOT/'assets'/'genre-profiles',stage/'assets'/'resources'/'pgm'/'profiles')
        shutil.copy2(ROOT/'assets'/'art-style.template.json',stage/'art-style.json')
        shutil.copy2(ROOT/'assets'/'game-design.template.md',stage/'game-design.md')
        (stage/'project-brief.json').write_text(json.dumps({'name':name,'engineTarget':'Cocos Creator 3.x','templateVersion':8,'engineProjectCreated':False},ensure_ascii=False,indent=2),encoding='utf8')
        shutil.copy2(ROOT/'templates'/'cocos'/'INTEGRATION.md',stage/'INTEGRATION.md')
        shutil.copy2(ROOT/'templates'/'cocos'/'V8-GUIDE.md',stage/'V8-GUIDE.md')
        if dest.exists(): raise FileExistsError(f'destination exists: {dest}')
        stage.rename(dest)
    return dest
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('destination',type=Path);p.add_argument('--name',default='My Pixel Game');a=p.parse_args();print(create(a.destination,a.name))
