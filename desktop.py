"""Windows desktop adapter. Does not install hooks, inject clicks, or read window titles."""
import ctypes as c
from ctypes import wintypes as w
import os
U=c.WinDLL('user32',use_last_error=True)
K=c.WinDLL('kernel32',use_last_error=True)
G=c.WinDLL('gdi32',use_last_error=True)
I,D,H,B,P=c.c_int,w.DWORD,c.c_void_p,w.BOOL,c.POINTER
def api(lib,name,result,*args):
    f=getattr(lib,name)
    f.restype=result
    f.argtypes=args
    return f
try:api(U,'SetProcessDpiAwarenessContext',B,H)(-4)
except AttributeError:U.SetProcessDPIAware()
getpos=api(U,'GetCursorPos',B,P(w.POINT))
setpos=api(U,'SetCursorPos',B,I,I)
fg=api(U,'GetForegroundWindow',H)
rect=api(U,'GetWindowRect',B,H,P(w.RECT))
key=api(U,'GetAsyncKeyState',c.c_short,I)
pid=api(U,'GetWindowThreadProcessId',D,H,P(D))
op=api(K,'OpenProcess',H,D,B,D)
query=api(K,'QueryFullProcessImageNameW',B,H,D,w.LPWSTR,P(D))
close=api(K,'CloseHandle',B,H)
root=api(U,'GetAncestor',H,H,I)
under=api(U,'WindowFromPoint',H,w.POINT)
maxed=api(U,'IsZoomed',B,H)
def down(code):return bool(key(code)&0x8000)
def buttons():
    return sum(1<<i for i,k in enumerate((1,2,4,5,6)) if down(k))
def cursor():
    p=w.POINT()
    if getpos(c.byref(p)):return p.x,p.y
def owner(hwnd):
    p=D()
    pid(hwnd,c.byref(p))
    return p.value
def name(process):
    h=op(0x1000,False,process)
    if not h:return ''
    try:
        buf=c.create_unicode_buffer(32768)
        size=D(len(buf))
        if query(h,0,buf,c.byref(size)):return os.path.basename(buf.value).lower()
        return ''
    finally:close(h)
def bounds(hwnd):
    r=w.RECT()
    if rect(hwnd,c.byref(r)):return r.left,r.top,r.right-r.left,r.bottom-r.top
def inside(hwnd,p):
    return root(under(w.POINT(*p)),2)==hwnd
def move(hwnd,box,p,q,strict=False):
    if fg()!=hwnd or bounds(hwnd)!=box or not inside(hwnd,q):return False
    current=cursor()
    if strict and current!=p:return False
    if not current or max(abs(a-b) for a,b in zip(p,current))>18:return False
    if buttons() or down(16) or down(27):return False
    if not setpos(*q):return False
    actual=cursor()
    if not actual or actual==current:return False
    # Ignore hand travel during the Windows call. Count only the projected
    # displacement along the requested step, capped at the requested distance.
    dx,dy=q[0]-current[0],q[1]-current[1]
    norm=dx*dx+dy*dy
    if not norm:return False
    portion=min(1,((actual[0]-current[0])*dx+(actual[1]-current[1])*dy)/norm)
    if portion<=0:return False
    return current,(current[0]+portion*dx,current[1]+portion*dy)

