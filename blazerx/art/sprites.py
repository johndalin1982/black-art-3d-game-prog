"""Builds the in-game sprite sheets from the chosen takes in gen/:  python blazerx/art/sprites.py OUTDIR  (then run ui.py)"""
from blz import *
import numpy as np, cv2
from PIL import ImageDraw
G=S+'/gen/'; OUT_DIR=sys.argv[1]; os.makedirs(OUT_DIR,exist_ok=True); MAG=(255,0,255); ASP=1.2; SS=6
load=lambda n: Image.open(G+n+'.png').convert('RGBA')
def despeck(im,keep=0.02):      # drop detached specks so they don't inflate the rotation circle
    a=np.array(im); m=(a[...,3]>127).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    big=[i for i in range(1,n) if st[i,4]>=keep*m.sum()]; a[~np.isin(l,big)]=0; a[...,3]=np.where(a[...,3]>127,255,0); return Image.fromarray(a)
def circle(im):                  # smallest enclosing circle in square-pixel space
    y,x=np.where(np.array(im)[...,3]>0); (cx,cy),r=cv2.minEnclosingCircle(np.float32(np.stack([x+.5,(y+.5)*ASP],1))); return cx,cy,r+.6
def spin(im,c,deg,W,H,scale,ASP=ASP):
    """clockwise rotation in square-pixel space, supersampled; returns rgb, alpha(bool)"""
    a=np.array(im).astype(np.float32); cx,cy=c; t=np.deg2rad(deg)
    X,Y=np.meshgrid((np.arange(W*SS)+.5)/SS-W/2,((np.arange(H*SS)+.5)/SS-H/2)*ASP); X/=scale; Y/=scale
    u=np.cos(t)*X+np.sin(t)*Y+cx; v=(-np.sin(t)*X+np.cos(t)*Y+cy)/ASP
    xi,yi=np.floor(u).astype(int),np.floor(v).astype(int); ok=(xi>=0)&(yi>=0)&(xi<im.width)&(yi<im.height)
    p=np.zeros((H*SS,W*SS,4),np.float32); p[ok]=a[yi[ok],xi[ok]]; al=p[...,3:]/255
    q=lambda z:z.reshape(H,SS,W,SS,-1).mean((1,3)); A=q(al); rgb=q(p[...,:3]*al)/np.maximum(A,1e-6); return rgb.round().astype(np.uint8),A[...,0]>=.5
KEYS=[MAG,(0,0,255),(255,0,0),(43,199,139),(43,199,183)]
def safe(rgb):                   # art must never hit a key colour by accident
    for k in KEYS:
        m=(rgb==k).all(-1); rgb[m]=np.where(np.array(k)>127,np.array(k)-6,np.array(k)+6)
    return rgb
def put(sh,c,r,W,H,rgb,m):
    o=np.zeros((H,W,3),np.uint8); o[:]=MAG; o[m]=safe(rgb.copy())[m]; sh[r*(H+1)+1:r*(H+1)+1+H,c*(W+1)+1:c*(W+1)+1+W]=o
