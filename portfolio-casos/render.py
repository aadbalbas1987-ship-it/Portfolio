"""Genera vistas PNG a partir de resultados; requiere Pillow."""
import json,sys,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent
FONT=Path('/usr/share/fonts/truetype/dejavu')
THEMES={
 '01':('#ebf3f8','#ffffff','#142d45','#4b6378','#146a80','#3483a0','#bcdde5','classic'),
 '02':('#fdf1df','#fffaf2','#442716','#78513a','#9f4c12','#cc791d','#f8d39f','asymmetric'),
 '03':('#192439','#24334a','#f4f1ff','#becbe0','#bdb0ff','#b68bf0','#594580','dark'),
 '04':('#edf2e5','#fbfdf6','#293e26','#4c6144','#426041','#658557','#d4e2c5','sidebar'),
 '05':('#11192b','#202b44','#f3f6ff','#aabbd5','#65e6cb','#5ae3c6','#276760','terminal'),
}
def font(sz,b=False):
    fn='DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'
    if (FONT/fn).is_file():return ImageFont.truetype(str(FONT/fn),sz)
    return ImageFont.truetype(fn,sz)
def wrap(d,t,maxw,f):
    lines=[]; line=''
    for w in t.split():
        n=f'{line} {w}'.strip()
        if line and d.textlength(n,font=f)>maxw:lines.append(line);line=w
        else:line=n
    return '\n'.join(lines+[line])
def val(v):
    if abs(v)>=1e6:return f'{v/1e6:.1f} M'.replace('.',',')
    if abs(v)>=1e4:return f'{v/1e3:.1f} k'.replace('.',',')
    return f'{v:.1f}'.rstrip('0').rstrip('.').replace('.',',') if v%1 else str(int(v))
