import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BLUE=(92,140,214); BLUE2=(150,185,235); PEARL=(246,242,234); GOLD=(232,196,120); GOLD2=(214,170,92); RED=(226,110,110)

def sphere(r, color, sy=1.15, taper=0.12, alpha=255, gloss=0.9):
    w=int(2*r)+4; h=int(2*r*sy)+4
    y,x=np.mgrid[0:h,0:w].astype(np.float32)
    nx=(x-w/2)/r; ny=(y-h/2)/(r*sy)
    nx=nx/(1-taper*np.clip(ny,0,1))          # narrower at bottom -> balloon shape
    d=nx*nx+ny*ny
    inside=np.clip((1-d)*r*0.5,0,1)
    nz=np.sqrt(np.clip(1-d,0,1))
    L=np.array([-0.45,-0.6,0.66]); L/=np.linalg.norm(L)
    diff=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1)
    shade=0.55+0.55*diff
    rim=np.clip(d-0.75,0,1)*1.2               # soft bounce light on rim
    spec=np.exp(-(((nx+0.35)**2+(ny+0.42)**2)/0.025))*gloss
    c=np.array(color,np.float32)
    rgb=c[None,None,:]*shade[...,None]+rim[...,None]*40+spec[...,None]*(255-c*0.6)
    rgb=np.clip(rgb,0,255)
    a=inside*alpha
    return Image.fromarray(np.dstack([rgb,a]).astype(np.uint8),'RGBA')

def bezier(p, n=80):
    p=np.array(p,float); t=np.linspace(0,1,n)[:,None]
    return ((1-t)**3)*p[0]+3*((1-t)**2)*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]

