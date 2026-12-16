"""Local, layout-specific pointing model. All coordinates are window relative."""
from math import hypot, exp, log1p, acos, degrees
from collections import deque
from trail import Trail, RADIUS

def limit(x):
    return min(1., max(0., x))

def distance(a,b):
    return hypot(a[0]-b[0],a[1]-b[1])

def new_model():
    return dict(spots=[], links={}, seq=0, clicks=0, trials=0, hits=0, jumps=0,
                landed=0, pixels=0., seconds=0., assisted=0., nudges=0)

def breakdown(layouts):
    rows=list(layouts)
    good,bad,scored=(sum(m.get(k,0.) for m in rows) for k in ('beneficial','wasted','scored'))
    efficiency=f'{100*(good-bad)/scored:.0f}%' if scored else '—'
    return good,bad,efficiency

def totals(layouts):
    """Older files contain only successful travel. Use that known lower bound."""
    rows=list(layouts)
    return (sum(m.get("assisted",m["pixels"]) for m in rows),
            sum(m.get("beneficial",0.)-m.get("wasted",0.) for m in rows),sum(m.get("nudges",0) for m in rows))

def learn(m,p,previous=None,radius=19):
    m['clicks']+=1
    spots=m['spots']
    s=min(spots,key=lambda s:distance(s['p'],p),default=None)
    if not s or distance(s['p'],p)>radius:
        if len(spots)>=160:
            weak=min(spots,key=lambda z:(min(z['count'],10),z['last']))
            spots.remove(weak)
            k=str(weak['id'])
            m['links'].pop(k,None)
            for edges in m['links'].values():
                edges.pop(k,None)
        m['seq']+=1
        s=dict(id=m['seq'],p=list(p),count=0,good=0,bad=0,last=0)
        spots.append(s)
    s['count']+=1
    s['last']=m['clicks']
    for i in (0,1):
        s['p'][i]+=(p[i]-s['p'][i])/min(12,s['count'])
    if previous is not None and previous!=s['id']:
        edges=m['links'].setdefault(str(previous),{})
        target=str(s['id'])
        edges[target]=min(99,edges.get(target,0)+1)
    return s

def branch(members):
    """Split in the longest direction with a preference for useful gaps near the middle."""
    if len(members)==1:return members[0]
    xs,ys=zip(*(s['p'] for s in members))
    cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    rx,ry=(max(xs)-min(xs))/2+25,(max(ys)-min(ys))/2+25
    scale=max(1,max(hypot((abs(x-cx)+10)/rx,(abs(y-cy)+10)/ry) for x,y in zip(xs,ys)))
    axis=int(ry>rx)
    items=sorted(members,key=lambda s:s['p'][axis])
    n=len(items)
    def value(i):
        gap=items[i]['p'][axis]-items[i-1]['p'][axis]
        return gap*(.25+min(i,n-i)/n)
    i=max(range(1,n),key=value)
    return dict(id=tuple(sorted(s['id'] for s in members)),p=(cx,cy),
                size=(round(rx*scale),round(ry*scale)),members=members,
                children=(branch(items[:i]),branch(items[i:])),
                count=sum(s['count'] for s in members),last=max(s['last'] for s in members),
                good=sum(s['good'] for s in members),bad=sum(s['bad'] for s in members))

def targets(m,radius=140,minimum=2):
    """Two clicks can start a family. Keep distant controls separate."""
    spots=m['spots']
    if not radius:return [s for s in spots if s['count']>=minimum]
    pools={i:[s] for i,s in enumerate(spots)}
    owners=list(pools)
    edges=[]
    for i,s in enumerate(spots):
        for j in range(i):
            d=distance(s['p'],spots[j]['p'])
            if d<=radius:edges.append((d,i,j))
    for _,i,j in sorted(edges):
        a,b=owners[i],owners[j]
        if a==b:continue
        ab=pools[a]+pools[b]
        xs,ys=zip(*(s['p'] for s in ab))
        width,height=max(xs)-min(xs),max(ys)-min(ys)
        strip=min(width,height)<=min(45,radius*.42)
        if hypot(width,height)>min(850,radius*(4.1 if strip else 2.08)):continue
        pools[a]=ab
        del pools[b]
        for k,v in enumerate(owners):
            if v==b:owners[k]=a
    return [branch(g) for g in pools.values() if sum(s['count'] for s in g)>=minimum]

