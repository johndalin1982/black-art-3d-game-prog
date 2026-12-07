"""Generates the sprite takes in gen/ with PixelLab. Takes that already exist are skipped, so this costs nothing to rerun."""
from blz import *
D={'gryfon':('BLAZESHL',0,0,22,18,1,'top-down alien crescent-shaped space fighter, curved green armoured wings pointing up, silver cockpit, panel lines, black space',5),
 'raptor':('BLAZESHL',0,2,22,18,1,'top-down grey metal space fighter pointing up, long narrow fuselage with a round nose, two curved rear wings, cyan glowing engine and cockpit panels, black space',5),
 'las':('BLAZELAS',0,0,34,28,0,'grey rocky cratered asteroid in space, lit from the left',3),
 'mas':('BLAZEMAS',0,0,16,14,0,'small grey rocky cratered asteroid in space, lit from one side',3),
 'sas':('BLAZESAS',0,0,8,6,0,'tiny grey rock, asteroid fragment in space',3),
 'ful':('BLAZEFUL',0,0,20,18,0,'top-down cross-shaped space station fuel cell, grey metal hub and four arms with blue and grey bands, docking pads at the ends',3),
 'aln':('BLAZEALN',0,0,14,8,0,'small alien flying saucer, white and grey hull with blue dome and cyan light',3),
 'wrm':('BLAZEWRM',0,0,26,22,0,'glowing blue swirling wormhole vortex in space, bright centre, dark ragged edges',2),
 'exp':('BLAZEEXP',3,0,28,22,0,'green explosion shockwave ring with dark smoke and sparks in space',2)}
if __name__=='__main__':
    b=gens(); jobs=[];rows=[]
    for n,(sh,c,r,w,h,s,d,k) in D.items():
        a=cell(sh,c,r,w,h,s); ps=[f'{S}/gen/{n}_{i}.png' for i in range(1,k+1)]
        jobs+=[((a,d,100+i,p),{}) for i,p in enumerate(ps,1)]; rows.append([a.resize((w*4,h*4),0)]+ps)
    batch(jobs); print('used',b-gens()); contact(rows,S+'/takes.png')
    # rocks again with a margin (art touching the canvas edge comes back cut off), and the alien's frames
    def pad(a,m): o=Image.new('RGBA',(a.width+2*m,a.height+2*m)); o.paste(a,(m,m)); return o
    b=gens(); jobs=[]; rows=[]
    for n,m in (('las',4),('mas',4),('sas',5)):
        sh,c,r,w,h,s,d,k=D[n]; a=pad(cell(sh,c,r,w,h),m); ps=[f'{S}/gen/{n}p_{i}.png' for i in range(1,5)]
        jobs+=[((a,d.replace('lit from one side','lit from the left')+', solid rounded boulder',200+i,p),{}) for i,p in enumerate(ps)]; rows.append([a.resize((a.width*4,a.height*4),0)]+ps)
    for n,fr,seeds in (('aln',4,(101,102))):
        sh,_,r,w,h,s,d,_=D[n]; src=[cell(sh,c,0,w,h) for c in range(fr)]; rows.append([x.resize((w*4,h*4),0) for x in src])
        for sd in seeds:
            ps=[f'{S}/gen/{n}f{c}_{sd}.png' for c in range(fr)]; jobs+=[((src[c],d,sd,ps[c]),{}) for c in range(fr)]; rows.append(ps)
    batch(jobs); print('used',b-gens(),'left',gens()); contact(rows,S+'/takes2.png')