# Small transparent, topmost layered window. Draw only a double outlined ring.
create=api(U,'CreateWindowExW',H,D,w.LPCWSTR,w.LPCWSTR,D,I,I,I,I,H,H,H,H)
place=api(U,'SetWindowPos',B,H,H,I,I,I,I,c.c_uint)
show=api(U,'ShowWindow',B,H,I)
destroy=api(U,'DestroyWindow',B,H)
getdc=api(U,'GetDC',H,H)
releasedc=api(U,'ReleaseDC',I,H,H)
make=api(G,'CreateCompatibleDC',H,H)
select=api(G,'SelectObject',H,H,H)
delete=api(G,'DeleteObject',B,H)
deletedc=api(G,'DeleteDC',B,H)
dib=api(G,'CreateDIBSection',H,H,H,c.c_uint,P(H),H,D)
update=api(U,'UpdateLayeredWindow',B,H,H,P(w.POINT),P(w.SIZE),H,P(w.POINT),D,H,D)
class Ring:
    def __init__(self):
        self.last=None
        self.h=create(0x80000|0x20|0x80|0x08000000,'STATIC','',0x80000000,0,0,52,52,None,None,None,None)
        if not self.h:raise c.WinError(c.get_last_error())
        self.draw(22,22)
    def draw(self,rx,ry):
        from ring_shape import raster
        w0,h0,data=raster(rx,ry)
        dc=getdc(None)
        mem=make(dc)
        head=(D*10)(40,w0,(-h0)&0xffffffff,0x200001,0,0,0,0,0,0)
        bits=H()
        bitmap=dib(dc,c.byref(head),0,c.byref(bits),None,0)
        old=None
        try:
            if not bitmap or not bits.value:raise RuntimeError('Cannot create overlay')
            old=select(mem,bitmap)
            c.memmove(bits.value,data,len(data))
            blend=(c.c_ubyte*4)(0,0,128,1)
            if not update(self.h,dc,None,c.byref(w.SIZE(w0,h0)),mem,c.byref(w.POINT(0,0)),0,c.byref(blend),2):
                raise RuntimeError('Windows could not display the ring')
            self.size=(rx,ry)
        finally:
            if old:select(mem,old)
            if bitmap:delete(bitmap)
            deletedc(mem)
            releasedc(None,dc)
    def mark(self,p):
        if p==self.last:return
        if p is None:show(self.h,0)
        else:
            x,y,rx,ry=p
            if self.size!=(rx,ry):
                show(self.h,0)
                self.draw(rx,ry)
            place(self.h,-1,x-rx-6,y-ry-6,2*rx+12,2*ry+12,0x0050)
        self.last=p
    def close(self):destroy(self.h)

# A separate non-activating, click-through top-level window. No Tk ownership,
# so minimizing the control window does not also minimize the statistics.
import panel
workarea=api(U,'SystemParametersInfoW',B,c.c_uint,c.c_uint,H,c.c_uint)
fillrect=api(U,'FillRect',I,H,P(w.RECT),H)
brush=api(G,'CreateSolidBrush',H,D)
write=api(U,'DrawTextW',I,H,w.LPCWSTR,I,P(w.RECT),c.c_uint)
textcolor=api(G,'SetTextColor',D,H,D)
bkmode=api(G,'SetBkMode',I,H,I)
font=api(G,'CreateFontW',H,I,I,I,I,I,D,D,D,D,D,D,D,D,w.LPCWSTR)
flush=api(G,'GdiFlush',B)
try:
    systemdpi=api(U,'GetDpiForSystem',c.c_uint)
except AttributeError:
    systemdpi=lambda:96

def color(code):
    return int.from_bytes(bytes.fromhex(code),'little')

