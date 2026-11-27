import argparse,json
from pathlib import Path
from PIL import Image

def main():
    p=argparse.ArgumentParser(); p.add_argument('image'); p.add_argument('output',type=Path); p.add_argument('--width',type=int,required=True); p.add_argument('--height',type=int,required=True); a=p.parse_args()
    im=Image.open(a.image).convert('RGBA'); w,h=im.size
    if min(a.width,a.height)<=0 or w%a.width or h%a.height: p.error('invalid exact grid')
    a.output.mkdir(parents=True,exist_ok=True)
    frames=[]
    for y in range(h//a.height):
        for x in range(w//a.width):
            name=f'frame_{y:03d}_{x:03d}.png'; frames.append(dict(file=name,row=y,column=x))
    if any((a.output/f['file']).exists() for f in frames) or (a.output/'manifest.json').exists(): p.error('output files already exist; choose a new directory')
    for f in frames:
        x=f['column']*a.width; y=f['row']*a.height; im.crop((x,y,x+a.width,y+a.height)).save(a.output/f['file'])
    (a.output/'manifest.json').write_text(json.dumps(dict(frame_size=[a.width,a.height],order='row-major',frames=frames),indent=2),encoding='utf-8')
if __name__=='__main__': main()