class Frame:
    def __init__(s,W,H):
        s.W,s.H,s.u=W,H,H/1000
        s.back=Image.new('RGBA',(W,H),(0,0,0,0)); s.img=Image.new('RGBA',(W,H),(0,0,0,0))
        s.rng=random.Random(35)
    def P(s,corner,dx,dy):
        x=dx*s.u if 'l' in corner else s.W-dx*s.u
        y=dy*s.u if 't' in corner else s.H-dy*s.u
        return x,y
    def paste(s,im,cx,cy,layer=None):
        layer=layer or s.img
        layer.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
    def balloon(s,corner,dx,dy,r,color,stringlen=150):
        x,y=s.P(corner,dx,dy); r*=s.u
        b=sphere(r,color)
        hb=b.height/2
        d=ImageDraw.Draw(s.back)
        k=int(r*0.13)
        # knot + string
        pts=bezier([(x,y+hb-2),(x+r*0.3,y+hb+stringlen*s.u*0.35),(x-r*0.3,y+hb+stringlen*s.u*0.7),(x+r*0.1,y+hb+stringlen*s.u)])
        d.line([tuple(p) for p in pts],fill=(200,190,170,200),width=max(2,int(2.2*s.u)))
        d.polygon([(x-k,y+hb+k*1.1),(x+k,y+hb+k*1.1),(x,y+hb-k*0.6)],fill=tuple(int(c*0.85) for c in color)+(255,))
        s.paste(b,x,y)
    def bead(s,corner,dx,dy,r,color):
        x,y=s.P(corner,dx,dy); s.paste(sphere(r*s.u,color,sy=1,taper=0,gloss=1.1),x,y)
    def leaf(s,x,y,ang,L,color):
        w=int(L*0.42); h=int(L)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        nx=(xx-w/2)/(w/2); ny=(yy-h/2)/(h/2)
        prof=np.clip(1-ny*ny,0,1)**0.6
        inside=np.clip((prof-np.abs(nx))*w*0.3,0,1)
        shade=0.7+0.45*np.clip(-nx*0.6-ny*0.4+0.3,0,1)
        vein=np.exp(-(nx**2)/0.004)*0.25
        c=np.array(color,np.float32)
        rgb=np.clip(c*shade[...,None]+vein[...,None]*70,0,255)
        im=Image.fromarray(np.dstack([rgb,inside*255]).astype(np.uint8),'RGBA').rotate(ang,expand=True,resample=Image.BICUBIC)
        s.paste(im,x,y)
    def laurel(s,ctrl,color,n=11,L=70,flip=1):
        pts=bezier([s.P(*c) for c in ctrl],200)
        d=ImageDraw.Draw(s.img)
        d.line([tuple(p) for p in pts],fill=tuple(int(c*0.8) for c in color)+(255,),width=int(6*s.u))
        for i in range(1,n+1):
            j=int(i/(n+1)*199); p=pts[j]; q=pts[min(j+3,199)]
            tang=math.degrees(math.atan2(-(q[1]-p[1]),q[0]-p[0]))
            sc=(1-i/(n+2)*0.45)
            for side in (-1,1):
                a=tang-90+side*48
                off=L*s.u*sc*0.42
                lx=p[0]+math.cos(math.radians(a+90))*off; ly=p[1]-math.sin(math.radians(a+90))*off
                s.leaf(lx,ly,a,L*s.u*sc,color)
    def ribbon(s,ctrl,color,width=26,twists=5):
        pts=bezier([s.P(*c) for c in ctrl],260)
        d=ImageDraw.Draw(s.img)
        for i in range(len(pts)-1):
            p,q=pts[i],pts[i+1]; t=i/len(pts)
            dx,dy=q-p; l=math.hypot(dx,dy) or 1; nx,ny=-dy/l,dx/l
            tw=math.cos(t*twists*math.pi*2)
            w=width*s.u*(0.25+0.75*abs(tw))*(1-0.5*t)
            sh=0.62+0.45*abs(tw)
            col=tuple(int(min(255,c*sh)) for c in color)+(255,)
            q2=pts[min(i+2,len(pts)-1)]
            d.polygon([(p[0]+nx*w/2,p[1]+ny*w/2),(q2[0]+nx*w/2,q2[1]+ny*w/2),(q2[0]-nx*w/2,q2[1]-ny*w/2),(p[0]-nx*w/2,p[1]-ny*w/2)],fill=col)
    def sparkle(s,corner,dx,dy,r,color=(255,236,190)):
        x,y=s.P(corner,dx,dy); r*=s.u
        g=Image.new('RGBA',(int(r*4),int(r*4)),(0,0,0,0)); d=ImageDraw.Draw(g); c=r*2
        d.ellipse([c-r*0.6,c-r*0.6,c+r*0.6,c+r*0.6],fill=color+(110,))
        g=g.filter(ImageFilter.GaussianBlur(r*0.35)); d=ImageDraw.Draw(g)
        t=r*0.16
        d.polygon([(c,c-r),(c+t,c-t),(c+r,c),(c+t,c+t),(c,c+r),(c-t,c+t),(c-r,c),(c-t,c-t)],fill=color+(255,))
        s.paste(g,x,y)
    def in_center(s,x,y):
        bx=max(s.W*0.10,260*s.u); by=s.H*0.16
        return bx<x<s.W-bx and by<y<s.H-by
    def confetti(s,n):
        d=ImageDraw.Draw(s.img); cols=[BLUE,BLUE2,GOLD,PEARL,GOLD2,RED]
        k=0
        while k<n:
            x=s.rng.uniform(0,s.W); y=s.rng.uniform(0,s.H)
            if s.in_center(x,y): continue
            k+=1; c=s.rng.choice(cols); a=s.rng.uniform(0,math.pi)
            if s.rng.random()<0.55:
                l=s.rng.uniform(8,16)*s.u; w=l*0.45
                pts=[(x+math.cos(a)*l/2-math.sin(a)*w/2*sx, y+math.sin(a)*l/2+math.cos(a)*w/2*sx) for sx in (1,-1)]
                pts+= [(x-math.cos(a)*l/2-math.sin(a)*w/2*sx, y-math.sin(a)*l/2+math.cos(a)*w/2*sx) for sx in (-1,1)]
                d.polygon(pts,fill=c+(230,))
            else:
                r=s.rng.uniform(3,6)*s.u; d.ellipse([x-r,y-r,x+r,y+r],fill=c+(220,))
    def shadow(s):
        a=Image.alpha_composite(s.back,s.img).getchannel('A').filter(ImageFilter.GaussianBlur(14*s.u))
        sh=Image.new('RGBA',(s.W,s.H),(40,60,110,0)); sh.putalpha(a.point(lambda v:int(v*0.22)))
        out=Image.new('RGBA',(s.W,s.H),(0,0,0,0)); out.alpha_composite(sh,(int(6*s.u),int(12*s.u)))
        out.alpha_composite(s.back); out.alpha_composite(s.img); return out

