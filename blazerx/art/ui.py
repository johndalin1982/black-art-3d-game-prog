"""Draws blazerx's text, interface and full-screen art from vectors at the game's native 1024x768.

    python blazerx/art/ui.py OUTDIR      # writes the .PCX files to OUTDIR (run sprites.py OUTDIR first)

Shapes are laid out in the original 320x200 coordinates (U() maps them to the screen) so everything stays where
chap09/blazer.c expects it. Needs Pillow, numpy and opencv-python.
"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); GAME=os.path.dirname(HERE); BOOK=os.path.join(os.path.dirname(GAME),'chap09')
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'out'); os.makedirs(OUT,exist_ok=True)
W,H=1024,768; SX,SY=3.2,3.84; MAG=(255,0,255); GREEN=(85,255,85); rng=np.random.default_rng(7)
def save(n,im): im.convert('RGB').save(os.path.join(OUT,n+'.PCX'))

# ---------------------------------------------------------------- lettering: strokes on a 4 x 6 grid
O_=[(1,0),(3,0),(4,1),(4,5),(3,6),(1,6),(0,5),(0,1),(1,0)]; P_=[(0,6),(0,0),(3,0),(4,1),(4,2.4),(3,3.4),(0,3.4)]; dot=lambda x,y:[(x,y),(x,y+.05)]
F={'A':[[(0,6),(0,1),(1,0),(3,0),(4,1),(4,6)],[(0,3.6),(4,3.6)]],'B':[[(0,3),(3.1,3),(4,2.1),(4,.9),(3.1,0),(0,0),(0,6),(3.1,6),(4,5.1),(4,3.9),(3.1,3)]],
'C':[[(4,1),(3,0),(1,0),(0,1),(0,5),(1,6),(3,6),(4,5)]],'D':[[(0,0),(3,0),(4,1),(4,5),(3,6),(0,6),(0,0)]],'E':[[(4,0),(0,0),(0,6),(4,6)],[(0,3),(3.2,3)]],'F':[[(4,0),(0,0),(0,6)],[(0,3),(3.2,3)]],
'G':[[(4,1),(3,0),(1,0),(0,1),(0,5),(1,6),(3,6),(4,5),(4,3.2),(2.3,3.2)]],'H':[[(0,0),(0,6)],[(4,0),(4,6)],[(0,3),(4,3)]],'I':[[(2,0),(2,6)],[(.7,0),(3.3,0)],[(.7,6),(3.3,6)]],
'J':[[(4,0),(4,5),(3,6),(1,6),(0,5),(0,4.3)]],'K':[[(0,0),(0,6)],[(4,0),(1,3),(4,6)],[(0,3),(1,3)]],'L':[[(0,0),(0,6),(4,6)]],'M':[[(0,6),(0,0),(2,2.6),(4,0),(4,6)]],'N':[[(0,6),(0,0),(4,6),(4,0)]],
'O':[O_],'P':[P_],'Q':[O_,[(2.5,4.3),(4.1,6.1)]],'R':[P_,[(2,3.4),(4,6)]],'S':[[(4,1),(3,0),(1,0),(0,1),(0,2),(1,3),(3,3),(4,4),(4,5),(3,6),(1,6),(0,5)]],'T':[[(0,0),(4,0)],[(2,0),(2,6)]],
'U':[[(0,0),(0,5),(1,6),(3,6),(4,5),(4,0)]],'V':[[(0,0),(2,6),(4,0)]],'W':[[(0,0),(.7,6),(2,2.6),(3.3,6),(4,0)]],'X':[[(0,0),(4,6)],[(4,0),(0,6)]],'Y':[[(0,0),(2,3),(4,0)],[(2,3),(2,6)]],'Z':[[(0,0),(4,0),(0,6),(4,6)]],
'0':[O_,[(1.2,4.4),(2.8,1.6)]],'1':[[(.7,1.3),(2,0),(2,6)],[(.7,6),(3.3,6)]],'2':[[(0,1),(1,0),(3,0),(4,1),(4,2.2),(0,6),(4,6)]],'3':[[(0,1),(1,0),(3,0),(4,1),(4,2.1),(3.1,3),(1.5,3)],[(3.1,3),(4,3.9),(4,5),(3,6),(1,6),(0,5)]],
'4':[[(3.1,6),(3.1,0),(0,4),(4,4)]],'5':[[(4,0),(0,0),(0,2.6),(3,2.6),(4,3.6),(4,5),(3,6),(1,6),(0,5)]],'6':[[(3.6,0),(1.2,0),(0,1.2),(0,5),(1,6),(3,6),(4,5),(4,3.8),(3,2.8),(0,2.8)]],'7':[[(0,0),(4,0),(1.6,6)]],
'8':[[(.9,3),(0,2.1),(0,.9),(.9,0),(3.1,0),(4,.9),(4,2.1),(3.1,3),(.9,3),(0,3.9),(0,5.1),(.9,6),(3.1,6),(4,5.1),(4,3.9),(3.1,3)]],'9':[[(.4,6),(2.8,6),(4,4.8),(4,1),(3,0),(1,0),(0,1),(0,2.2),(1,3.2),(4,3.2)]],
'!':[[(2,0),(2,3.9)],dot(2,5.9)],'"':[[(1.2,0),(1.2,1.5)],[(2.8,0),(2.8,1.5)]],'#':[[(1.2,.5),(1.2,5.5)],[(2.8,.5),(2.8,5.5)],[(0,2),(4,2)],[(0,4),(4,4)]],'$':[[(4,1.4),(3.2,.8),(.8,.8),(0,1.5),(0,2.3),(.8,3),(3.2,3),(4,3.7),(4,4.5),(3.2,5.2),(.8,5.2),(0,4.6)],[(2,0),(2,6)]],
'%':[[(4,0),(0,6)],dot(.6,.8),dot(3.4,5.2)],'&':[[(4,6),(.6,1.9),(.6,.9),(1.4,0),(2.2,0),(3,.9),(3,1.6),(0,4),(0,5.1),(.9,6),(2.4,6),(4,3.8)]],"'":[[(2,0),(2,1.5)]],'(':[[(3,0),(1.6,1.4),(1.6,4.6),(3,6)]],')':[[(1,0),(2.4,1.4),(2.4,4.6),(1,6)]],
'*':[[(2,1),(2,5)],[(.3,2),(3.7,4)],[(3.7,2),(.3,4)]],'+':[[(2,1.2),(2,4.8)],[(.2,3),(3.8,3)]],',':[[(2,5.4),(1.2,6.9)]],'-':[[(.5,3),(3.5,3)]],'.':[dot(2,5.9)],'/':[[(4,0),(0,6)]],':':[dot(2,1.7),dot(2,4.6)],';':[dot(2,1.7),[(2,4.6),(1.2,6)]],
'<':[[(3.6,.6),(.6,3),(3.6,5.4)]],'=':[[(.2,2),(3.8,2)],[(.2,4),(3.8,4)]],'>':[[(.4,.6),(3.4,3),(.4,5.4)]],'?':[[(0,1),(1,0),(3,0),(4,1),(4,2),(2,3.3),(2,4)],dot(2,5.9)],'@':[[(3,4),(1.4,4),(1.4,2),(3,2),(3,4),(4,4),(4,1),(3,0),(1,0),(0,1),(0,5),(1,6),(4,6)]],
'[':[[(3,0),(1.4,0),(1.4,6),(3,6)]],']':[[(1,0),(2.6,0),(2.6,6),(1,6)]],'\\':[[(0,0),(4,6)]],'^':[[(.5,2),(2,0),(3.5,2)]],' ':[],
'_':[]}     # blank on purpose: the game prints "CEASE_COMBAT!" and relies on it showing as a space
Q=8
def strokes(d,ch,x,y,w,h,t,k=Q,fill=255,square=False):
    """glyph ch with its outside edge on the box x,y,w,h and stroke width t (pixels; k = supersampling)"""
    m=t/2
    for pl in F[ch]:
        p=[((x+m+a/4*(w-t))*k,(y+m+b/6*(h-t))*k) for a,b in pl]; d.line(p,fill=fill,width=max(1,round(t*k)),joint='curve')
        for (a,b) in (p[0],p[-1]) if not square else (p[0],p[-1]):
            r=t*k/2
            if square: d.rectangle((a-r,b-r,a+r-1,b+r-1),fill=fill)
            else: d.ellipse((a-r,b-r,a+r-1,b+r-1),fill=fill)
def text_mask(size,items,k=Q):
    """items: (string, x, y, char w, char h, stroke, pitch) -> antialiased L mask"""
    m=Image.new('L',(size[0]*k,size[1]*k)); d=ImageDraw.Draw(m)
    for s,x,y,w,h,t,p in items:
        for i,c in enumerate(s): strokes(d,c,x+i*p,y,w,h,t,k)
    return m.resize(size,Image.BOX)
def tint(im,mask,col): im.paste(Image.new('RGB',im.size,col) if isinstance(col,tuple) else col,(0,0),mask)
def glow(im,mask,col,r=4,a=.45): tint(im,mask.filter(ImageFilter.GaussianBlur(r)).point(lambda v:int(v*a)),col)

# ---------------------------------------------------------------- font, HUD
def font():
    im=Image.new('RGB',(225,93)); items=[(chr(32+i),1+(i%16)*14+.5,1+(i//16)*23+2.5,12,16.5,2.3,0) for i in range(64)]
    tint(im,text_mask(im.size,items),GREEN); save('BLAZEFNT',im)
def hud():
    im=Image.new('RGB',(991,101)); lab=['','CLOAK','SCANNER','COMM LINK','SHIPS','ENERGY','SHIELDS']
    tint(im,text_mask(im.size,[(s,1+i*110+1,1+2,10,14,2.1,12) for i,s in enumerate(lab)]),GREEN)
    d=ImageDraw.Draw(im)
    for i in range(22):
        x0=1+(i%9)*110; y0=1+(2+i//9)*20; units=22-i
        for b in range(11):
            n=min(2,units-2*b)
            if n<=0: break
            f=b/10; h=round(4+f*13); x=x0+2+round(b*9.7); w=8 if n==2 else 4
            for r in range(h): d.line((x,y0+17-r,x+w-2,y0+17-r),fill=tuple(int(v*(.65+.35*r/max(h-1,1))) for v in (20+60*f,60+110*f,170+85*f)))
    save('BLAZEHU1',im)
    k=8; im=Image.new('RGB',(190*k,21*k)); d=ImageDraw.Draw(im)
    for f in (1,2):
        x=(1+f*27+1)*k; y=2*k; b=(x,y,x+23*k,y+16*k); d.rounded_rectangle(b,3*k,fill=(0,110,0)); d.rounded_rectangle((x+k,y+k,b[2]-k,b[3]-k),2.4*k,fill=(40,190,40)); c=(x+3*k,y+3*k,b[2]-3*k,b[3]-3*k)
        d.rounded_rectangle(c,1.6*k,fill=(0,28,0) if f==1 else (70,255,70))
        if f==2: d.rounded_rectangle((c[0]+k,c[1]+k,c[2]-k,c[1]+4*k),1.2*k,fill=(200,255,200))
    im=im.resize((190,21),Image.BOX); tint(im,text_mask(im.size,[(s,1+(3+i)*27+7,4,11,14,2.4,0) for i,s in enumerate('0123')]),GREEN); save('BLAZEHU2',im)

# ---------------------------------------------------------------- buttons, set-up display
def bevel(w,h,pressed=False,face=(188,190,196),k=4,b=2.5,r=2):
    im=Image.new('RGB',(w*k,h*k),(96,98,104)); d=ImageDraw.Draw(im); lo,hi=(112,114,122),(246,247,250)
    if pressed: lo,hi=hi,lo; face=tuple(int(v*.9) for v in face)
    W_,H_,B=w*k,h*k,b*k; d.polygon([(0,0),(W_,0),(W_-B,B),(B,B),(B,H_-B),(0,H_)],fill=hi); d.polygon([(W_,H_),(0,H_),(B,H_-B),(W_-B,H_-B),(W_-B,B),(W_,0)],fill=lo)
    g=np.linspace(1.05,.93,int(H_-2*B))[:,None,None]*np.array(face); im.paste(Image.fromarray(np.clip(np.repeat(g,int(W_-2*B),1),0,255).astype(np.uint8)),(int(B),int(B)))
    return im.resize((w,h),Image.BOX)
def page_button(label,lit):
    im=bevel(134,38,lit); m=text_mask(im.size,[(label,14+lit,12+lit,10,14,2.2,12.05)])
    if lit: glow(im,m,(20,120,20),2,.9); tint(im,m,(90,255,90))
    else: tint(im,m,(52,60,214))
    return im
def buttons():
    im=Image.new('RGB',(133,55),MAG)
    def arrow(w,h,lit,up):
        b=bevel(w,h,lit,b=2 if up else 2.5); k=8; m=Image.new('L',(w*k,h*k)); d=ImageDraw.Draw(m); s=lit*.6
        p=[(w*.24+s,h*.66+s),(w*.5+s,h*.32+s),(w*.76+s,h*.66+s)] if up else [(w*.36+s,h*.24+s),(w*.68+s,h*.5+s),(w*.36+s,h*.76+s)]
        p=[(x*k,y*k) for x,y in p]; t=2.4 if up else 3.6; d.line(p,fill=255,width=int(t*k),joint='curve')
        for x,y in (p[0],p[-1]): d.ellipse((x-t*k/2,y-t*k/2,x+t*k/2,y+t*k/2),fill=255)
        m=m.resize((w,h),Image.BOX)
        if lit: glow(b,m,(20,130,20),2,.9)
        tint(b,m,(90,255,90) if lit else (0,130,0)); return b
    for i in range(4): im.paste(arrow(29,23,i%2,False),(1+i*33,1))
    for i in range(2): im.paste(arrow(19,16,i,True),(1+i*33,28))
    save('BLAZEBT1',im)
    im=Image.new('RGB',(541,40),MAG)
    for i,(s,l) in enumerate((('NEXT PAGE',0),('NEXT PAGE',1),('PREV PAGE',0),('PREV PAGE',1))): im.paste(page_button(s,l),(1+i*135,1))
    save('BLAZEBT3',im)
def keyed(im,src,x,y):                      # hard-edged paste onto a magenta-keyed sheet
    src.putalpha(src.getchannel('A').point(lambda v:255 if v>127 else 0)); im.paste(src,(x,y),src)
def display():
    im=Image.new('RGB',(463,66),MAG)
    for n,cx in (('gryfon_5',55),('raptor_3',183)):
        s=Image.open(f'{HERE}/gen/{n}.png').convert('RGBA'); s=s.crop(s.getbbox()); s=s.resize((s.width,round(s.height*1.0)),0); keyed(im,s,1+cx-s.width//2,1+32-s.height//2)
    k=4
    for cx,col,n in ((55,(80,120,255),'1'),(183,(255,84,70),'2')):
        c=Image.new('RGBA',(100*k,60*k)); d=ImageDraw.Draw(c); R=lambda a,b,e,f,**q:d.rounded_rectangle((a*k,b*k,e*k,f*k),**q)
        R(2,17,30,21,radius=2*k,fill=col); R(70,17,98,21,radius=2*k,fill=col); R(22,8,48,30,radius=3*k,fill=(120,122,130)); R(23,9,47,28,radius=3*k,fill=(206,208,214)); R(52,8,78,30,radius=3*k,fill=(120,122,130)); R(53,9,77,28,radius=3*k,fill=(206,208,214)); R(46,13,54,25,radius=k,fill=(150,152,160))
        for x in (28,33,38,60,65,70): R(x,12,x+2,25,radius=k,fill=(150,152,160))
        c=c.resize((100,60),Image.BOX); keyed(im,c,232+cx-50,1+2); m=text_mask(im.size,[('COM'+n,232+cx-23,42,10,14,2.2,12)],4).point(lambda v:255 if v>110 else 0); tint(im,m,GREEN)
    save('BLAZEDIS',im)

# ---------------------------------------------------------------- screens
K=3                                          # supersampling for the full-screen art
U=lambda *p:[(x*SX*K,y*SY*K) for x,y in p]
class Layer:
    def __init__(s): s.im=Image.new('RGBA',(W*K,H*K)); s.d=ImageDraw.Draw(s.im)
    def poly(s,pts,c): s.d.polygon(U(*pts),fill=c)
    def rect(s,x0,y0,x1,y1,c,r=0): s.d.rounded_rectangle((*U((x0,y0))[0],x1*SX*K-1,y1*SY*K-1),r*K,fill=c)
    def line(s,pts,c,w): p=U(*pts); s.d.line(p,fill=c,width=int(w*K),joint='curve')
    def grad(s,pts,c0,c1,vert):              # polygon filled with a list of (t, grey) stops along one axis
        p=U(*pts); xs=[q[0] for q in p]; ys=[q[1] for q in p]; a,b=(min(ys),max(ys)) if vert else (min(xs),max(xs)); n=H*K if vert else W*K
        t=np.clip((np.arange(n)-a)/(b-a),0,1); v=np.interp(t,[q[0] for q in c0],[q[1] for q in c0]); g=np.broadcast_to(v[:,None] if vert else v[None,:],(H*K,W*K)); tc=np.array(c1 or (1,1,1.03))
        m=Image.new('L',s.im.size); ImageDraw.Draw(m).polygon(p,fill=255); s.im.paste(Image.fromarray(np.clip(g[...,None]*tc,0,255).astype(np.uint8)),(0,0),m)
    def down(s):
        a=np.array(s.im).astype(np.float32); al=a[...,3:]/255; q=lambda z:z.reshape(H,K,W,K,-1).mean((1,3)); A=q(al); return np.concatenate([q(a[...,:3]*al)/np.maximum(A,1e-6),A],2)
def over(bg,l,shadow=None,dark=.42,blur=5):
    if shadow:
        m=np.roll(l[...,3],(round(shadow[1]),round(shadow[0])),(0,1)); dx,dy=map(round,shadow)
        if dy>0:m[:dy]=0
        if dx<0:m[:,dx:]=0
        bg=bg*(1-dark*cv2.GaussianBlur(m,(0,0),blur)[...,None])
    return bg*(1-l[...,3:])+l[...,:3]*l[...,3:]
def plate(logo=True):
    """brushed metal wall with hazard stripes and the game's name"""
    o=np.array(Image.open(f'{BOOK}/BLAZEINT.PCX').convert('RGB')).astype(float); g=(o[...,0]==o[...,1])&(o[...,1]==o[...,2])&(o[...,0]>60); prof=np.array([np.median(o[y][g[y]][:,0]) if g[y].sum()>20 else np.nan for y in range(200)]); ok=~np.isnan(prof)
    v=cv2.GaussianBlur(np.interp(np.arange(H)/SY,np.where(ok)[0],prof[ok])[:,None],(1,0),0,sigmaY=14)
    n=rng.normal(size=(H,W+400)); br=cv2.GaussianBlur(n,(0,0),sigmaX=45,sigmaY=.6)[:,200:-200]; br/=br.std(); cl=cv2.GaussianBlur(rng.normal(size=(H,W)),(0,0),40); cl/=cl.std(); fine=rng.normal(size=(H,W))
    bg=np.repeat((v+3.2*br+3*cl+1.1*fine)[...,None],3,2)*np.array([.985,1,1.03])
    s=Layer(); Y,Kc=(232,206,0,255),(30,30,32,255)
    for x in (23,77,131.5,187,242.5,297):     # stripes lean 0.535 px per row
        e=lambda y,a:(x+a-.535*y,y); s.poly([e(0,0),e(0,40),e(48,40),e(48,0)],Y); s.poly([e(33,0),e(33,40),e(41,40),e(41,0)],Kc)
    for x in (23,77.4,132,187,241.3,294.5):
        e=lambda y,a:(x+a-.51*(y-154),y); s.poly([e(154,0),e(154,40.3),e(200,40.3),e(200,0)],Y); s.poly([e(161,0),e(161,40.3),e(169,40.3),e(169,0)],Kc)
    l=s.down(); wear=cv2.GaussianBlur(rng.normal(size=(H,W)),(0,0),1.6); wear/=wear.std(); big=cv2.GaussianBlur(rng.normal(size=(H,W)),(0,0),30); big/=big.std()
    l[...,:3]*=(1+.035*big+.012*br)[...,None]; l[...,3]*=np.where(wear+.55*big>3.0,.35,1); bg=over(bg,l,(0,2),.35,1.5)
    if logo:
        m=Image.new('L',(W*4,H*4)); d=ImageDraw.Draw(m); box=[('S',24,47),('T',54,76),('A',82,105),('R',111,133),('B',139,162),('L',168,190),('A',196,220),('Z',226,249),('E',253,276),('R',283,305)]
        F['s']=[[(4,0),(1,0),(0,1),(0,2),(1,3),(3,3),(4,4),(4,5),(3,6),(0,6)]]      # S with flat ends
        for c,a,b in box: strokes(d,c.replace('S','s'),a*SX,85*SY,(b-a)*SX,26*SY,17,4,square=True)
        m=np.array(m.resize((W,H),Image.BOX)).astype(np.float32)/255; y=np.clip((np.arange(H)-85*SY)/(26*SY),0,1)[:,None]
        col=np.stack([np.interp(y,[0,.45,.5,1],c)*np.ones((1,W)) for c in ([70,10,0,0],[120,40,10,0],[255,235,190,84])],2)
        dist=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); dist=cv2.GaussianBlur(np.minimum(dist,5),(0,0),.8); gy,gx=np.gradient(dist); light=np.clip((gx*.6+gy*.9),-1,1)*(dist<4.6)
        col=np.clip(col+light[...,None]*np.array([95,110,90]),0,255); bg=over(bg,np.dstack([col,m]),(-4,5),.6,2.5)
    return bg