def new(n): a=np.array(Image.open(R+n+'.PCX').convert('RGB')); return a
def save(n,a): Image.fromarray(a).save(f'{OUT_DIR}/{n}.PCX')
def blank(a): a[:]=MAG; return a
# --- ships
W,H=88,72; OUT=3; ships={'gryfon':'gryfon_5','raptor':'raptor_3'}
L,Rr=new('BLAZESHL'),new('BLAZESHR'); kern=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*OUT+1,)*2)
for (n,row,fw) in (('gryfon',0,15),('raptor',2,13)):
    im=despeck(load(ships[n])); g=np.array(im); g=np.pad(g,((0,12),(0,0),(0,0))); yy,xx=np.where(g[...,3]>0); mm=int((xx.min()+xx.max()+1)/2); tail=yy[abs(xx+.5-mm)<3].max(); g[tail:tail+9,mm,3]=255; cx,cy,r=circle(g); sc=min(1,(H/2*ASP-OUT*ASP)/r); print(n,ships[n],'radius',round(r,1),'scale',round(sc,2))
    a=np.array(im); ys,xs=np.where(a[...,3]>0); mid=(xs.min()+xs.max()+1)/2; col=ys[abs(xs+.5-mid)<3].max()+1
    fl=Image.new('RGBA',(im.width,im.height+40)); ImageDraw.Draw(fl).polygon([(mid-fw/2,col-4),(mid+fw/2-1,col-4),(mid+fw/2-2,col+3),(mid+2,col+12),(mid,col+15),(mid-2,col+12),(mid-fw/2+1,col+3)],fill=(1,1,1,255))
    for i in range(16):
        rgb,m=spin(im,(cx,cy),i*22.5,W,H,sc); _,f=spin(fl,(cx,cy),i*22.5,W,H,sc); ring=cv2.dilate(m.astype(np.uint8),kern)>0
        for sheet,sk,ek in ((L,(0,0,255),(43,199,139)),(Rr,(255,0,0),(43,199,183))):
            for thrust in (0,1):
                o=np.zeros((H,W,3),np.uint8); o[:]=MAG; o[ring]=sk
                if thrust: o[f]=ek
                o[m]=safe(rgb.copy())[m]; rr=row+4*thrust+i//12; cc=i%12
                sheet[rr*(H+1)+1:rr*(H+1)+1+H,cc*(W+1)+1:cc*(W+1)+1+W]=o
save('BLAZESHL',L); save('BLAZESHR',Rr)
# --- rotating sprites
for n,g,W,H in (('BLAZELAS','lasp_3',136,112),('BLAZEMAS','masp_4',64,56),('BLAZESAS','sas_2',32,24),('BLAZEWRM','wrm_1',104,88)):
    sh=blank(new(n)); im=despeck(load(g),.0 if n=='BLAZEWRM' else .02); cx,cy,r=circle(im)
    asp=ASP
    if n=='BLAZEWRM':
        y,x=np.where(np.array(im)[...,3]>0); asp=(x.max()-x.min()+1)/(y.max()-y.min()+1); cx=(x.max()+x.min()+1)/2; cy=(y.max()+y.min()+1)/2*asp; r=(x.max()-x.min()+1)/2
    sc=min(W/2,H/2*asp)/r; print(n,'scale',round(sc,2))
    for i in range(8): put(sh,i,0,W,H,*spin(im,(cx,cy),45*i,W,H,sc,asp))
    save(n,sh)
def still(n,ims,W,H):
    sh=blank(new(n))
    for i,im in enumerate(ims): a=np.array(im); put(sh,i,0,W,H,a[...,:3],a[...,3]>127)
    save(n,sh)
# --- alien: frame 3 is frame 1 mirrored, as in the original
f=[load(f'alnf{c}_102') for c in range(3)]; still('BLAZEALN',f+[f[1].transpose(0)],56,32)
# --- fuel cell: redrawn once, original running lights re-applied
base=np.array(load('ful_1')).astype(float); lo=[np.array(cell('BLAZEFUL',c,0,20,18)).astype(float) for c in range(3)]
ch=(lo[0]!=lo[1]).any(2)|(lo[0]!=lo[2]).any(2); fr=[]
for c in range(3):
    a=base.copy()
    for y,x in zip(*np.where(ch)):
        t=lo[c][y,x,:3]; bl=a[y*4:y*4+4,x*4:x*4+4]
        if y in(7,10) and x==9: bl[1:,:3]= [*t,255]
        else:
            lum=bl[...,:3].mean(-1,keepdims=True); bl[...,:3]=np.clip(t*np.clip(lum/max(np.median(lum),1),.75,1.25)+20*(lum>np.median(lum)),0,255)
    fr.append(Image.fromarray(a.astype(np.uint8)))
still('BLAZEFUL',fr,80,72)
# --- checks + previews
for n in ('BLAZESHL','BLAZESHR','BLAZELAS','BLAZEMAS','BLAZESAS','BLAZEWRM','BLAZEALN','BLAZEFUL'):
    a,b_=Image.open(R+n+'.PCX'),Image.open(f'{OUT_DIR}/{n}.PCX'); ha,hb=open(R+n+'.PCX','rb').read(128),open(f'{OUT_DIR}/{n}.PCX','rb').read(128)
    print(n,'size/mode ok',a.size==b_.size and a.mode==b_.mode,'header identical',ha==hb)
