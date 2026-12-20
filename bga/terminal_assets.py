"""Static 1080p glyph, editor and log atlases. GLSL handles all animation."""
from functools import lru_cache
from pathlib import Path
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = Path('C:/Windows/Fonts')
BLUE, ICE, DIM, LINE = '#4cc3ff', '#8ae8ff', '#1e5c8a', '#13334f'
SIZE = (1920,1080)


@lru_cache(None)
def font(size, face='consola'):
    return ImageFont.truetype(str(FONTS / (face+'.ttf')),size)


def glyph():
    # Chamfered annulus and diagonal spur. Tile centers stop 30 px short of axis.
    cells = []
    for cx in (-20,20):
        for j in range(-18,19):
            for i in range(-17,18):
                x,y = abs(i),abs(j+1)
                ring = y<=17 and x+y<=25 and (x>=10 or y>=10 or x+y>=15)
                tail = min(i,j+1)>=3 and abs(i-j-1)<=4
                if ring or tail:
                    cells.append((cx+i, j))
    return np.asarray(cells,dtype='f')


def label(d, xy, text, size=17, color=BLUE, face='consola', anchor='lm'):
    d.text(xy,text,font=font(size,face),fill=color,anchor=anchor)


def corners(d, box, n, color=BLUE, width=2):
    a,b,c,e=box
    for x,dx in ((a,n),(c,-n)):
        for y,dy in ((b,n),(e,-n)):
            d.line([(x+dx,y),(x,y),(x,y+dy)],color,width)


def editor():
    im=Image.new('RGB',SIZE)
    d=ImageDraw.Draw(im)
    for x in range(0,1920,48):
        d.line((x,96,x,947),'#061426')
    for y in range(108,948,48):
        d.line((32,y,1888,y),'#061426')
    d.rectangle((30,30,1889,1049),outline=LINE)
    corners(d,(30,30,1889,1049),22)
    for y in (94,948,1002):
        d.line((31,y,1888,y),LINE)
    for x in (412,1508):
        d.line((x,94,x,948),LINE)
    for x in (54,1530):
        d.line((x,161,x+330,161),DIM)
    for i in range(5):
        x=55+i*11
        d.polygon([(x,73),(x+10,50),(x+16,50),(x+6,73)],BLUE)
    label(d,(137,63),'QUANTUM   /   KERNEL',24,ICE,'bahnschrift')
    label(d,(447,63),'01    //    QQ_CORE.COMP',18)
    d.line((414,93,702,93),BLUE,2)
    label(d,(735,63),'02    //    RUNTIME.LOG',18,DIM)
    label(d,(1477,63),'PHQUASE   ×   ZAQUVA',18,BLUE,'bahnschrift','rm')
    d.rectangle((1535,56,1546,67),fill=BLUE)
    label(d,(1560,63),'SYNC   /   199.0 BPM     4:4',19,ICE,'consolab')
    label(d,(55,133),'01  /  SHADER SOURCE',18,BLUE,'bahnschrift')
    label(d,(1532,133),'02  /  KERNEL TRACE',18,BLUE,'bahnschrift')
    label(d,(55,975),'GLSL   330   //   COMPUTE',16)
    label(d,(1532,975),'AUDIO BUS     44.1 kHz    ST',16)
    label(d,(55,1026),'> INIT QUANTUM_CORE   //   BPM_LOCK: 199.0',17,ICE)
    label(d,(1860,1026),'UTF-8    |    LF    |    GPU  00     [ ONLINE ]',16,BLUE,anchor='rm')
    label(d,(960,177),'Q U A N T U M     / /     C O R E',18,BLUE,'bahnschrift','mm')
    label(d,(960,800),'[   Q Q    : :    D U A L   P R O C E S S   ]',17,BLUE,'consola','mm')
    for x in (466,1454):
        for i in range(51):
            y=222+i*12
            d.line((x,y,x+(11 if i%5==0 else 4)*(1 if x<960 else -1),y),DIM)
    for i in range(45):
        x=520+20*i
        d.line((x,867,x,867+(8 if i%5==2 else 3)),DIM)
    for x in (505,1415):
        for y in (177,800):
            d.line((x-6,y,x+6,y),BLUE)
            d.line((x,y-6,x,y+6),BLUE)
    corners(d,(474,229,1446,746),25,ICE)
    for x in (440,1480):
        d.line((x-10,487,x+10,487),BLUE,2)
    for i in range(13):
        d.rectangle((64+24*i,884,81+24*i,890),BLUE if i<9 else LINE)
    label(d,(63,919),'VRAM    /    ALLOCATED',15,DIM)
    return im