def build(W,H):
    f=Frame(W,H)
    f.confetti(int(75*W/H))
    # bottom laurels sweeping up the sides
    f.laurel([('bl',40,10),('bl',10,180),('bl',30,330),('bl',90,470)],GOLD,n=9,L=78)
    f.laurel([('br',40,10),('br',10,180),('br',30,330),('br',90,470)],GOLD,n=9,L=78)
    # top ribbons
    f.ribbon([('tl',-10,40),('tl',160,-20),('tl',260,140),('tl',420,40)],BLUE2,width=30)
    f.ribbon([('tl',0,110),('tl',70,190),('tl',30,300),('tl',90,380)],GOLD,width=24,twists=4)
    f.ribbon([('tr',-10,50),('tr',150,-10),('tr',280,130),('tr',440,30)],GOLD,width=28)
    f.ribbon([('tr',0,120),('tr',80,200),('tr',20,300),('tr',100,400)],BLUE2,width=22,twists=4)
    # big balloon clusters bottom corners (asymmetric)
    for c,dx,dy,r,col in [('bl',250,250,78,PEARL),('bl',120,330,95,BLUE),('bl',300,140,62,GOLD),('bl',90,140,70,BLUE2),
                          ('br',110,320,100,GOLD),('br',260,240,72,BLUE),('br',300,120,58,PEARL),('br',100,150,74,BLUE2)]:
        f.balloon(c,dx,dy,r,col,stringlen=140)
    # small balloons top corners
    for c,dx,dy,r,col in [('tl',110,150,46,BLUE),('tl',200,105,36,GOLD),('tr',120,160,48,PEARL),('tr',215,110,36,BLUE)]:
        f.balloon(c,dx,dy,r,col,stringlen=80)
    # pearl/gold beads at bottom corners
    for c,dx,dy,r,col in [('bl',200,40,26,GOLD),('bl',260,30,18,PEARL),('bl',330,35,14,BLUE2),('bl',150,60,16,PEARL),
                          ('br',190,45,28,PEARL),('br',255,30,18,GOLD),('br',320,32,13,BLUE),('br',140,62,15,GOLD)]:
        f.bead(c,dx,dy,r,col)
    for c,dx,dy,r in [('tl',330,90,22),('tl',60,260,14),('tr',340,95,20),('tr',50,280,15),('bl',380,110,16),('br',390,120,18),('bl',40,420,12),('br',36,440,13)]:
        f.sparkle(c,dx,dy,r)
    return f.shadow()

if __name__=='__main__':
    out=sys.argv[1]
    m=build(3840,2160); m.save(out+'/anniversary_master_16x9.png')
    a=build(2048,1548); a.save(out+'/anniversary_4x3_full.png')
    small=a.resize((512,387),Image.LANCZOS)
    al=small.getchannel('A').point(lambda v:int(v*38/255)); small.putalpha(al)  # match other frames' faintness
    small.save(out+'/anniversary.png')
    # preview on brand blue
    for name,im in [('preview_master.png',m.resize((1280,720),Image.LANCZOS)),('preview_app.png',small.resize((1024,774),Image.LANCZOS))]:
        bg=Image.new('RGBA',im.size,(15,83,170,255)); bg.alpha_composite(im); bg.convert('RGB').save(out+'/'+name)
    A=np.array(m.getchannel('A'))
    print('coverage',round((A>8).mean(),3))
    h,w=A.shape; c=A[int(h*0.2):int(h*0.8),int(w*0.2):int(w*0.8)]; print('center alpha max',c.max())
