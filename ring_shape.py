"""Rasterise a hollow, antialiased, premultiplied BGRA ellipse for UpdateLayeredWindow."""
from math import sqrt
from functools import lru_cache

@lru_cache(maxsize=10)
def raster(rx,ry):
    width,height=2*rx+12,2*ry+12
    buf=bytearray(width*height*4)
    def span(y,pad):
        return (rx+pad)*sqrt(max(0,1-(y/(ry+pad))**2))
    for j in range(height//2):
        y=height/2-j-.5
        if y>ry+4:continue
        outer=span(y,4)
        inner=span(y,-4)
        for i in range(max(0,int(inner)),int(outer)+1):
            x=i+.5
            r=sqrt((x/rx)**2+(y/ry)**2)
            dist=abs(r-1)*r/max(1e-10,sqrt((x/(rx*rx))**2+(y/(ry*ry))**2))
            opacity=min(1,max(0,3.75-dist))
            if not opacity:continue
            color=(203,255,82) if dist<2 else (68,51,18)
            b=bytes(round(q*opacity) for q in (*color,255))
            for row in (j,height-1-j):
                for col in (width//2+i,width//2-1-i):
                    offset=(row*width+col)*4
                    buf[offset:offset+4]=b
    return width,height,bytes(buf)
