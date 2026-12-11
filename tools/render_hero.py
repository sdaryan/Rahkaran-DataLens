"""Procedural orthographic hero. Run: python3 render_hero.py OUTPUT.mp4
Requires cairocffi, Cairo, FFmpeg/libx264, DejaVu Sans and DejaVu Sans Mono.
"""
import math as m, sys, subprocess as sp
import cairocffi as ca
W,H=3840,2160
FPS,N=60,240
TAU=2*m.pi
surface=ca.ImageSurface(ca.FORMAT_RGB24,W,H)
c=ca.Context(surface); c.scale(3,3)
cyan='#62eee2'; orange='#ff985e'; ink='#0b212b'; pale='#d6eee9'
def col(s,a=1):
    c.set_source_rgba(*(int(s[i:i+2],16)/255 for i in (1,3,5)),a)
def path(points,close=False):
    c.new_path();c.move_to(*points[0]);
    for p in points[1:]: c.line_to(*p)
    if close:c.close_path()
def line(points,s,w=1,a=1):
    path(points);col(s,a);c.set_line_width(w);c.stroke()
def shape(points,s,edge=None,a=1):
    path(points,True);col(s,a);c.fill_preserve()
    if edge: col(edge,.7);c.set_line_width(.85);c.stroke()
    else:c.new_path()
def txt(x,y,v,size,s=pale,bold=False,mono=False):
    c.select_font_face('DejaVu Sans Mono' if mono else 'DejaVu Sans',ca.FONT_SLANT_NORMAL,ca.FONT_WEIGHT_BOLD if bold else ca.FONT_WEIGHT_NORMAL); c.set_font_size(size);col(s);c.move_to(x,y);c.show_text(v)
def glow(x,y,r,s,a):
    g=ca.RadialGradient(x,y,0,x,y,r);rgb=[int(s[i:i+2],16)/255 for i in (1,3,5)];g.add_color_stop_rgba(0,*rgb,a);g.add_color_stop_rgba(.45,*rgb,a*.32);g.add_color_stop_rgba(1,*rgb,0);c.set_source(g);c.rectangle(x-r,y-r,2*r,2*r);c.fill()
def dot(p,r,s):
    c.arc(*p,r,0,TAU);col(s);c.fill()
