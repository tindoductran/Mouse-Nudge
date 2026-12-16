"""Display preferences and taskbar panel logic, independent of pointer prediction."""
import json
from predictor import totals,breakdown

MODES=('Always visible','Hide on hover','Hidden')

def settings(path):
    try:
        raw=json.loads(path.read_text(encoding='utf8'))
        mode=raw.get('panel')
        ring=raw.get('ring',True)
        return (mode if mode in MODES else MODES[1],ring if type(ring) is bool else True)
    except (OSError,ValueError,AttributeError):
        return MODES[1],True

def path_on(path):
    try:return json.loads(path.read_text(encoding='utf8')).get('path') is not False
    except (OSError,ValueError,AttributeError):return True

from trail import DEFAULT_MS
TIMINGS=(150,200,225,250,275,300,325,350,400,450,500,600,750)
def pause_ms(path):
    try:
        value=json.loads(path.read_text(encoding='utf8')).get('pause_ms')
        if type(value) is int and value in TIMINGS:return value
    except (OSError,ValueError,AttributeError):pass
    return DEFAULT_MS

def save_settings(path,mode,ring,trail=True,pause_ms=DEFAULT_MS):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(panel=mode,ring=ring,path=trail,pause_ms=pause_ms)),encoding='utf8')
    tmp.replace(path)

def row(models):
    items=list(models)
    assisted,saved,nudges=totals(items)
    hits=sum(m.get('hits',0) for m in items)
    trials=sum(m.get('trials',0) for m in items)
    good,bad,eff=breakdown(items)
    return (f'{round(saved):,}',f'{round(assisted):,}',f'{nudges:,}',f'{hits:,}/{trials:,}',f'{good:,.0f} beneficial px    /    {bad:,.0f} wasted px    /    {eff} efficiency')

def movement_text(move):
    if not move:return 'Last click   ·   Waiting for movement'
    _,manual,assist=move
    total=manual+assist
    if not total:return 'Last click   ·   No movement'
    you=round(100*manual/total)
    return (f'Last click   ·   You {you}% ({manual:,.0f} px)   ·   '
            f'Assisted {100-you}% ({assist:,.0f} px)   ·   Total {total:,.0f} px')

HEIGHT=160

def snapshot(models,app,paused=False,move=None):
    by_app=[m for k,m in models.items() if app and k.partition(' | ')[0].casefold()==app.casefold()]
    return ('Paused' if paused else 'Desktop',row(models.values()),
            app or 'No active app',row(by_app) if app else ('—',)*4+('',),movement_text(move))

def anchor(area,dpi):
    left,top,right,bottom=area
    scale=min(max(1,dpi/96),2.5,(right-left)/475,(bottom-top)/(HEIGHT+28))
    width,height,gap=round(455*scale),round(HEIGHT*scale),round(10*scale)
    return right-gap-width,bottom-gap-height,width,height

def visible(mode,rect,cursor):
    if mode==MODES[2]:return False
    if mode==MODES[0]:return True
    if cursor is None:return False
    x,y,w,h=rect
    return not (x-2<=cursor[0]<x+w+2 and y-2<=cursor[1]<y+h+2)

def drawing(data):
    name,desktop,app,local,last=data
    # All coordinates are in 96 dpi logical pixels.
    yield ('fill',0,0,455,HEIGHT,'132F40')
    yield ('fill',0,0,4,HEIGHT,'68ECC7')
    yield ('fill',14,75,444,76,'345565')
    lefts=[14,133,219,309,367]
    rights=[129,213,302,362,444]
    for i,header in enumerate(('Mouse Nudge','Net saved px','Assisted px','Nudges','Hits')):
        yield ('text',lefts[i],3,rights[i],23,header,12,'AECADB',i>0)
    for j,(title,nums) in enumerate(((name,desktop),(app,local))):
        for i,value in enumerate((title,)+nums[:4]):
            y=23+52*j
            yield ('text',lefts[i],y,rights[i],y+26,value,14 if i else 13,
                   '68ECC7' if i==1 else 'F6FAFF',i>0)
        yield ('text',14,y+25,444,y+49,nums[4],12,'AECADB',True)

    yield ('fill',14,128,444,129,'345565')
    yield ('text',14,130,444,158,last,12,'68ECC7',False)