def put_text(bg,items,col,g=None):
    im=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)); m=text_mask((W,H),items,4)
    if g: glow(im,m,g,3,.5)
    tint(im,m,col); return np.array(im).astype(float)
def title():
    w,h,s,p=13,22,2.8,16.2; first='BY ANDRE LAMOTHE'; mid=398+((len(first)-1)*p+w)/2          # both credits share a centre line
    items=[(c,mid-((len(c)-1)*p+w)/2,y,w,h,s,p) for c,y in ((first,458),('ENHANCED BY JOHN DALIN',496))]
    bg=put_text(plate(),[(c,x-2,y+2,*r) for c,x,y,*r in items],(8,20,8))                          # drop shadow
    save('BLAZEINT',Image.fromarray(np.clip(put_text(bg,items,GREEN),0,255).astype(np.uint8)))
def controls():
    bg=plate(); blue=(30,60,255,255)
    w=Layer()
    for i in range(3):
        x,y=74.5+5*i,15.5+4*i; w.line([(x,50),(x,y+1.2),(x+1.4,y),(167,y)],blue,3.2); w.line([(240,y),(321,y)],blue,3.2); w.line([(x-.22,50),(x-.22,y+1.2),(x+1.2,y-.2),(167,y-.2)],(130,160,255,255),.8); w.line([(240,y-.2),(321,y-.2)],(130,160,255,255),.8)
    bg=over(bg,w.down(),(-36,60),.25,2.5)
    c=Layer()                                 # link box: two handsets and the line between them
    for y in (13,22): c.grad([(186,y),(221,y),(221,y+5),(186,y+5)],[(0,90),(.3,215),(.6,170),(1,80)],None,True); c.rect(188,y+1.9,219,y+3.0,(60,255,60,255))
    for x in (166,219):
        c.rect(x,12,x+22,28,(88,90,98,255),3); c.grad([(x+.5,12.4),(x+21.5,12.4),(x+21.5,27.4),(x+.5,27.4)],[(0,236),(.1,206),(1,168)],None,True)
        s=1 if x<200 else -1; m=x+11; X=lambda a:m+s*a; h=(16,36,190,255); arc=[(X(1.5-4.2*np.sin(t)),20-5.2*np.cos(t)) for t in np.linspace(.15,np.pi-.15,24)]
        c.line(arc,h,7); c.d.rounded_rectangle((*[min(a,b) for a,b in zip(U((X(-.6),13.2))[0],U((X(4),17.4))[0])],*[max(a,b) for a,b in zip(U((X(-.6),13.2))[0],U((X(4),17.4))[0])]),2*K,fill=h); p,q=U((X(-.6),22.6))[0],U((X(4),26.8))[0]; c.d.rounded_rectangle((min(p[0],q[0]),p[1],max(p[0],q[0]),q[1]),2*K,fill=h)
    bg=over(bg,c.down(),(-36,60),.42,5)
    u=Layer(); cyl=[(0,90),(.25,250),(.5,190),(1,38)]
    for x in (72.6,77.6,82.6): u.grad([(x,48),(x+4,48),(x+4,60),(x,60)],cyl,None,False)
    u.grad([(71,59),(102,59),(102,171.5),(71,171.5)],[(0,96),(.04,150),(.28,142),(.30,236),(.38,214),(.40,166),(1,150)],None,False); u.rect(71,59,102,59.7,(214,216,222,255)); u.rect(71,170.8,102,171.5,(80,82,88,255))
    for i,y in enumerate((61,66,71,76,81,86,151,156,161,166)):
        x=84+(i>5); u.rect(x,y,x+15,y+3,(86,88,94,255),3); r=255-9*i; u.rect(x+1,y+.9,x+14,y+2.1,(r,24,18,255),2); u.rect(x+1.4,y+1,x+13.6,y+1.35,(255,150,130,255),1)
    for x in (84.5,93):
        for y in (91.5,97.5): u.rect(x,y,x+5.2,y+4.4,(100,102,108,255),3); u.rect(x+.3,y+.2,x+4.8,y+3.9,(232,234,238,255),3)
    u.grad([(236,78),(243,78),(243,92),(236,92)],[(0,70),(.3,220),(.5,120),(.7,220),(1,60)],None,True)
    # monitor: mitred frame with cut corners, then the tube
    L,T,Rr,B=101,50,236.6,184; l,tp,rt,b=110.2,59.4,223.8,173; cx,cy=7,6
    u.poly([(L+cx,T),(Rr-cx,T),(Rr,T+cy),(Rr,B-cy),(Rr-cx,B),(L+cx,B),(L,B-cy),(L,T+cy)],(60,62,66,255)); e=.35
    u.grad([(L+cx,T),(Rr-cx,T),(rt,tp),(l,tp)],[(0,40),(.25,96),(.8,206),(1,238)],None,True); u.grad([(L+cx,B),(Rr-cx,B),(rt,b),(l,b)],[(0,240),(.2,212),(.75,92),(1,36)],None,True)
    u.grad([(L,T+cy),(L,B-cy),(l,b),(l,tp)],[(0,246),(.3,214),(.65,124),(1,44)],None,False); u.grad([(Rr,T+cy),(Rr,B-cy),(rt,b),(rt,tp)],[(0,240),(.3,200),(.7,92),(1,34)],None,False)
    u.grad([(L,T+cy),(L+cx,T),(l,tp)],[(0,226),(1,120)],None,False); u.grad([(L,B-cy),(L+cx,B),(l,b)],[(0,214),(1,150)],None,False); u.grad([(Rr,T+cy),(Rr-cx,T),(rt,tp)],[(0,150),(1,56)],None,False); u.grad([(Rr,B-cy),(Rr-cx,B),(rt,b)],[(0,140),(1,44)],None,False)
    u.rect(110,59,224,173.3,(7,70,4,255),5)
    u.rect(239.6,65.8,320.4,98.6,(110,112,118,255),7); u.rect(240.4,66.3,320.4,97.9,(228,230,236,255),6); u.rect(242.2,67.4,318.2,96.8,(120,122,130,255),3); u.rect(242.8,67.8,317.5,96.3,(0,0,0,255),2)
    bg=over(bg,u.down(),(-36,42),.45,9)
    x0,x1,y0,y1=354,715,229,664; yy,xx=np.mgrid[y0:y1,x0:x1]; r=((xx-535)/230)**2+((yy-446)/270)**2; s=bg[y0:y1,x0:x1]; s*=(1.35-.5*r)[...,None]; s[(yy[:,0]%3)==0]*=.86     # tube glow + scan lines
    items=[(t,384,244+i*46.08,13,24,2.9,16) for i,t in enumerate(('PLAY SOLO','MAKE CONNECTION','WAIT FOR CONNECTION','SELECT SHIP','SET COMM PORT','MISSION BRIEFING','EXIT TO DOS'))]+[('STARBLAZER COMMAND',392,637,13,22,2.8,16)]
    save('BLAZECON',Image.fromarray(np.clip(put_text(bg,items,GREEN,(60,220,60)),0,255).astype(np.uint8)))