def ids(s):
    return frozenset(s['id'] if 'size' in s else [s['id']])

def focus(s,p,direction):
    """Start broad. Use the current bearing to refine a region as the hand approaches."""
    if 'children' not in s:return s
    a,b=aim(s,p,direction)
    reach=hypot(a,b)
    span=max(s['size'])
    n=len(s['members'])
    gate=min(440,62+.54*span+8*n) if n>2 else min(155,61+.42*span)
    if reach>gate and not inside_target(s,p):return s
    # Compare the directions of the two subgroups. If neither is clearly favoured
    # leave the broader outline visible and avoid a speculative smaller assist.
    dx,dy=direction
    d=max(1,hypot(dx,dy))
    def bearing(child):
        u,v=aim(child,p,direction)
        r=hypot(u,v)
        if r<1:return -1
        return (u*dx+v*dy)/(d*r)
    l,r=s['children']
    a,b=bearing(l),bearing(r)
    if max(a,b)<.95 or abs(a-b)<.012:return s
    return focus(l if a>b else r,p,direction)

def radius_of(s):
    return s.get('size',(22,22))

def inside_target(s,p,pad=0):
    rx,ry=radius_of(s)
    return hypot((p[0]-s['p'][0])/(rx+pad),(p[1]-s['p'][1])/(ry+pad))<=1

def aim(s,p,direction):
    """Find the entry point on the ellipse along the pointer's current trajectory."""
    x,y=s['p'][0]-p[0],s['p'][1]-p[1]
    if 'size' not in s:return x,y
    rx,ry=s['size']
    u,v=direction[0]/rx,direction[1]/ry
    norm=hypot(u,v)
    if norm<1e-9:return x,y
    u,v=u/norm,v/norm
    along=x/rx*u+y/ry*v
    if along<=0:return x,y
    perp=x/rx*v-y/ry*u
    if abs(perp)<=1:
        t=max(0.,along-(1-perp*perp)**.5)
        return t*u*rx,t*v*ry
    # Aim toward the near flank on a small miss, without pulling to the middle.
    return x-.94*v*rx*(1 if perp>0 else -1),y+.94*u*ry*(1 if perp>0 else -1)

def predict(m,samples,previous=None,minimum=2,regions=None):
    """Return the best directional fit, its margin and recent pointer speed."""
    if len(samples)<3:return
    t,x,y=samples[-1]
    t0,x0,y0=samples[0]
    dx,dy=x-x0,y-y0
    travel=hypot(dx,dy)
    if travel<24 or t-t0<.018:return
    path=sum(distance(a[1:],b[1:]) for a,b in zip(samples,samples[1:]))
    straight=travel/max(1,path)
    if straight<.86:return
    mid=samples[-min(4,len(samples))]
    vx,vy=x-mid[1],y-mid[2]
    d=hypot(vx,vy)
    speed=d/max(.001,t-mid[0])
    if speed<90 or d<4:return
    avg=travel/max(.001,t-t0)
    change=limit((speed-avg)/max(avg,1)+.5)
    edges=m['links'].get(str(previous),{})
    choices=[]
    for s in regions if regions is not None else targets(m,140,minimum):
        if inside_target(s,(x,y),8):continue
        root=s
        s=focus(root,(x,y),(dx,dy))
        if inside_target(s,(x,y),8):continue
        a,b=aim(s,(x,y),(dx,dy))
        dist=hypot(a,b)
        if dist<43:continue
        cos=(a*dx+b*dy)/(dist*travel)
        recent=(a*vx+b*vy)/(dist*d)
        if min(cos,recent)<.88:continue
        angle=.68*degrees(acos(max(-1,min(1,cos))))+.32*degrees(acos(max(-1,min(1,recent))))
        if angle>17:continue
        aligned=exp(-.5*(angle/8)**2)
        link=sum(edges.get(str(member['id']),0) for member in s.get('members',[s]))/(sum(edges.values())+2)
        freq=min(1,log1p(s['count'])/log1p(10))
        memory=exp(-(m['clicks']-s['last'])/140)
        fit=exp(-abs(dist-speed*(.25+.14*change))/680)
        trust=(s['good']-s['bad'])/(4+s['good']+s['bad'])
        score=(.055 if 'size' in root else 0)+.56*aligned+.10*straight+.085*freq+.09*fit+.07*memory+.095*link+.12*trust
        choices.append((limit(score),s))
    if not choices:return
    choices.sort(key=lambda z:-z[0])
    score,spot=choices[0]
    return spot,score,score-(choices[1][0] if len(choices)>1 else 0),speed