def render(folder):
    cfg=json.loads((folder/'dashboard.json').read_text());key=folder.name[:2]
    bg,panel,ink,mute,accent,stroke,light,mode=THEMES[key]
    im=Image.new('RGB',(1440,900),bg);d=ImageDraw.Draw(im)
    def txt(x,y,s,sz=22,b=False,col=None,anchor=None):
        d.text((x,y),str(s),font=font(sz,b),fill=col or ink,anchor=anchor)
    def box(r,color=panel,rad=22): d.rounded_rectangle(r,radius=rad,fill=color)
    # A shared grid, with tailored tile and chart arrangements.
    d.rectangle((0,0,1440,11),fill=accent)
    if mode in ('sidebar','terminal'): d.rectangle((0,11,25,900),fill=accent)
    txt(72,42,cfg['eyebrow'],20,True,accent)
    txt(1368,44,'ANDRÉS DÍAZ   /   PORTFOLIO DE DATOS',16,True,mute,'ra')
    for size in [56,52,47,42,36]:
        if d.textlength(cfg['title'],font=font(size,True))<=1296:break
    txt(72,82,cfg['title'],size,True)
    txt(74,155,cfg['subtitle'],21,False,mute)
    def card(x,y,w,h,k,i):
        box((x,y,x+w,y+h))
        if mode!='classic':d.rectangle((x+18,y+18,x+22,y+h-18),fill=stroke)
        start=x+(36 if mode!='classic' else 24)
        label,value,context=k
        tw=w-(start-x)-22
        for sz in (40,36,31,26):
            if d.textlength(str(value),font=font(sz,True))<=tw:break
        txt(start,y+15,wrap(d,label,tw,font(17,True)),17,True,mute)
        txt(start,y+48,value,sz,True,accent)
        txt(start,y+96,wrap(d,context,tw,font(15)),15,False,mute)
    def chart(x,y,w,h,cfg):
        box((x,y,x+w,y+h))
        ct=wrap(d,cfg['title'],w-44,font(23,True))
        txt(x+24,y+18,ct,23,True)
        linecount=ct.count('\n')
        txt(x+24,y+53+linecount*26,cfg['unit'],15,False,mute)
        labels=cfg['labels']; vals=cfg['values']; assert 0<len(vals)==len(labels)<=12 and all(type(v) in (int,float) and math.isfinite(v) for v in vals)
        start=y+90+linecount*26
        if cfg['kind']=='line':
            l,r,b=x+72,x+w-37,y+h-52
            top=start+13; vmax=max(vals);vmin=min(vals)
            floor=min(0,vmin);ceil=max(vmax,1)*1.17
            if vmax and vmin>=0 and (vmax-vmin)/vmax<.22: floor=vmin*.92
            if ceil<=floor:floor=ceil-1
            for i in range(4):
                g=top+(b-top)*i/3;v=ceil-(ceil-floor)*i/3
                d.line((l,g,r,g),fill=light,width=2);txt(l-9,g,val(v),13,False,mute,'rm')
            pts=[(l+(r-l)*i/max(1,len(vals)-1),b-(v-floor)/(ceil-floor)*(b-top)) for i,v in enumerate(vals)]
            if len(pts)>1:d.line(pts,fill=stroke,width=5,joint='curve')
            for (xx,yy),label in zip(pts,labels):
                d.ellipse((xx-4,yy-4,xx+4,yy+4),fill=accent)
                txt(xx,b+12,label,13,False,mute,'mt')
        elif mode=='dark' and cfg['title'].startswith('Saldo por tramo'):
            l,r,b=x+50,x+w-34,y+h-53
            step=(r-l)/len(vals); hi=max(vals)*1.18 or 1
            d.line((l,b,r,b),fill=light,width=2)
            for i,(lab,v) in enumerate(zip(labels,vals)):
                xx=l+(i+.5)*step; yy=b-v/hi*(b-start)
                d.rounded_rectangle((xx-step*.24,yy,xx+step*.24,b),radius=9,fill=stroke if i==len(vals)-1 else light)
                txt(xx,yy-9,val(v),15,True,ink,'mb');txt(xx,b+10,lab,14,False,mute,'mt')
        else:
            dd=(y+h-30-start)/len(vals)
            names=min(max(d.textlength(str(m),font=font(15)) for m in labels)+16,w*.40)
            l=x+25+names;r=x+w-79
            vmax=max(0,max(vals));vmin=min(0,min(vals)); span=vmax-vmin or 1
            zero=l+(r-l)*(-vmin)/span
            for i,(label,v) in enumerate(zip(labels,vals)):
                yy=start+i*dd
                txt(x+24,yy+dd/2,label,15,False,mute,'lm')
                end=zero+(r-l)*v/span; lo,hi=sorted((zero,end))
                d.rounded_rectangle((lo,yy+dd*.23,max(lo+2,hi),yy+dd*.77),radius=4,fill=stroke if i==0 else light)
                txt(x+w-23,yy+dd/2,val(v),14,True,ink,'rm')
    if mode=='sidebar':
        for i,k in enumerate(cfg['kpis']):card(72,211+173*i,406,145,k,i)
        for i,c in enumerate(cfg['charts']): chart(502,211+259*i,866,242,c)
    else:
        if mode=='asymmetric': widths=[486,386,386];chartw=[565,709]
        elif mode=='terminal':widths=[416,416,416];chartw=[766,508]
        else:widths=[416,416,416];chartw=[637,637]
        x=72
        for i,(w,k) in enumerate(zip(widths,cfg['kpis'])):card(x,211,w,133,k,i);x+=w+22
        x=72
        for w,c in zip(chartw,cfg['charts']):chart(x,366,w,346,c);x+=w+22
    box((72,738,1368,824),panel,16)
    txt(97,753,'LECTURA',15,True,accent)
    txt(97,779,wrap(d,cfg['insight'],1225,font(19)),19)
    txt(74,849,wrap(d,'FUENTE: '+cfg['source']+'  |  VISTA REPRODUCIBLE · NO ES CAPTURA DE POWER BI',1290,font(14)),14,False,mute)
    im.save(folder/'tablero.png',optimize=True)
if __name__=='__main__':
    folders=[BASE/s for s in sys.argv[1:]] or sorted(p for p in BASE.iterdir() if (p/'dashboard.json').is_file())
    for f in folders:render(f)