def briefing():
    bg=plate(False); p=Layer(); p.grad([(45,10),(286,10),(286,186),(45,186)],[(0,242),(.5,112),(.505,122),(1,242)],None,True)
    for a in ((45,10,286,10.8,252),(45,185.2,286,186,120)): p.rect(*a[:4],(a[4],)*3+(255,))
    p.rect(45,10,45.9,186,(250,250,252,255)); p.rect(285.1,10,286,186,(128,130,136,255)); p.rect(58,18.2,273.6,162.4,(84,86,92,255),5); p.rect(58.8,18.9,272.9,161.8,(0,0,0,255),4)
    for i in range(10): x=90+5*i; p.rect(x,11.2,x+3,17.4,(92,94,100,255),2); p.rect(x+.7,11.8,x+2.3,16.8,(255-13*i,22,16,255),2); p.rect(x+.9,12,x+1.4,16.4,(255,150,130,255),1)
    for x,y in ((49,14),(282,14),(49,181.5),(282,181.5)):
        cx,cy=U((x,y))[0]; r=6*K; p.d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(96,98,104,255)); p.d.ellipse((cx-r+K,cy-r+K,cx+r-K,cy+r-K),fill=(206,208,214,255)); p.d.line((cx-3.4*K,cy-2*K,cx+3.4*K,cy+2*K),fill=(90,92,98,255),width=int(1.6*K))
    bg=over(bg,p.down(),(-38,31),.45,8)
    o=np.array(Image.open(f'{BOOK}/BLAZEINS.PCX').convert('RGB')).astype(np.float32)[160:190,254:284]; m=((o[...,2]>60)&(o[...,0]<40)).astype(np.float32)          # the author's mark, traced smooth
    size=(round(30*SX*4),round(30*SY*4)); M=cv2.GaussianBlur(cv2.resize(m,size,interpolation=cv2.INTER_NEAREST),(0,0),13); A=cv2.resize((M>.48).astype(np.float32),(96,115),interpolation=cv2.INTER_AREA); X,Y=round(254*SX),round(160*SY); b=cv2.GaussianBlur(cv2.resize(np.where(m>0,o[...,2],0),(96,115),interpolation=cv2.INTER_LINEAR),(0,0),3)/np.maximum(cv2.GaussianBlur(cv2.resize(m,(96,115),interpolation=cv2.INTER_LINEAR),(0,0),3),.05)
    s=bg[Y:Y+115,X:X+96]; s[:]=s*(1-A[...,None])+np.dstack([b*.1,b*.2,np.clip(b,90,255)])*A[...,None]
    bg=put_text(bg,[('TAC COMM',176,45,10.6,19,2.5,12.9)],(214,30,30)); im=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)); im.paste(page_button('NEXT PAGE',0),(339,653)); im.paste(page_button('PREV PAGE',0),(592,653)); save('BLAZEINS',im)
