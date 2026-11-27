import argparse,json,sys
from PIL import Image

def main():
    p=argparse.ArgumentParser(); p.add_argument('image'); p.add_argument('--size',type=int,required=True); p.add_argument('--cols',type=int); p.add_argument('--rows',type=int); p.add_argument('--margin',type=int,default=0); p.add_argument('--spacing',type=int,default=0); a=p.parse_args()
    if a.size<=0 or min(a.margin,a.spacing)<0: p.error('invalid grid parameters')
    im=Image.open(a.image); w,h=im.size; errors=[]; grid=[]
    for d,expected in zip((w,h),(a.cols,a.rows)):
        n=d-2*a.margin+a.spacing; step=a.size+a.spacing; count=n//step; grid.append(count)
        if count<1 or n%step: errors.append('dimension incompatible with grid')
        if expected is not None and count!=expected: errors.append('tile count mismatch')
    print(json.dumps(dict(size=[w,h],grid=grid,errors=errors,notes='Grid only; visually inspect tile seams and connectivity.'),indent=2)); return bool(errors)
if __name__=='__main__': sys.exit(main())