def frame(t):
    col('#07131b');c.paint();glow(830,350,520,'#146b74',.32)
    ang=.63+.095*m.sin(t);co,si=m.cos(ang),m.sin(ang);pitch=.46+.027*m.cos(t)
    def P(x,y,z=0):return (798+co*x-si*y,392+pitch*(si*x+co*y)-z)
    def ring(x,y,z,r,n=80):return [P(x+r*m.cos(i*TAU/n),y+r*m.sin(i*TAU/n),z) for i in range(n)]
    def slab(x,y,z,r,h,color):
        pts=ring(x,y,z,r,6);low=ring(x,y,z-h,r,6)
        for i in sorted(range(6),key=lambda i:pts[i][1]+pts[(i+1)%6][1]):
            j=(i+1)%6;shape([pts[i],pts[j],low[j],low[i]],'#102630',color)
        shape(pts,'#163039',color)
    for i in range(-400,401,40):
        for ends in [((i,-280),(i,280)),((-400,i),(400,i))]:line([P(*p) for p in ends],'#35515a',.6,.46)
    nodes=[(-269,-111,'01',cyan),(178,-222,'02',orange),(-141,225,'03',orange),(276,122,'04',cyan)]
    for k,(x,y,num,s) in enumerate(nodes):
        coords=[(0,0),(x*.38,0),(x*.38,y*.55),(x,y*.55),(x,y)]
        for j in (-6,0,6):
            q=[P(xx+j,yy+j,3) for xx,yy in coords];line(q,s,4,.08);line(q,s,.9,.63)
        pts=[P(u,v,3) for u,v in coords];ds=[m.dist(a,b) for a,b in zip(pts,pts[1:])]
        for offset in (0,.5):
            progress=((t/TAU*(1 if k%2==0 else -1)+k*.19+offset)%1)*sum(ds)
            for idx,d in enumerate(ds):
                if progress<=d:
                    a,b=pts[idx:idx+2];p=tuple(a[i]+(b[i]-a[i])*progress/d for i in (0,1));glow(*p,10,s,.6);dot(p,2.1,'#effff8');break
                progress-=d
    def card(x,y,num,s):
        slab(x,y,4,47,6,s);h=52+2*m.sin(t+int(num));cx,cy=P(x,y,h);line([P(x,y,7),(cx,cy)],s,1,.65)
        for dx,dy in [(4,5),(0,0)]:
            xx=cx-58+dx;yy=cy-29+dy;pts=[(xx,yy+7),(xx+105,yy-6),(xx+116,yy+2),(xx+116,yy+49),(xx,yy+63)];shape(pts,'#102630' if dx else '#12333c',s,.94)
        txt(xx+12,yy+23,'VIEW   /  '+num,9,s,mono=True);txt(xx+11,yy+47,('Sales','Stock','Buys','Moves')[int(num)-1],14,bold=True);line([(xx+63+i*4,yy+39-((i*7+int(num))%11)) for i in range(10)],s,1.4)
    def core():
        glow(*P(0,0),130,cyan,.25)
        for r in (103,112):line(ring(0,0,1,r)+[P(r,0,1)],cyan,.75,.5)
        slab(0,0,15,95,12,cyan)
        for k in range(3):
            z=35+k*22;cx,cy=P(0,0,z);r=70;ry=pitch*r
            pts=[(cx+r*m.cos(a*m.pi/42),cy+ry*m.sin(a*m.pi/42)) for a in range(43)];shape(pts+[(x,y+17) for x,y in reversed(pts)],'#16414a',cyan);shape(ring(0,0,z,r),'#183d47',cyan)
            for i in range(4):dot((cx+29+i*5,cy+ry+4-i*2),1.15,orange if i==3 else cyan)
        cx,cy=P(0,0,80);line(ring(0,0,80,54)+[P(54,0,80)],cyan,.8,.65);txt(cx-39,cy+5,'Rahkaran',16,pale,True)
    for _,fn in sorted([(P(x,y)[1],lambda x=x,y=y,n=n,s=s:card(x,y,n,s)) for x,y,n,s in nodes]+[(392,core)],key=lambda it:it[0]):fn()
    # Screen-space instrumentation stays legible while the camera moves.
    line([(52,64),(1228,64)],'#36515a',1);dot((58,43),3,cyan);txt(72,47,'SDARYAN     /     DATA SYSTEMS',11,cyan,mono=True);txt(1050,47,'FIG. 01   /   LENS',11,'#95b6ba',mono=True)
    txt(50,207,'FIELD NOTES     /     001',12,orange,mono=True);txt(46,285,'Rahkaran-',59,pale,True);txt(48,344,'DataLens',53,cyan);line([(52,373),(309,373)],'#3b5960');txt(52,405,'Sales and inventory reporting',17,'#bed4d4');txt(52,435,'EXTRACT  /  STORE  /  REPORT',10,'#829fa5',mono=True)
    for i,(s,label) in enumerate([(cyan,'OUTBOUND REQUEST'),(orange,'RETURN STREAM')]):
        y=555+i*22;line([(53,y),(77,y)],s,2);txt(87,y+4,label,10,'#b2c7c8',mono=True)
    line([(52,649),(1228,649)],'#36515a');txt(52,680,'NETWORK TOPOLOGY     /     LOGICAL VIEW',11,'#9db5b8',mono=True);txt(1001,680,'ERP CORE   +   04 INTERFACES',11,'#9db5b8',mono=True)
    for i in range(45):line([(786+i*10,626),(786+i*10,626-(8 if i%5==0 else 3))],'#44636b',.8)
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','ultrafast','-crf','17','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart',sys.argv[1]]
with sp.Popen(cmd,stdin=sp.PIPE) as proc:
    for i in range(N):frame(TAU*i/N);surface.flush();proc.stdin.write(surface.get_data())
    proc.stdin.close();assert proc.wait()==0