def waite():
    """the publisher's splash, laid out on a 1280 x 960 tracing of the original"""
    k=3; f=.8*k; P=lambda q:[(x*f,y*f) for x,y in q]; size=(W*k,H*k); g=np.random.default_rng(5)
    o=np.array(Image.open(f'{BOOK}/WAITE.PCX').convert('RGB')).astype(np.float32)
    hole=np.zeros((200,320),np.uint8); hole[:27]=255; hole[38:160,18:308]=255; hole[158:192,48:278]=255; soft=cv2.inpaint(o.astype(np.uint8),hole,6,cv2.INPAINT_TELEA).astype(np.float32); bg=cv2.GaussianBlur(cv2.resize(soft,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),70)
    m=Image.new('L',size); d=ImageDraw.Draw(m)          # slanted flame-like streaks
    for _ in range(150):
        x,y=g.uniform(-60,1400),g.uniform(-60,1020); n=g.uniform(60,250); w=g.uniform(4,17); s=np.linspace(0,1,24); c=[(x-n*.36*a+10*np.sin(a*3),y+n*a) for a in s]; q=w*np.sin(np.pi*s)**.8*(1.25-s*.6); d.polygon(P([(a+b,z) for (a,z),b in zip(c,q)]+[(a-b,z) for (a,z),b in zip(c[::-1],q[::-1])]),fill=int(g.uniform(70,200)))
    m=np.array(m.resize((W,H),Image.BOX)).astype(np.float32)[...,None]/255; yy=np.linspace(0,1,H)[:,None,None]; bg=bg*(.62+.95*m)*(1.1-.45*abs(yy-.5)*1.4)
    def layer(): i=Image.new('RGBA',size); return i,ImageDraw.Draw(i)
    def comp(bg,i,sh=None,dark=.6,bl=6):
        a=np.array(i).astype(np.float32); al=a[...,3:]/255; q=lambda z:z.reshape(H,k,W,k,-1).mean((1,3)); A=q(al); return over(bg,np.concatenate([q(a[...,:3]*al)/np.maximum(A,1e-6),A],2),sh,dark,bl)
    i,d=layer(); lines=[0,24,48,72]
    for a in lines: d.line(P([(513+a*1.02,92),(560+a*.98,200)]),fill=(236,240,244,255),width=int(4.5*k*.8)); d.line(P([(762+a,700),(826+a*.95,852)]),fill=(236,240,244,255),width=int(4.5*k*.8))
    for y in (242,261): d.line(P([(440,y),(560,y)]),fill=(232,238,244,255),width=int(4.5*k*.8))
    bg=comp(bg,i)
    body=[(228,192),(430,192),(495,352),(572,192),(728,192),(800,352),(862,192),(1065,192),(880,757),(735,757),(645,545),(572,757),(410,757)]; bar=[(135,192),(212,192),(400,757),(325,757)]
    X,Y=np.meshgrid(np.arange(W)/.8,np.arange(H)/.8)
    def fill(poly,col,bv=7,amt=70):                     # polygon with a soft bevel
        z=Image.new('L',size); ImageDraw.Draw(z).polygon(P(poly),fill=255); z=np.array(z.resize((W,H),Image.BOX)).astype(np.float32)/255; D=cv2.GaussianBlur(np.minimum(cv2.distanceTransform((z>.5).astype(np.uint8),cv2.DIST_L2,5),bv),(0,0),.9); gy,gx=np.gradient(D); return np.dstack([np.clip(col+(np.clip(gx*.7+gy*.8,-1,1)*(D<bv-.3)*amt)[...,None],0,255),z])
    mix=lambda t,s:np.stack([np.interp(t,[q[0] for q in s],[q[1][c] for q in s]) for c in range(3)],2)
    along=(X-135-(Y-192)*.333)/77; bg=over(bg,fill(bar,mix(along,[(0,(60,200,226)),(.25,(176,244,250)),(.55,(170,196,222)),(.8,(70,120,170)),(1,(14,60,110))])),(10,14),.6,8)
    bg=over(bg,fill([(212,192),(230,192),(412,757),(400,757)],mix(X*0,[(0,(8,24,62)),(1,(8,24,62))]),2,20))
    t=(X-228-(Y-192)*.1)/820; col=mix(t,[(0,(124,196,206)),(.25,(58,150,164)),(.5,(16,122,138)),(.75,(40,146,152)),(1,(108,170,150))])*(1.06-.16*(Y-192)/565)[...,None]; bg=over(bg,fill(body,col,9,62),(10,14),.65,9)
    i,d=layer()
    for a in lines: d.line(P([(572+a,222),(780+a,738)]),fill=(120,224,236,150),width=int(4*k*.8))
    bg=comp(bg,i)
    i,d=layer(); C=[(168,0,112),(168,0,112),(182,62,140),(84,180,194),(58,136,164),(74,150,172),(52,82,132)]
    for r,cols in enumerate((range(7),range(1,7),range(2,6))):
        for c in cols:
            x,y=(738,808,884,957,1028,1100,1172)[c],213+67*r; b=C[c]; d.polygon(P([(x,y),(x+50,y),(x+50,y+50),(x,y+50)]),fill=b+(255,)); d.polygon(P([(x,y),(x+50,y),(x+46,y+4),(x+4,y+4),(x+4,y+46),(x,y+50)]),fill=tuple(min(255,int(v*1.25+34)) for v in b)+(255,)); d.polygon(P([(x+50,y+50),(x,y+50),(x+4,y+46),(x+46,y+46),(x+46,y+4),(x+50,y)]),fill=tuple(int(v*.6) for v in b)+(255,))
    bg=comp(bg,i,(-5,7),.7,3)
    for c0,xe in ((588,664),(660,694),(732,726)):       # three gold tubes, shaded across their width
        xs=np.linspace(80,xe,300); wv=lambda x:c0-18*np.cos(2*np.pi*(x-193)/197); i,d=layer()
        for w,dy,col_ in ((25,0,(66,56,6)),(21,-1,(128,108,14)),(14,-3,(176,152,30)),(6,-5,(232,214,120))):
            rr=w*f/2
            for x,y in P([(x,wv(x)+dy) for x in np.linspace(80,xe,1600)]): d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=col_+(255,))
        bg=comp(bg,i,(9,15),.6,5)
    def words(bg,s,font,box,top,bot,sh=(3,4)):
        ft=ImageFont.truetype(font,400); b=ft.getbbox(s); z=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(z).text((-b[0],-b[1]),s,font=ft,fill=255); x0,y0,x1,y1=[round(v*.8) for v in box]; z=np.array(z.resize((x1-x0,y1-y0),Image.LANCZOS)).astype(np.float32)/255
        A=np.zeros((H,W),np.float32); A[y0:y1,x0:x1]=z; tt=np.clip((np.arange(H)-y0)/(y1-y0),0,1)[:,None]*np.ones((1,W)); return over(bg,np.dstack([mix(tt,[(0,top),(1,bot)]),A]),sh,.85,2)
    T=lambda n,alt:n if os.path.exists(n) else alt
    W_='C:/Windows/Fonts/'; gara,fat=T(W_+'GARABD.TTF',W_+'georgiab.ttf'),T(W_+'ELEPHNT.TTF',W_+'georgiab.ttf')
    bg=words(bg,'The Waite Group Press',gara,(84,22,1188,133),(70,160,206),(250,254,255)); bg=words(bg,'TM',gara,(1192,27,1246,53),(214,206,170),(240,236,220),(1,1)); bg=words(bg,'TM',gara,(902,766,956,791),(214,206,170),(240,236,220),(1,1)); bg=words(bg,'Presents',fat,(198,840,1102,912),(255,255,255),(112,180,214))
    save('WAITE',Image.fromarray(np.clip(bg,0,255).astype(np.uint8)))
