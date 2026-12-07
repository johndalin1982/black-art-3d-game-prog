"""Shared helpers: cut cells out of the original sheets and enlarge them with PixelLab /resize (needs PIXELLAB_TOKEN)."""
import sys,io,base64,re,json,os,time
from concurrent.futures import ThreadPoolExecutor
import pixellab as pl_lib
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__)); R=S+'/src/'   # the enlarged originals the sprites were redrawn from
def cell(sheet,c,r,w,h,strip=False):
    im=Image.open(R+sheet+'.PCX').convert('RGB'); o=Image.new('RGBA',(w,h))
    for y in range(h):
        for x in range(w):
            p=im.getpixel(((w*4+1)*c+1+x*4,(h*4+1)*r+1+y*4))
            if p==(255,0,255) or (strip and p[0]<40 and p[1]<40 and p[2]>100): continue
            o.putpixel((x,y),p+(255,))
    return o
def b64(im): b=io.BytesIO(); im.save(b,'PNG'); return {'type':'base64','base64':base64.b64encode(b.getvalue()).decode()}
sz=lambda i:{'width':i.width,'height':i.height}
def resize(src,desc,seed,out,strength=150,view='high top-down'):
    """2x then 2x with /resize; pads to the 16 px minimum and crops back"""
    if os.path.exists(out): return out
    w,h=src.size; pw,ph=max(w,16),max(h,16); ox,oy=(pw-w)//2,(ph-h)//2
    cur=Image.new('RGBA',(pw,ph)); cur.paste(src,(ox,oy))
    for k in (2,4):
        t=(pw*k,ph*k)
        body={'description':desc,'reference_image':b64(cur),'reference_image_size':sz(cur),'target_size':{'width':t[0],'height':t[1]},'view':view,'no_background':True,'init_image':b64(cur.resize(t,Image.NEAREST)),'init_image_strength':strength,'seed':seed}
        for _ in range(30):
            r=pl_lib.call('/resize',body)
            if r.get('_http_error')!=429: break
            time.sleep(8)
        if 'image' not in r: print('FAILED',out,json.dumps(r)[:300],flush=True); return None
        cur=Image.open(io.BytesIO(base64.b64decode(re.sub(r'^data:image/\w+;base64,','',r['image']['base64'])))).convert('RGBA')
        log={k2:v for k2,v in body.items() if 'image' not in k2 or k2.endswith('size') or k2.endswith('strength')}
        open(S+'/gen/log.jsonl','a').write(json.dumps({'endpoint':'resize','out':os.path.basename(out),**log})+'\n')
    cur.crop((ox*4,oy*4,(ox+w)*4,(oy+h)*4)).save(out); return out
def batch(jobs):
    with ThreadPoolExecutor(3) as p: list(p.map(lambda j:resize(*j[0],**j[1]),jobs))
def gens(): return pl_lib.call('/balance')['subscription']['generations']
def contact(rows,out,z=2,bg=(10,10,20)):
    ims=[[Image.open(p).convert('RGBA') if isinstance(p,str) else p for p in r if p and (not isinstance(p,str) or os.path.exists(p))] for r in rows]
    W=max(sum(i.width*z+10 for i in r) for r in ims); H=sum(max(i.height for i in r)*z+10 for r in ims)
    o=Image.new('RGB',(W,H),bg); y=5
    for r in ims:
        x=5
        for i in r: b=i.resize((i.width*z,i.height*z),0); o.paste(b,(x,y),b); x+=b.width+10
        y+=max(i.height for i in r)*z+10
    o.save(out)
