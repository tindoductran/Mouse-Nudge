"""A bounded, in-memory trace. Each point carries the kind of segment arriving at it."""
from math import dist
BLUE='65C5FF'
MINT='51F0AE'
CORAL='FF7468'
GOLD='FFCB57'
INK='112535'
WHITE='F8FCFF'
PURPLE='CB95FF'
DEFAULT_MS=300
RADIUS=6

class Route(list):
    def __init__(self,start):
        super().__init__([(start,False)])
        self.pauses=[]


class Trail:
    def __init__(self):
        self.rest_seconds=DEFAULT_MS/1000
        self.enabled=True
        self.clear()
    def clear(self):
        self.points=[]
        self.finished=None
        self.anchor=None
    def restart_timer(self,p,t):
        self.anchor=self.latest=p
        self.since=t
        self.resting=False
        self.marked=False
    def sample(self,p,t):
        if not self.enabled:return
        if self.anchor is None:
            self.restart_timer(p,t)
        # Check the previous position first. Tk may send no events while still.
        if t>=self.since+self.rest_seconds and not self.marked:
            self.marked=True
            if not self.points:self.points=Route(self.latest)
            self.points.pauses.append(self.latest)
            del self.points.pauses[:-256]
        if t>=self.since+3.0 and not self.resting:
            self.resting=True
            self.points=Route(self.latest)
            self.points.pauses.append(self.latest)
        if dist(self.anchor,p)>RADIUS:
            self.restart_timer(p,t)
        self.latest=p
        if self.resting:
            self.points[0]=(p,False)
            self.points.pauses[0]=p
        else:
            self.add(p)
    def add(self,p,nudge=False):
        a=self.points
        if not a or a[-1][0]==p:return
        if len(a)>=2048:
            # Thin ordinary samples, always keeping both ends of every nudge.
            a[:]=[item for i,item in enumerate(a) if i%2==0 or item[1] or i==len(a)-1 or a[i+1][1]]
            if len(a)>=2048:
                self.clear()
                return
        a.append((p,nudge))
    def freeze(self,goal):
        # Preserve earlier legs when the eventual click is in another direction.
        for i in range(len(self.points)-1,0,-1):
            p,kind=self.points[i]
            if kind is True:self.points[i]=(p,goal)
            elif kind:break
    def click(self,p,t):
        if not self.enabled:return
        self.add(p)
        self.restart_timer(p,t)
        self.finished=self.points if len(self.points)>1 else []
        self.points=Route(p)

def strokes(points):
    if not points:return
    end=points[-1][0]
    route=[p for p,_ in points]
    accents=[]
    for i,(p,nudge) in enumerate(points):
        if not nudge:continue
        a=route[i-1]
        goal=end if nudge is True else nudge
        gain=dist(a,goal)-dist(p,goal)
        color=MINT if gain>1e-6 else CORAL if gain< -1e-6 else GOLD
        length=dist(a,p)
        ux,uy=(p[0]-a[0])/length,(p[1]-a[1])/length
        size=min(10,length*.48)
        def wing(k):
            return (p[0]-size*(ux+k*uy),p[1]-size*(uy-k*ux))
        accents.extend([([a,p],color,5),([wing(.6),p,wing(-.6)],color,4)])
    yield route,INK,5
    yield route,BLUE,2
    for line,color,width in accents:
        yield line,INK,width+3
        yield line,color,width
    # A halo keeps the route and arrow visible through the resting point.
    for x,y in getattr(points,'pauses',()):
        circle=[(x+a,y+b) for a,b in ((0,-10),(7,-7),(10,0),(7,7),(0,10),(-7,7),(-10,0),(-7,-7),(0,-10))]
        yield circle,INK,6
        yield circle,PURPLE,3
    for p,color,r in [(route[0],BLUE,3),(end,WHITE,5)]:
        x,y=p
        shape=[(x-r,y),(x,y-r),(x+r,y),(x,y+r),(x-r,y)]
        yield shape,INK,5
        yield shape,color,2

def counter(points,width):
    """Draw the assisted segment count with the same strokes on Tk and Windows."""
    count=sum(bool(kind) for _,kind in points)
    if not count:return
    digits=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    edges=((0,0,7,0),(7,0,7,6),(7,6,7,12),(0,12,7,12),(0,6,0,12),(0,0,0,6),(0,6,7,6))
    x,y=points[-1][0]
    size=len(str(count))*12
    x=x+16 if x+size+20<width else x-size-16
    y=y-25 if y>32 else y+14
    for color,weight in [(INK,6),(WHITE,2)]:
        for k,digit in enumerate(str(count)):
            for id in digits[int(digit)]:
                a,b,c,d=edges[ord(id)-97]
                yield [(x+k*12+a,y+b),(x+k*12+c,y+d)],color,weight
