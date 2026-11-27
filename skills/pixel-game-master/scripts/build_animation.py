import argparse
from pathlib import Path
from PIL import Image

def main():
    p=argparse.ArgumentParser(); p.add_argument('frames',type=Path); p.add_argument('output',type=Path); p.add_argument('--duration',type=int,default=100); a=p.parse_args()
    paths=sorted(a.frames.glob('*.png'))
    if not paths or a.duration<=0 or a.output.suffix.lower()!='.gif': p.error('PNG frames, positive duration and .gif output required')
    if a.output.exists(): p.error('output exists')
    frames=[Image.open(f).convert('RGBA') for f in paths]
    if len({f.size for f in frames})!=1: p.error('frame sizes differ')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    frames[0].save(a.output,save_all=True,append_images=frames[1:],duration=a.duration,loop=0,disposal=2,optimize=False)
if __name__=='__main__': main()