def starburst(sheet):
    """row 8 of the ship sheets: a twinkling star, hard-edged because the sheet is colour-keyed"""
    for i,(rx,ry,c) in enumerate(((7,7,3),(17,15,3),(43,35,4.2),(43,35,3.4),(28,24,3.2),(21,17,5.5))):
        y,x=np.mgrid[0:72,0:88]; x=abs(x-43.5); y=abs(y-35.5); hx=c*np.clip(1-x/rx,0,1)**1.6; hy=c*np.clip(1-y/ry,0,1)**1.6; r=np.hypot(x,y); on=((y<np.maximum(hx,.6))&(x<rx))|((x<np.maximum(hy,.6))&(y<ry))|(r<c*.95)
        v=np.clip(255-150*np.maximum(x/rx,y/ry)**.8,90,255); o=np.full((72,88,3),MAG,np.uint8); o[on]=np.dstack([v*.93,v*.97,v])[on].astype(np.uint8); sheet[8*73+1:9*73,i*89+1:(i+1)*89]=o
def ship_sheets(src):
    for n in ('BLAZESHL','BLAZESHR'): a=np.array(Image.open(f'{src}/{n}.PCX').convert('RGB')); starburst(a); save(n,Image.fromarray(a))
def explosion():
    """one noise field burning outwards, so the six frames flow into each other"""
    sh=np.full((90,792,3),MAG,np.uint8); y,x=np.mgrid[0:88,0:112]; dx,dy=(x-55.5),(y-43.5)*1.2; r=np.hypot(dx,dy); t=np.arctan2(dy,dx); g=np.random.default_rng(12)
    def fbm(n): return sum(cv2.resize(g.normal(size=(int(88/s)+3,int(112/s)+3)),(112,88),interpolation=cv2.INTER_CUBIC)*w for s,w in ((20,1),(10,.6),(5,.4),(2.5,.25)))/1.3
    a,b=fbm(0),fbm(1); ang=sum(g.normal()*np.cos(k*t+g.uniform(0,6.3))/k**.7 for k in range(2,12))
    for i,(R_,hole,heat) in enumerate(((11,0,1.25),(21,0,1.15),(31,5,1.0),(40,19,.8),(47,31,.58),(52,38,.36))):
        rr=r-ang*R_*.07-a*R_*.12; d=np.clip((R_-rr)/(R_*.35),0,1)*np.clip((rr-hole+4)/8,0,1); d=d-(.12+.11*i)*(b>.15+.0*i)*np.clip(b,0,1.4); T=heat*(d*1.25-.35*r/R_)+.16*a
        on=d>(.20,.22,.26,.30,.30,.16)[i]; c=np.zeros((88,112,3)); st=[-9,.05,.2,.38,.6,.85,9]; 
        for k in range(3): c[...,k]=np.interp(np.clip(T,0,1.1),[0,.12,.28,.45,.68,.95],[[38,62,20,20,120,240],[40,66,96,200,255,255],[40,64,24,24,90,220]][k])
        sp=g.random((88,112))<.0035*(i>0); sp=cv2.dilate(sp.astype(np.uint8),np.ones((2,2),np.uint8))>0; sp&=(r<R_*1.12)&(r>R_*.7)&~on; c[sp]=(90,230,80); on|=sp
        o=np.full((88,112,3),MAG,np.uint8); o[on]=c[on].astype(np.uint8); sh[1:89,1+i*113:1+i*113+112]=o
    save('BLAZEEXP',Image.fromarray(sh))
if __name__=='__main__':
    font(); hud(); buttons(); display(); title(); controls(); briefing(); waite(); ship_sheets(OUT); explosion()
