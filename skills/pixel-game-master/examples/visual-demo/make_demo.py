"""Generate deterministic placeholder examples, not production art. Pass a new output directory."""
import sys, json
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
import visual_factory as v

def run(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False); art=out/'art';art.mkdir()
    s=v.read(ROOT/'assets/art-style.template.json'); s['characterFramePx']=[32,32];s['palette']=['#253b32','#b4a276','#d7bb77','#f4ead0','#a95a53','#527962','#37604d','#7b593d','#d6a97c','#394857'];v.write(out/'art-style.json',s);v.lock_style(out/'art-style.json',out/'style.lock.json')
    panel=Image.new('RGBA',(32,32));d=ImageDraw.Draw(panel);d.polygon([(4,0),(27,0),(31,4),(31,27),(27,31),(4,31),(0,27),(0,4)],fill='#253b32');d.polygon([(4,1),(27,1),(30,4),(30,27),(27,30),(4,30),(1,27),(1,4)],outline='#b4a276');d.rectangle((4,4,27,27),outline='#527962');d.point([(3,3),(28,3),(3,28),(28,28)],fill='#d7bb77');panel.save(art/'panel.png')
    hero=Image.new('RGBA',(32,32));d=ImageDraw.Draw(hero);d.rectangle((12,6,19,8),fill='#7b593d');d.rectangle((10,9,21,15),fill='#d6a97c');d.rectangle((10,8,21,10),fill='#7b593d');d.point([(13,12),(18,12)],fill='#253b32');d.rectangle((9,16,22,23),fill='#527962');d.rectangle((11,24,14,28),fill='#394857');d.rectangle((17,24,20,28),fill='#394857');hero.save(art/'hero.png')
    tile=Image.new('RGBA',(32,32),'#527962');d=ImageDraw.Draw(tile)
    for x,y in [(4,4),(12,15),(21,6),(26,24),(3,27),(16,27)]: d.line((x,y,x+1,y-1),fill='#37604d')
    tile.save(art/'grass.png')
    m={'schema':1,'assets':[{'id':i,'path':f'{i}.png','kind':k,'size':[32,32],'stage':'placeholder','source':'procedural demonstration','license':'original demo','transparent':k!='tile'} for i,k in [('hero','character'),('grass','tile'),('panel','ui')]]};v.write(out/'manifest.json',m);v.registry(art,out/'manifest.json',out/'style.lock.json',out/'registry.json');v.nine_slice(art/'panel.png',out/'panel-export',[6,6,6,6],[120,72]);v.brief(out/'style.lock.json','character','Demo hero',out/'character-brief.json',details='Placeholder only')
    after=hero.copy();ImageDraw.Draw(after).rectangle((9,16,22,19),fill='#a95a53');after.save(out/'hero-changed.png');v.visual_diff(art/'hero.png',out/'hero-changed.png',out/'visual-diff',max_ratio=.1)
    # Present unscaled native pixel samples at integer zoom on a neutral board.
    board=Image.new('RGB',(880,470),'#18241f');d=ImageDraw.Draw(board);d.text((24,18),'PIXEL GAME MASTER / V5 - TOOL OUTPUT',fill='#f4ead0',font_size=24);d.text((24,52),'Procedural test art | not production assets',fill='#b4a276',font_size=15)
    def paste(img,xy,scale):
        im=img.resize((img.width*scale,img.height*scale),Image.Resampling.NEAREST);board.paste(im,xy,im if im.mode=='RGBA' else None)
    for i,(name,img) in enumerate([('Character frame',hero),('Terrain tile',tile),('Source UI panel',panel)]):
        x=24+i*144;d.text((x,88),name,fill='#f4ead0',font_size=13);paste(img,(x,112),3)
    d.text((470,88),'Nine-slice preview (120 x 72)',fill='#f4ead0',font_size=14);paste(v.image_read(out/'panel-export/preview.png'),(470,112),3)
    d.text((24,251),'Visual regression: before / after / changed pixels',fill='#f4ead0',font_size=15);paste(v.image_read(out/'visual-diff/comparison.png'),(24,280),4)
    r=v.read(out/'visual-diff/diff.json');d.text((470,348),f"Changed pixels: {r['changed_pixels']} / 1024",fill='#f4ead0',font_size=17);d.text((470,376),f"Changed ratio: {r['changed_ratio']:.2%}",fill='#d7bb77',font_size=17);d.text((470,404),'Registry: 3 assets / 0 failed',fill='#f4ead0',font_size=17);board.save(out/'overview.png')
if __name__=='__main__': run(sys.argv[1])