class StatsWindow:
    def __init__(self):
        self.h=create(0x80000|0x20|0x80|0x08000000,'STATIC','',0x80000000,0,0,1,1,None,None,None,None)
        if not self.h:raise c.WinError(c.get_last_error())
        self.shown=False
        self.box=None
        self.old=None
        self.check=0.
    def render(self,data):
        x,y,width,height=self.box
        scale=width/455
        dc=getdc(None)
        mem=make(dc)
        header=(D*10)(40,width,(-height)&0xffffffff,0x200001,0,0,0,0,0,0)
        pixels=H()
        bmp=dib(dc,c.byref(header),0,c.byref(pixels),None,0)
        prior=None
        fonts={}
        try:
            if not mem or not bmp or not pixels.value:raise RuntimeError('Cannot draw stats panel')
            prior=select(mem,bmp)
            bkmode(mem,1)
            for kind,l,t,r,b,*style in panel.drawing(data):
                area=w.RECT(round(l*scale),round(t*height/panel.HEIGHT),round(r*scale),round(b*height/panel.HEIGHT))
                if kind=='fill':
                    pen=brush(color(style[0]))
                    try:fillrect(mem,c.byref(area),pen)
                    finally:delete(pen)
                    continue
                value,size,ink,right=style
                if len(value)>9 and right:size=11
                if size not in fonts:
                    fonts[size]=font(-round(size*scale),0,0,0,600,0,0,0,1,0,0,4,0,'Segoe UI')
                old=select(mem,fonts[size])
                textcolor(mem,color(ink))
                write(mem,value,-1,c.byref(area),0x20|0x4|0x800|0x8000|(2 if right else 0))
                select(mem,old)
            flush()
            # Constant alpha only. GDI text does not fill per-pixel alpha bytes.
            blend=(c.c_ubyte*4)(0,0,248,0)
            if not update(self.h,dc,c.byref(w.POINT(x,y)),c.byref(w.SIZE(width,height)),mem,
                          c.byref(w.POINT(0,0)),0,c.byref(blend),2):
                raise RuntimeError('Windows could not update the stats panel')
        finally:
            for handle in fonts.values():
                if handle:delete(handle)
            if prior:select(mem,prior)
            if bmp:delete(bmp)
            if mem:deletedc(mem)
            if dc:releasedc(None,dc)
    def tick(self,now,mode,data):
        if mode==panel.MODES[2]:
            self.hide()
            return
        if now>=self.check or self.box is None:
            area=w.RECT()
            if not workarea(0x30,0,c.byref(area),0):
                self.hide()
                return
            self.box=panel.anchor((area.left,area.top,area.right,area.bottom),systemdpi())
            self.check=now+1
        if not panel.visible(mode,self.box,cursor()):
            self.hide()
            return
        if self.old!=(self.box,data):
            self.render(data)
            self.old=(self.box,data)
        if not self.shown:
            if not place(self.h,-1,*self.box,0x0050):raise RuntimeError('Cannot show stats panel')
            self.shown=True
    def hide(self):
        if self.shown:show(self.h,0)
        self.shown=False
    def close(self):
        destroy(self.h)

# The trail window is click-through and never takes focus. Draw a fresh
# colour-keyed bitmap only when a valid click completes a path.
pen=api(G,'CreatePen',H,I,I,D)
polyline=api(G,'Polyline',B,H,P(w.POINT),I)
class TrailWindow:
    def __init__(self):
        self.h=create(0x80000|0x20|0x80|0x08000000,'STATIC','',0x80000000,0,0,1,1,None,None,None,None)
        if not self.h:raise c.WinError(c.get_last_error())
    def close(self):destroy(self.h)
    def hide(self):show(self.h,0)
    def draw(self,lines,offset):
        self.hide()
        coords=[p for line,_,_ in lines for p in line]
        xs,ys=zip(*coords)
        x,y=round(min(xs))-8,round(min(ys))-8
        width,height=round(max(xs))-x+9,round(max(ys))-y+9
        if width*height>36000000:return
        dc=getdc(None)
        mem=make(dc)
        head=(D*10)(40,width,(-height)&0xffffffff,0x200001,0,0,0,0,0,0)
        bits=H()
        bmp=dib(dc,c.byref(head),0,c.byref(bits),None,0)
        old=None
        try:
            if not mem or not bmp or not bits.value:raise RuntimeError('Cannot allocate path')
            old=select(mem,bmp)
            c.memset(bits.value,0,width*height*4)
            for line,code,size in lines:
                points=(w.POINT*len(line))(*(w.POINT(round(a)-x,round(b)-y) for a,b in line))
                obj=pen(0,size,color(code))
                if not obj:raise RuntimeError('Cannot create path pen')
                prev=select(mem,obj)
                try:
                    if not polyline(mem,points,len(line)):raise RuntimeError('Cannot draw path')
                finally:
                    select(mem,prev)
                    delete(obj)
            flush()
            left,top=x+offset[0],y+offset[1]
            if not update(self.h,dc,c.byref(w.POINT(left,top)),c.byref(w.SIZE(width,height)),mem,c.byref(w.POINT(0,0)),0,None,1):
                raise c.WinError(c.get_last_error())
            if not place(self.h,-1,left,top,width,height,0x0050):raise c.WinError(c.get_last_error())
        finally:
            if old:select(mem,old)
            if bmp:delete(bmp)
            if mem:deletedc(mem)
            releasedc(None,dc)
