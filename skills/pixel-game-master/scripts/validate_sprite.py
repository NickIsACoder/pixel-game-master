import argparse, json, sys
from PIL import Image

def main():
    p=argparse.ArgumentParser(); p.add_argument('image'); p.add_argument('--width',type=int,required=True); p.add_argument('--height',type=int,required=True); p.add_argument('--cols',type=int); p.add_argument('--rows',type=int); p.add_argument('--allow-empty',action='store_true'); a=p.parse_args()
    if min(a.width,a.height)<=0: p.error('positive cell size required')
    im=Image.open(a.image); w,h=im.size; errors=[]; warnings=[]
    if w%a.width or h%a.height: errors.append('image dimensions are not divisible by cell size')
    cols,rows=w//a.width,h//a.height
    if a.cols is not None and cols!=a.cols: errors.append('column count mismatch')
    if a.rows is not None and rows!=a.rows: errors.append('row count mismatch')
    alpha=im.convert('RGBA').getchannel('A'); extrema=alpha.getextrema()
    if extrema[0]==255: warnings.append('no transparent pixels')
    empty=[]; edge=[]
    for y in range(rows):
        for x in range(cols):
            b=alpha.crop((x*a.width,y*a.height,(x+1)*a.width,(y+1)*a.height)).getbbox()
            if not b: empty.append([x,y])
            elif b[0]==0 or b[1]==0 or b[2]==a.width or b[3]==a.height: edge.append([x,y])
    if empty and not a.allow_empty: errors.append('empty frames')
    if edge: warnings.append('edge-touching frames require visual inspection')
    print(json.dumps(dict(size=[w,h],grid=[cols,rows],empty=empty,edge_touch=edge,errors=errors,warnings=warnings),indent=2)); return bool(errors)
if __name__=='__main__': sys.exit(main())