SOURCE = """#version 330 core
layout(location=0) in vec3 a;
uniform float phase;
uniform mat4 projection;
uniform sampler2D field;
uniform float fft[32];
#define BPM 199.0
#define TAU 6.283185

// KERNEL 0x01 :: fft
float pulse(float t) {
  float b = t * BPM / 60.;
  return exp(-fract(b)*3.);
}

mat2 rotor(float p) {
  float c = cos(p);
  float s = sin(p);
  return mat2(c,s,-s,c);
}

// pass 02 :: transport
vec3 orbit(vec3 q) {
  q.xy *= rotor(phase);
  q.z -= phase * 8.0;
  q.z = mod(q.z, 32.);
  return q;
}

void main() {
  vec3 p = orbit(a);
  int id = gl_VertexID % 32;
  p.y += fft[id];
  vec4 w = vec4(p, 1.);
  gl_Position = projection*w;
}""".splitlines()


def streams():
    rng=random.Random(199)
    im=Image.new('RGB',(768,2400))
    d=ImageDraw.Draw(im)
    ops='BIND LINK TRACE FETCH COMPILE DISPATCH SYNC'.split()
    for i in range(100):
        y=12+i*24
        label(d,(22,y),f'{i:03}',14,DIM)
        line=SOURCE[i%len(SOURCE)]
        color=ICE if line.startswith(('#','void','mat','vec')) else DIM if line.startswith('//') else BLUE
        label(d,(66,y),line,17,color)
        label(d,(412,y),f'0x{rng.randrange(65536):04X}',16,DIM)
        label(d,(494,y),f'{rng.choice(ops):9}',16,ICE if i%4==0 else BLUE)
        if i%5==0:
            for j in range(10):
                d.rectangle((600+13*j,y-5,609+13*j,y+4),rng.choice((LINE,DIM,BLUE)))
        else:
            label(d,(600,y),f'{rng.getrandbits(48):012X}',16,BLUE if i%3 else DIM)
    return im


def emblem():
    im=Image.new('RGBA',(960,540))
    d=ImageDraw.Draw(im)
    rng=random.Random(987)
    for x,y in glyph():
        a,b=int(480+x*12),int(270+y*12)
        c=rng.choice(['#38b6ff','#4cc3ff','#63ccff','#8ae8ff','#4cc3ff','#38b6ff'])
        d.rectangle((a-5,b-5,a+4,b+4),c)
    return im


def overlay():
    im=Image.new('RGB',SIZE)
    d=ImageDraw.Draw(im)
    for r in (347,351,413):
        for i in range(4):
            d.arc((960-r,540-r,960+r,540+r),i*90+12,i*90+78,DIM)
    for i in range(4):
        a=i*np.pi/2
        for r in (12,371,440):
            end=r+(14 if r<400 else 140)
            d.line([(960+np.cos(a)*v,540+np.sin(a)*v) for v in (r,end)],ICE,2)
    p=np.array(glyph(),int)
    inside=set(map(tuple,p))
    for x,y in inside:
        a,b=960+8*x,540+8*y
        for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
            if (x+dx,y+dy) not in inside:
                u,v=a+4*dx,b+4*dy
                d.line((u-4*dy,v-4*dx,u+4*dy,v+4*dx),ICE,3)
        d.point((a,b),DIM)
    corners(d,(606,350,1314,730),28,ICE,3)
    label(d,(960,788),'>> FINAL_SYNC // 100%',24,ICE,'consolab','mm')
    label(d,(960,299),'[  LOCK    /    199.0  ]',17,BLUE,'consola','mm')
    return im


SIGNOFF = '> SESSION TERMINATED // QQ  [PHQUASE & ZAQUVA]'


def captions():
    im=Image.new('RGB',(1024,240))
    d=ImageDraw.Draw(im)
    for i,txt in enumerate(('>> FREQUENCY OVERLOAD // SYNCING','OVERCLOCK // 199',
                            'OVERDRIVE // MAX',SIGNOFF)):
        label(d,(512,30+60*i),txt,[17,21,21,27][i],BLUE,'consolab','mm')
    return im
