"""Hide Mark 1, Mark II or the OVOS egg in the old photos: real/ + guests/ -> images/photos/.

A new photo: put it in real/, give it a line in P (and perhaps EGG), and run this. /tmp/h.jpg shows each guest up close.
Never in front of a face. The caption says that somebody has sneaked in, and links to the real photo.
Needs opencv-python-headless and numpy. guests.py draws the guests again with Blender (bpy) from Mycroft's CAD files."""
import json,sys
from pathlib import Path
import cv2,numpy as np
HERE=Path(__file__).parent;ROOT=HERE.parent.parent
rng=np.random.default_rng(5);SP={}
for n in('s1','s2','s2h','s3'):
    i=cv2.imread(str(HERE/f'guests/{n}.png'),-1).astype('f4');y,x=np.where(i[...,3]>20);SP[n]=i[y.min():y.max()+1,x.min():x.max()+1][...,[0,3]]
# sprite, x of the middle, y of the feet, width (shares), mirrored
P={'washing-gold':('s1',.525,.895,.085,0),'ox-train':('s1',.80,.70,.10,1),'claim':('s1',.42,.90,.10,0),'hydraulic':('s1',.52,.785,.085,1),
'sail-sleds':('s2h',.535,.815,.065,0),'ship-in-ice':('s1',.33,.655,.085,0),'steamers':('s1',.625,.685,.10,1),'prospectors':('s1',.30,.885,.115,0),
'tramway':('s2h',.70,.70,.06,1),'sternwheeler':('s2h',.795,.482,.05,1),'dyea-trail':('s1',.345,.465,.10,1),'stage-sleigh':('s2h',.62,.745,.06,0),
'laundry':('s1',.172,.615,.085,0),'supper':('s1',.545,.80,.085,1),'dog-team':('s2h',.348,.425,.05,0),'haircuts':('s2',.785,.71,.095,1),'turkeys':('s1',.742,.69,.08,0)}
EGG={'washing-gold':(.405,.745,.032),'steamers':(.86,.822,.05),'prospectors':(.545,.885,.038),'laundry':(.335,.618,.027),'stage-sleigh':(.345,.76,.026),
'ship-in-ice':(.66,.665,.032),'turkeys':(.40,.612,.04),'haircuts':(.295,.815,.05),'dog-team':(.60,.70,.032),'hydraulic':(.645,.84,.032)}
def paste(g,sp,cx,fy,wd,fl):
    H,W=g.shape
    s=SP[sp][:,::-1].copy() if fl else SP[sp];w=int(wd*W);h=int(s.shape[0]*w/s.shape[1]);s=cv2.resize(s,(w,h),interpolation=cv2.INTER_AREA)
    x0=int(cx*W-w/2);y0=int(fy*H-h);r=g[max(0,y0-h):y0+2*h,max(0,x0-w):x0+2*w];lo,hi=np.percentile(r,3),np.percentile(r,97)
    lo=min(lo,90);hi=max(hi,150)
    a=np.zeros_like(g);o=np.zeros_like(g);a[y0:y0+h,x0:x0+w]=s[...,1]/255;v=np.clip(s[...,0]/255,0,1);v=v**.85 if sp=='s3' else np.clip((v-.10)/.84,0,1)**.95;o[y0:y0+h,x0:x0+w]=v
    a=cv2.GaussianBlur(a,(0,0),.7);o=cv2.GaussianBlur(o,(0,0),.7)
    sh=np.zeros_like(g);cv2.ellipse(sh,(int(cx*W),int(fy*H)-1),(int(w*.52),max(2,int(h*.10))),0,0,360,1,-1);sh=cv2.GaussianBlur(sh,(0,0),max(1.5,w*.035))*.55
    fine=r-cv2.GaussianBlur(r,(0,0),1.5);gr=min(9,max(3,np.median(np.abs(fine))*1.2))
    nz=cv2.GaussianBlur(rng.normal(0,1,g.shape).astype('f4'),(0,0),.8);nz/=nz.std()
    ob=lo+(hi*.97-lo)*o+nz*gr;out=g*(1-sh)+lo*.8*sh;out=out*(1-a)+ob*a
    return out
tiles=[]
for n,(sp,cx,fy,wd,fl) in P.items():
    g=cv2.imread(str(HERE/f'real/{n}.jpg'),0).astype('f4');H,W=g.shape
    out=paste(g,sp,cx,fy,wd,fl)
    if n in EGG: e=EGG[n];out=paste(out,'s3',*e,0)
    out=np.clip(out,0,255).astype('u1');cv2.imwrite(str(ROOT/f'images/photos/{n}.jpg'),out,[cv2.IMWRITE_JPEG_QUALITY,80,cv2.IMWRITE_JPEG_PROGRESSIVE,1])
    w=h=int(wd*W);q=int(w*2.4);cy=int(fy*H-h/2);cxx=int(cx*W);c=out[max(0,cy-q):cy+q,max(0,cxx-q):cxx+q];c=cv2.resize(c,(360,360));cv2.putText(c,n,(6,18),0,.5,255,2);cv2.putText(c,n,(6,18),0,.5,0,1);tiles.append(c)
while len(tiles)%6:tiles.append(np.zeros((360,360),'u1'))
cv2.imwrite('/tmp/h.jpg',np.vstack([np.hstack(tiles[i:i+6]) for i in range(0,len(tiles),6)]))