def magnet(p,dx,dy,dist,members,strength,budget):
    fraction=.66 if len(members)>2 else (.84 if len(members)==2 else 1)
    factor=min(strength*fraction,budget*fraction/dist,1-40/dist)*limit((dist-55)/125)
    target=(round(p[0]+factor*dx),round(p[1]+factor*dy))
    if 4<=distance(p,target)<=round(budget):return target

COMBINED='Magnetic + Power steering'

class Engine:
    def __init__(self):
        self.trace=Trail()
        self.radius=140
        self.strength=50
        self.last_moves={}
        self.reset()
    def reset(self):
        self.trace.clear()
        self.reset_path()
        self.context=None
        self.cached=None
        self.previous=None
        self.pressed=None
        self.blocked=False
        self.gesture()
    def reset_path(self,p=None,t=0):
        self.path_point=self.path_anchor=p
        self.path_since=t
        self.path_manual=self.path_assist=0.

    def sample_path(self,p,t):
        # Accumulate every sampled segment even when the trail is hidden.
        # The three-second boundary matches the visible route.
        if self.path_point is None:
            self.reset_path(p,t)
            return
        if t-self.path_since>=3.:
            self.reset_path(self.path_point,t)
        self.path_manual+=distance(self.path_point,p)
        self.path_point=p
        if distance(self.path_anchor,p)>RADIUS:
            self.path_anchor=p
            self.path_since=t

    def last_move(self,model):
        item=self.last_moves.get(id(model))
        return item[1:] if item and item[0] is model else None

    def desktop_move(self,models):
        return max((self.last_move(m) for m in models.values() if id(m) in self.last_moves),
                   key=lambda x:x[0],default=None)

    def gesture(self,keep_pending=False):
        if not keep_pending:self.pending=[]
        self.samples=deque()
        self.candidate=None
        self.stable=0
        self.mark=None
        self.trial=None
        self.moved=False
        self.last_region=None
        self.nudges=0
        self.used=0.
        self.magnetic_used=0.
        self.magnetic_count=0
        self.magnetic_region=None
        self.is_magnetic=False
        self.proposed=None
        self.stop_until=0.
        self.credit=0.
        self.next_steer=0.
        self.steering=False
    def score_pending(self,m,goal):
        for start,end in self.pending:
            delta=distance(start,goal)-distance(end,goal)
            m['beneficial']=m.get('beneficial',0.)+max(0.,delta)
            m['wasted']=m.get('wasted',0.)+max(0.,-delta)
            m['scored']=m.get('scored',0.)+distance(start,end)
        self.pending.clear()

    def check_rest(self,m,t,p=None):
        # The timer is independent of trail visibility and click learning.
        if not self.pending or self.pressed is not None:return False
        if t>=self.rest_since+self.trace.rest_seconds:
            self.score_pending(m,self.rest_point)
            self.trace.freeze(self.rest_point)
            return True
        if p is not None:
            if distance(self.rest_anchor,p)>RADIUS:
                self.rest_anchor=p
                self.rest_since=t
            self.rest_point=p
        return False

    def step(self,m,key,p,t,buttons=0,mode='Highlight',threshold=.81,minimum=2):
        """One sample. Mask 1 is left button. Magnetic refines. Power steering may keep the same target."""
        if key!=self.context:
            self.reset()
            self.context=key
            self.blocked=bool(buttons)
        if self.blocked:
            self.blocked=bool(buttons)
            return
        if buttons in (0,1):self.check_rest(m,t,p)
        if buttons:
            self.mark=None
            if buttons!=1:
                self.trace.clear()
                self.reset_path()
                self.gesture()
                self.pressed=None
                self.blocked=True
            elif self.pressed is None:
                self.sample_path(p,t)
                self.trace.sample(p,t)
                self.pressed=(p,t)
            elif distance(p,self.pressed[0])>6:
                self.trace.clear()
                self.reset_path()
                self.gesture()
                self.pressed=None
                self.blocked=True
            return
        if self.pressed is not None:
            origin,down=self.pressed
            self.pressed=None
            if t-down<.72 and distance(origin,p)<=6:
                if self.path_manual+self.path_assist>0:
                    self.last_moves[id(m)]=(m,t,self.path_manual,self.path_assist)
                self.reset_path(p,t)
                self.trace.click(origin,t)
                self.score_pending(m,origin)
                if self.trial and down-self.trial['time']<1.5:
                    trial=self.trial
                    s=trial['spot']
                    hit=inside_target(s,origin)
                    m['trials']+=1
                    m['hits']+=int(hit)
                    nearest=min(s.get('members',[s]),key=lambda z:distance(z['p'],origin))
                    nearest['good' if hit else 'bad']+=1
                    if trial.get('amount'):
                        m['jumps']+=1
                        if hit:
                            m['landed']+=1
                self.previous=learn(m,origin,self.previous)['id']
            else:
                self.trace.clear()
                self.reset_path()
            self.gesture()
            return
        self.sample_path(p,t)
        self.trace.sample(p,t)
        if t<self.stop_until:return
        q=self.samples
        if q and t-q[-1][0]>.27:
            trial=self.trial
            self.gesture(keep_pending=True)
            if trial and t-trial['time']<1.5:self.trial=trial
            self.samples.append((t,*p))
            return
        if q and p==q[-1][1:]:
            if t-q[-1][0]>.16:self.mark=None
            return
        # Earn assistance only from fresh, physical travel. A stationary
        # cursor and the echo of our own last warp earn no credit.
        previous=q[-1] if q else None
        q.append((t,*p))
        while len(q)>1 and t-q[0][0]>.16:q.popleft()
        radius=0 if mode=='Teleport' else self.radius
        if mode=='Teleport':minimum=max(3,minimum)
        cache=(id(m),m['clicks'],radius,minimum)
        if self.cached!=cache:
            self.regions=targets(m,radius,minimum)
            self.cached=cache
        pred=predict(m,list(q),self.previous,minimum,self.regions)
        if not pred or pred[1]<threshold-.14 or pred[2]<.035:
            self.credit=0.
            self.candidate=None
            self.stable=0
            if self.mark and t-self.mark[2]>.095:self.mark=None
            return
        s,score,gap,speed=pred
        if self.candidate!=s['id']:
            self.credit=0.
            self.candidate=s['id']
            self.stable=0
        self.stable+=1
        if self.stable<2:return
        self.mark=(s['p'],score,t,radius_of(s),len(s.get('members',[s])))
        members=ids(s)
        if not self.moved and self.proposed is None:
            self.trial=dict(spot=s,time=t,speed=speed)
        elif self.trial and self.last_region and members.issubset(self.last_region):
            self.trial['time']=t
        if mode=='Highlight' or self.stable<(3 if self.moved else 4):return
        if self.proposed is not None:return
        self.is_magnetic=False
        if mode in ('Power steering',COMBINED):
            if not previous or (self.moved and not members.issubset(self.last_region)):
                self.credit=0.
                return
            dx,dy=aim(s,p,(p[0]-q[0][1],p[1]-q[0][2]))
            dist=hypot(dx,dy)
            ux,uy=p[0]-previous[1],p[1]-previous[2]
            travel=hypot(ux,uy)
            strength=limit(self.strength/100)
            if (not strength or score<threshold or gap<.09 or speed<150 or
                not 52<dist<=1150 or not travel or t-previous[0]>.075):
                self.credit=0.
                return
            forward=(ux*dx+uy*dy)/dist
            cosine=forward/travel
            if cosine<.85:
                self.credit=0.
                return
            budget=650*strength-self.used
            # Give a broad or newly narrowed target priority. Steering
            # confirmations never consume a magnetic refinement slot.
            if (mode==COMBINED and speed>=220 and dist>=78 and
                self.magnetic_count<3 and (self.magnetic_region is None or
                members<self.magnetic_region)):
                remaining=min(budget,328.125*strength-self.magnetic_used)
                target=magnet(p,dx,dy,dist,members,strength,remaining)
                if target and distance(p,target)<=budget:
                    self.is_magnetic=True
                    self.steering=False
                    self.credit=0.
                    self.proposed=(s,t,speed,m)
                    self.stop_until=t+.028
                    self.stable=0
                    self.candidate=None
                    q.clear()
                    return target
            # Cosine ramp, speed ramp and soft braking at the target.
            gain=strength*limit((cosine-.85)/.13)*limit((speed-150)/180)*limit((dist-52)/100)
            self.credit=min(14.,self.credit+forward*gain)
            if t<self.next_steer or self.credit<2:return
            amount=min(self.credit,budget,dist-50)
            if amount<2:return
            target=(round(p[0]+amount*dx/dist),round(p[1]+amount*dy/dist))
            step=distance(p,target)
            if step>budget or step>14.7 or step<1:return
            self.credit=max(0.,self.credit-step)
            self.steering=True
            self.proposed=(s,t,speed,m)
            self.next_steer=t+.018
            return target
        self.steering=False
        if self.moved and (mode!='Magnetic' or self.nudges>=3 or not members<self.last_region):return
        dx,dy=aim(s,p,(p[0]-q[0][1],p[1]-q[0][2]))
        dist=hypot(dx,dy)
        if score<threshold or gap<.09 or speed<220 or dist<78 or dist>1150:return
        strength=min(.90,max(0.,self.strength/100))
        # Share a single motion budget between broad and finer assists.
        budget=max(0,328.125*strength-self.used)
        if mode=='Teleport':
            target=(round(p[0]+dx),round(p[1]+dy))
        else:
            target=magnet(p,dx,dy,dist,members,strength,budget)
            if not target:return
            self.is_magnetic=True
        self.proposed=(s,t,speed,m)
        self.stop_until=t+(.26 if mode=='Teleport' else .028)
        self.stable=0
        self.candidate=None
        q.clear()
        return target
    def rejected(self):
        if self.proposed is not None:
            self.proposed=None
            self.credit=0.
            self.stable=0
            self.samples.clear()

    def confirmed(self,p,destination):
        if not self.proposed:return
        s,t,speed,m=self.proposed
        self.proposed=None
        step=distance(p,destination)
        if step<=0:return
        if self.steering and self.samples:
            # Translate the history so the next predictor sees only hand
            # motion, with the latest sample at the measured endpoint.
            _,x,y=self.samples[-1]
            a,b=round(destination[0])-x,round(destination[1])-y
            self.samples=deque((ts,X+a,Y+b) for ts,X,Y in self.samples)
        if self.is_magnetic:
            self.magnetic_used+=step
            self.magnetic_count+=1
            self.magnetic_region=ids(s)
        self.moved=True
        self.nudges+=1
        self.last_region=ids(s)
        # The OS can report more hand travel between polling and a warp.
        self.sample_path(p,t)
        self.path_assist+=step
        self.path_anchor=self.path_point=destination
        self.path_since=t
        self.trace.add(p)
        self.trace.add(destination,True)
        if self.trace.enabled:self.trace.restart_timer(destination,t)
        self.pending.append((p,destination))
        self.rest_anchor=self.rest_point=destination
        self.rest_since=t
        self.used+=step
        m['assisted']=m.get('assisted',m['pixels'])+step
        m['nudges']=m.get('nudges',0)+1
        self.trial=dict(spot=s,time=t,speed=speed,amount=self.used)
