"""Mouse Nudge 3.9 Beta 6. Run with Python 3.10+."""
import panel,trail
import json,os,sys,time,traceback
from pathlib import Path
from predictor import COMBINED,Engine,new_model,learn,targets,totals,breakdown
WIN=sys.platform=='win32'
if WIN:import desktop as win
import tkinter as tk
from tkinter import ttk,messagebox
HOME=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MouseLeap'  # Keep the existing user profile for upgrades.
FILE=HOME/'spots.json'
BG='#eff3f6'
INK='#153043'
TEAL='#086854'
NAVY='#132f40'
MINT='#68ecc7'
DIM='#506879'
def label(parent,text,pt=10,fg=INK,bg='white',bold=False,**kw):
    return tk.Label(parent,text=text,font=('Segoe UI',pt,'bold' if bold else 'normal'),fg=fg,bg=bg,**kw)
def button(parent,text,act,accent=False):
    return tk.Button(parent,text=text,command=act,bg=TEAL if accent else '#e5eef0',
        fg='white' if accent else INK,relief='flat',activebackground=MINT,activeforeground=INK,
        font=('Segoe UI',10,'bold'),cursor='hand2',padx=9,pady=6,bd=0)
PROTECTED={'lockapp.exe','consent.exe','logonui.exe','credentialuibroker.exe','winlogon.exe'}
class App:
    all_apps=False
    excluded=frozenset()
    exclusion_error=False
    excluding=False
    path_window=None
    path_until=0
    def __init__(self,r):
        self.r=r
        if WIN:
            r.tk.call('tk','scaling',min(1.5,float(r.tk.call('tk','scaling'))))
        r.title('Mouse Nudge 3.9 Beta 6   /   A little nudge goes a long way')
        r.configure(bg=BG)
        r.geometry('%dx%d'%(min(1040,r.winfo_screenwidth()-30),min(735,r.winfo_screenheight()-85)))
        r.minsize(790,570)
        r.protocol('WM_DELETE_WINDOW',self.close)
        self.engine=Engine()
        self.mode=tk.StringVar(value=COMBINED)
        self.threshold=tk.IntVar(value=80)
        self.strength=tk.IntVar(value=50)
        self.near=tk.StringVar(value='140 px')
        self.paused=False
        self.ring=None
        self.enabled=set()
        self.all_flag=tk.BooleanVar(value=False)
        self.excluded=set()
        self.exclude_file=HOME/'exclusions.json'
        if self.exclude_file.exists():
            try:
                names=json.loads(self.exclude_file.read_text(encoding='utf8'))
                if not isinstance(names,list) or not all(isinstance(x,str) for x in names):raise ValueError()
                self.excluded={x.lower() for x in names}
            except (OSError,ValueError):self.exclusion_error=True
        self.models={}
        self.practice=new_model()
        self.active='Practice'
        self.focus=None
        self.arm=None
        self.pdown=False
        self.escape=False
        self.overlay=None
        self.panel_due=0
        self.panel_read=0
        self.panel_data=None
        self.pref_file=HOME/'display.json'
        position,ring=panel.settings(self.pref_file)
        self.panel_mode=tk.StringVar(value=position)
        self.draw_ring=tk.BooleanVar(value=ring)
        self.engine.trace.enabled=panel.path_on(self.pref_file)
        self.draw_path=tk.BooleanVar(value=self.engine.trace.enabled)
        ms=panel.pause_ms(self.pref_file)
        self.engine.trace.rest_seconds=ms/1000
        self.pause_time=tk.StringVar(value=f'{ms} ms')
        self.persisted=False
        self.save_due=0
        self.demo_mark=None
        self.last_app=None
        self.last_stat=0
        self.dirty=False
        self.load_error=False
        if FILE.is_file():
            try:self.models=json.loads(FILE.read_text(encoding='utf8'))['layouts']
            except Exception:self.load_error=True
        bar=tk.Frame(r,bg=NAVY)
        bar.pack(fill='x')
        label(bar,'Mouse Nudge',18,'white',NAVY,True).pack(side='left',padx=18,pady=12)
        label(bar,'Shift bypasses    /    Esc pauses',10,MINT,NAVY).pack(side='left',padx=6)
        self.toggle=button(bar,'Pause',self.pause)
        self.toggle.pack(side='right',padx=18)
        controls=tk.Frame(r,bg=BG)
        controls.pack(fill='x',padx=16,pady=(6,4))
        self.panel_select=ttk.Combobox(controls,state='readonly' if WIN else 'disabled',
            textvariable=self.panel_mode,values=panel.MODES,width=15)
        self.panel_select.pack(side='right')
        self.panel_select.bind('<<ComboboxSelected>>',self.display_changed)
        label(controls,'Stats panel',9,DIM,BG,True).pack(side='right',padx=6)
        self.ring_check=tk.Checkbutton(controls,text='Show target ring',variable=self.draw_ring,
            command=self.display_changed,bg=BG,fg=INK,selectcolor='white',activebackground=BG,
            font=('Segoe UI',9,'bold'))
        self.ring_check.pack(side='right',padx=7)
        self.path_check=tk.Checkbutton(controls,text='Show path after click',variable=self.draw_path,
            command=self.display_changed,bg=BG,fg=INK,selectcolor='white',activebackground=BG,
            font=('Segoe UI',9,'bold'))
        self.path_check.pack(side='right',padx=4)
        self.status=label(controls,'Practice only. Desktop apps are off.',10,TEAL,BG,True,anchor='w')
        self.status.pack(side='left',fill='x',expand=True)
        side=tk.Frame(r,bg='white',padx=12,pady=7)
        side.pack(side='left',fill='y',padx=(16,6),pady=(0,14))
        label(side,'Assistance',13,bold=True).pack(anchor='w')
        selector=ttk.Combobox(side,state='readonly',textvariable=self.mode,width=25,
            values=[COMBINED,'Magnetic','Power steering','Highlight','Teleport'])
        selector.pack(fill='x',pady=6)
        selector.bind('<<ComboboxSelected>>',lambda event:self.changed())
        self.powerlabel=label(side,'Combined strength   50%',10,TEAL,bold=True)
        self.powerlabel.pack(anchor='w',pady=(6,0))
        self.power=tk.Scale(side,from_=0,to=90,variable=self.strength,bg='white',fg=INK,highlightthickness=0,
            orient='horizontal',length=194,troughcolor='#b6e8d9',showvalue=False,command=self.change_strength)
        self.power.pack(fill='x')
        self.powerhint=label(side,'Up to 325 px per sweep',9,DIM)
        self.powerhint.pack(anchor='w')
        label(side,'Group nearby clicks',10,bold=True).pack(anchor='w',pady=(6,0))
        group=ttk.Combobox(side,state='readonly',textvariable=self.near,width=17,
            values=['Off','50 px','90 px','140 px','180 px','220 px','260 px'])
        group.pack(fill='x',pady=2)
        group.bind('<<ComboboxSelected>>',self.change_range)
        label(side,'Movement threshold',10,bold=True).pack(anchor='w',pady=(6,0))
        tk.Scale(side,from_=70,to=96,variable=self.threshold,bg='white',fg=INK,highlightthickness=0,
            orient='horizontal',length=194,troughcolor='#daebe5',showvalue=True).pack(fill='x')
        label(side,'Higher means fewer jumps.',9,DIM).pack(anchor='w')
        ttk.Separator(side).pack(fill='x',pady=6)
        label(side,'Desktop apps',11,bold=True).pack(anchor='w')
        self.all_check=tk.Checkbutton(side,text='Enable all apps',variable=self.all_flag,
            command=self.toggle_all,bg='white',activebackground='white',fg=TEAL,
            font=('Segoe UI',11,'bold'),selectcolor=MINT)
        self.all_check.pack(anchor='w')
        self.armbutton=button(side,'Enable app in 5 seconds',self.countdown,True)
        self.armbutton.pack(fill='x',pady=(2,3))
        self.offbutton=button(side,'Disable all apps',self.disable)
        self.offbutton.pack(fill='x')
        self.allowed=label(side,'No apps enabled',9,DIM,wraplength=212,justify='left')
        self.allowed.pack(anchor='w',pady=5)
        if self.exclusion_error:
            self.all_check.config(state='disabled')
            self.allowed.config(text='Could not read exclusions. All-app mode is off.')
        if not WIN:
            self.all_check.config(state='disabled')
            self.armbutton.config(state='disabled')
            self.allowed.config(text='Practice only on this system')
        body=tk.Frame(r,bg=BG)
        body.pack(side='left',fill='both',expand=True,padx=(6,16),pady=(0,14))
        strip=tk.Frame(body,bg=NAVY,padx=10,pady=5)
        strip.pack(fill='x',pady=(0,7))
        label(strip,'Desktop total',10,'white',NAVY,True).pack(side='left')
        self.desktop_saved=label(strip,'',12,MINT,NAVY,True)
        self.desktop_saved.pack(side='left',padx=10)
        self.desktop_distance=label(strip,'',10,'white',NAVY)
        self.desktop_distance.pack(side='right')
        self.net_info=label(body,'',9,TEAL,BG,True)
        self.net_info.pack(anchor='w',pady=(0,5))
        cards=tk.Frame(body,bg=BG)
        cards.pack(fill='x',pady=(0,9))
        self.cards=[]
        for i,title in enumerate(['Prediction hits','Nudges','Assisted px','Net saved px']):
            c=tk.Frame(cards,bg='white',padx=9,pady=7)
            c.grid(row=0,column=i,sticky='nsew',padx=(0,4))
            cards.columnconfigure(i,weight=1,uniform='card')
            v=label(c,'—',14,TEAL,bold=True)
            v.pack(anchor='w')
            label(c,title,9,DIM).pack(anchor='w')
            self.cards.append(v)
        self.last_click=label(body,'',10,TEAL,BG,True,anchor='w')
        self.last_click.pack(fill='x',pady=(0,4))
        self.scope=label(body,'',9,DIM,BG,anchor='w')
        self.scope.pack(fill='x',pady=(0,5))
        self.book=ttk.Notebook(body)
        self.book.pack(fill='both',expand=True)
        self.board=tk.Frame(self.book,bg='white',padx=12,pady=10)
        self.history=tk.Frame(self.book,bg='white',padx=12,pady=10)
        self.guide=tk.Frame(self.book,bg='white',padx=12,pady=10)
        for f,n in [(self.board,'   Practice   '),(self.history,'   Heatmap & apps   '),(self.guide,'   How it works   ')]:
            self.book.add(f,text=n)
        self.exceptions=tk.Frame(self.book,bg='white',padx=12,pady=10)
        self.book.insert(2,self.exceptions,text='  Exclusions  ')
        label(self.exceptions,'Excluded programs',12,bold=True).pack(anchor='w')
        label(self.exceptions,'Excluded programs receive no desktop assistance or click learning. Exclusions are saved locally for future sessions.',9,DIM,wraplength=470,justify='left').pack(anchor='w',pady=(2,6))
        self.exclude_timer=button(self.exceptions,'Exclude app in 5 seconds',lambda:self.countdown(True),True)
        self.exclude_timer.pack(anchor='w')
        if not WIN:self.exclude_timer.config(state='disabled')
        label(self.exceptions,'Switch to the program during the countdown, or enter its executable name below.',9,DIM,wraplength=490,justify='left').pack(anchor='w',pady=(4,6))
        line=tk.Frame(self.exceptions,bg='white')
        line.pack(fill='x')
        self.exe_name=ttk.Combobox(line,values=sorted({k.partition(' | ')[0] for k in self.models}))
        self.exe_name.pack(side='left',fill='x',expand=True)
        button(line,'Exclude',lambda:self.exclude(self.exe_name.get())).pack(side='left',padx=4)
        button(line,'Remove selected',self.unexclude).pack(side='right')
        self.exlist=tk.Listbox(self.exceptions,height=3,exportselection=False,fg=INK,font=('Segoe UI',10))
        self.exlist.pack(fill='both',expand=True,pady=6)
        self.refresh_exclusions()
        self.book.bind('<<NotebookTabChanged>>',lambda e:self.changed())
        heading=tk.Frame(self.board,bg='white')
        heading.pack(fill='x')
        self.timing=ttk.Combobox(heading,state='readonly',textvariable=self.pause_time,
            values=[f'{v} ms' for v in panel.TIMINGS],width=8)
        self.timing.pack(side='right')
        self.timing.bind('<<ComboboxSelected>>',self.display_changed)
        label(heading,'Pause threshold',9,TEAL,bold=True).pack(side='right',padx=5)
        label(heading,'Aim at a tab',12,bold=True).pack(side='left')
        label(self.board,'Load demo, click Start, then click A. Purple rings mark pauses. Timing applies to all apps. Green arrows helped, coral moved away and gold was neutral.',9,DIM,wraplength=470,justify='left').pack(anchor='w',pady=(0,7))
        self.cv=tk.Canvas(self.board,bg=NAVY,highlightthickness=0,width=380,height=160)
        self.cv.pack(fill='both',expand=True)
        self.cv.bind('<Configure>',self.draw)
        self.cv.bind('<ButtonPress-1>',self.press)
        self.cv.bind('<ButtonRelease-1>',self.release)
        self.cv.bind('<Motion>',self.motion)
        self.cv.bind('<Enter>',self.enter_board)
        self.cv.bind('<Leave>',lambda e:self.clear())
        actions=tk.Frame(self.board,bg='white')
        actions.pack(fill='x',pady=(8,0))
        button(actions,'Load demo',self.seed,True).pack(side='left')
        button(actions,'Reset practice',self.reset_board).pack(side='left',padx=6)
        self.report=label(actions,'',9,TEAL)
        self.report.pack(side='right')
        self.pick=ttk.Combobox(self.history,state='readonly')
        self.pick.pack(fill='x')
        self.pick.bind('<<ComboboxSelected>>',lambda e:self.refresh())
        self.map=tk.Canvas(self.history,bg=NAVY,highlightthickness=0,height=150,width=300)
        self.map.pack(fill='both',expand=True,pady=8)
        self.map.bind('<Configure>',lambda e:self.heat())
        self.summary=label(self.history,'',9,DIM,justify='left')
        self.summary.pack(anchor='w')
        row=tk.Frame(self.history,bg='white')
        row.pack(fill='x',pady=5)
        button(row,'Disable selected app',self.disallow).pack(side='left')
        button(row,'Forget layout',self.forget).pack(side='left',padx=5)
        button(row,'Erase all data',self.erase).pack(side='left')
        guide=tk.Text(self.guide,wrap='word',font=('Segoe UI',10),fg=INK,relief='flat',height=8,width=30,padx=6,pady=5)
        guide.pack(fill='both',expand=True)
        guide.insert('1.0',"""1   Magnetic + Power steering starts at 50%

Select Highlight for a preview without movement. Press Load demo. Move from Start up toward A. Try a steady sweep, then try steering toward B. Watch the highlighted area narrow. The readout shows how many locations are in the current prediction. Only you click.

After Reset practice, click A and B once each. That pair can already attract the pointer. Click C, D and E to expand the group. A clear approach can narrow from the whole group to a smaller area, even to one spot.

The combined mode makes larger Magnetic nudges and adds smaller steering boosts between them. Both share one overall pixel cap. The white number beside a click counts all nudges drawn on that path, including tiny ones.

Power steering adds small assists to fresh forward motion toward the same group or a smaller one. Try 32%, then 50%. It eases off near the target. Turning away, stopping or losing confidence stops the boost. The slider is the maximum boost relative to hand movement.

Magnetic strength controls the maximum fraction of the remaining distance covered by a nudge. Up to three nudges can share one movement budget, each aimed at a smaller group. Raising it also raises the pixel cap. Start at 32%, then try 50%. Zero keeps the highlight without a nudge. Movement threshold controls how confident the prediction must be.

Group nearby clicks controls how far apart neighbouring spots can be. Wider groups help with wide tabs. Choose Off for individual targets. Teleport ignores groups and strength, and jumps only to a repeated spot.

2   Choose a desktop app on Windows

Check Enable all apps to include current and future eligible programs for this session. Use Exclusions to skip any program. Turn off the checkbox to return to individually enabled apps, or press Disable all apps to stop everything. The list of exclusions is remembered. All-app mode starts off each launch.

For individual programs, press Enable app and switch to the desired program within five seconds. Two nearby clicks can qualify together. Groups are based on coordinates. Keep the layout stable. The model can’t see buttons or detect when a page changes. Avoid sensitive or precision work.

3   Stay in control

Hold Shift to bypass learning and movement. Esc pauses until you press Resume here. Holding a mouse button blocks movement. Use Disable all apps or close this window to stop desktop assistance.

4   Understand the numbers

Show path after click displays the sampled route for 1.25 seconds after each left click. The route starts at your last click or your most recent 3-second pause (within 6 px). Choose Pause threshold on the practice board for all apps. Purple rings mark rests lasting at least that long (default 300 ms). Each pause locks in earlier nudge colors without adding a click. Blue shows movement. Green arrows helped, coral arrows moved away, gold arrows were neutral. The white diamond marks the latest click. Paths stay in memory only.

Last click shows your portion of the sampled pointer path and the portion moved by Mouse Nudge. All confirmed nudges count, including corrections in the wrong direction. A stationary click keeps the last moving result.

The Windows stats panel sits above the primary taskbar. It shows net progress in pixels, assisted pixels, nudges and prediction hits. The lower row combines every saved layout of the active enabled program. It reads No active app when you return to Mouse Nudge or switch to a program you have not enabled.

Choose Always visible, Hide on hover or Hidden. The panel lets clicks pass through in all modes. Uncheck Show target ring for quiet assistance. These options change only the display and are remembered on this computer.

Desktop total adds up all stored desktop layouts. Practice is separate. Use Heatmap & apps to inspect a specific layout.

Prediction hits include correct guesses even if the pointer stayed still. Nudges counts individual assists. Assisted px adds their distance immediately. Each nudge is scored against the first qualifying rest within 6 px or the next valid left click, whichever comes first. Beneficial px count distance gained, wasted px count distance lost. Net saved = beneficial minus wasted. Efficiency divides net by scored assisted distance. A dash means no scored movement yet. The 1.5 second limit applies only to prediction hits. Switching windows, dragging or pausing cancels pending scoring. The threshold is a score, not a probability.

5   Privacy

Desktop models store app names, layout sizes, aggregate locations, click counts, transitions and statistics locally. Practice stays in memory. No screen images, window titles, typed text or raw movement history are saved. No network access is needed. Use Heatmap & apps to erase data.""")
        guide.config(state='disabled')
        self.refresh()
        if self.load_error:self.status.config(text='Could not read saved models. Use Erase all data to reset them.')
        if WIN:
            try:self.ring=win.Ring()
            except Exception as e:
                self.ring_check.config(state='disabled')
                self.draw_ring.set(False)
                self.allowed.config(text='Target ring unavailable.')
                print(e)
        else:
            r.bind('<Escape>',lambda e:self.pause(True))
        self.timer=self.r.after(15,self.poll)
    def display_changed(self,event=None):
        ms=int(self.pause_time.get().split()[0])
        self.engine.trace.rest_seconds=ms/1000
        if self.engine.trace.enabled!=self.draw_path.get():
            self.engine.trace.enabled=self.draw_path.get()
            self.engine.trace.clear()
            self.hide_path()
        if not self.draw_ring.get():
            if self.ring:self.ring.mark(None)
            self.showmark(None)
        self.panel_read=self.panel_due=0
        try:panel.save_settings(self.pref_file,self.panel_mode.get(),self.draw_ring.get(),self.draw_path.get(),ms)
        except OSError:self.message('Could not save display options.')
        if WIN:self.display_tick(time.monotonic())
    def display_tick(self,t):
        if t<self.panel_due:return
        self.panel_due=t+.032
        try:
            mode=self.panel_mode.get()
            if mode=='Hidden':
                if self.overlay:self.overlay.hide()
                return
            if not self.overlay:self.overlay=win.StatsWindow()
            if t>=self.panel_read or self.panel_data is None:
                self.panel_read=t+.15
                current=win.fg()
                pid=win.owner(current)
                app=None
                if (self.enabled or self.all_apps) and pid!=os.getpid():
                    if self.focus==(current,pid):app=self.last_app
                    else:app=win.name(pid)
                    if not self.eligible(app):app=None
                self.panel_data=panel.snapshot(self.models,app,self.paused,self.engine.desktop_move(self.models))
            self.overlay.tick(t,mode,self.panel_data)
        except Exception:
            traceback.print_exc()
            if self.overlay:self.overlay.close()
            self.overlay=None
            self.panel_mode.set('Hidden')
            self.message('Stats panel unavailable. Main counters still active.')
    def message(self,s):
        if self.status.cget('text')!=s:self.status.config(text=s)
    def save(self):
        if not self.dirty or self.load_error:return
        try:
            HOME.mkdir(exist_ok=True,parents=True)
            f=FILE.with_suffix('.tmp')
            f.write_text(json.dumps(dict(layouts=self.models)),encoding='utf8')
            f.replace(FILE)
            self.dirty=False
        except OSError:self.message('Cannot save data. Check the local folder.')
    def close(self):
        self.r.after_cancel(self.timer)
        self.save()
        if self.overlay:self.overlay.close()
        if self.path_window:self.path_window.close()
        if self.ring:self.ring.close()
        self.r.destroy()
    def hide_path(self):
        if self.path_until:
            if self.path_window:self.path_window.hide()
            self.cv.delete('clickpath')
            self.path_until=0
    def paint_path(self,offset=None):
        points=self.engine.trace.finished
        if points is None:return
        self.engine.trace.finished=None
        self.hide_path()
        if not points:return
        lines=list(trail.strokes(points))
        width=(self.cv.winfo_width() if offset is None else self.engine.context[1][2])
        lines.extend(trail.counter(points,width))
        self.path_until=time.monotonic()+1.25
        if offset is None:
            for line,code,width in lines:
                self.cv.create_line(*line,fill='#'+code,width=width,capstyle='round',joinstyle='round',tags='clickpath')
        else:
            try:
                if not self.path_window:self.path_window=win.TrailWindow()
                self.path_window.draw(lines,offset)
            except Exception:
                traceback.print_exc()
                self.hide_path()
                self.draw_path.set(False)
                self.engine.trace.enabled=False
                self.engine.trace.clear()
                self.path_check.config(text='Path unavailable',state='disabled')
    def clear(self):
        self.hide_path()
        self.engine.reset()
        if self.ring:self.ring.mark(None)
        self.showmark(None)
    def pause(self,value=None):
        self.paused=not self.paused if value is None else value
        self.arm=None
        self.clear()
        self.toggle.config(text='Resume' if self.paused else 'Pause')
        self.message('Paused. Click Resume to continue.' if self.paused else 'Ready')
    def change_strength(self,value):
        n=int(float(value))
        self.engine.strength=n
        if self.mode.get() in (COMBINED,'Power steering'):
            title='Combined strength' if self.mode.get()==COMBINED else 'Steering boost'
            self.powerlabel.config(text=f'{title}   {n}%')
            self.powerhint.config(text=f'Up to {650*n/100:g} px per sweep')
            return
        self.powerlabel.config(text=f'Magnetic strength   {n}%')
        self.powerhint.config(text=f'Up to {round(328.125*n/100)} px per sweep')
    def change_range(self,event):
        self.engine.radius=int(self.near.get().split()[0]) if self.near.get()!='Off' else 0
        self.changed()
    def regions(self,m):
        return targets(m,0,3) if self.mode.get()=='Teleport' else targets(m,self.engine.radius)
    def changed(self):
        self.change_strength(self.strength.get())
        self.clear()
        self.refresh()
    def draw(self,event=None):
        c=self.cv
        w,h=c.winfo_width(),c.winfo_height()
        if not hasattr(self,'size') or self.size!=(w,h):
            if hasattr(self,'size'):
                self.engine.last_moves.pop(id(self.practice),None)
                self.practice=new_model()
                self.clear()
            self.size=(w,h)
        step=min(82,int(w*.177),max(45,h-260))
        self.centers=[(w//2+step*i,max(32,int(h*.125))) for i in (-2,-1,0,1,2)]+[(w//2-2*step,h-36)]
        c.delete('all')
        self.demo_mark=None
        for i,(x,y) in enumerate(self.centers):
            if i<5:c.create_rectangle(x-step//2+2,y-15,x+step//2-2,y+15,fill='#24605f',outline='#6aafac',width=1)
            else:c.create_oval(x-29,y-24,x+29,y+24,fill='#24495c',outline='#558196',width=2)
            c.create_text(x,y,text='ABCDE'[i] if i<5 else 'Start',fill='white',font=('Segoe UI',15 if i<5 else 10,'bold'))
        c.create_text(w//2,h//2,text='AIM    /    REFINE    /    CLICK',font=('Segoe UI',9,'bold'),fill=MINT)
    def seed(self):
        self.reset_board()
        for p in self.centers[:5]:learn(self.practice,p)
        self.report.config(text='Demo loaded')
        self.refresh()
    def reset_board(self):
        self.clear()
        self.engine.last_moves.pop(id(self.practice),None)
        self.practice=new_model()
        self.report.config(text='')
        self.refresh()
    def showmark(self,p):
        if p==self.demo_mark:return
        self.demo_mark=p
        self.cv.delete('mark')
        if p:
            x,y,rx,ry=p
            self.cv.create_oval(x-rx,y-ry,x+rx,y+ry,outline=MINT,width=5,outlinestipple='gray50',tags='mark')
    def enter_board(self,e):
        if not self.paused and not self.arm and not e.state & (1|256|512|1024):
            if self.engine.context!='Practice':
                self.engine.reset()
                self.engine.context='Practice'
            t=time.monotonic()
            self.engine.sample_path((e.x,e.y),t)
            self.engine.trace.sample((e.x,e.y),t)
    def press(self,e):
        self.cv.focus_set()
        if self.engine.context!='Practice':
            self.engine.step(self.practice,'Practice',(e.x,e.y),time.monotonic())
        self.pdown=True
        self.sample(e,1)
    def release(self,e):
        self.pdown=False
        self.sample(e,0)
        self.refresh()
    def motion(self,e):
        self.sample(e,1 if self.pdown or e.state&256 else 0)
    def sample(self,e,held):
        if self.paused or self.arm or e.state&(1|512|1024) or self.r.focus_displayof() is None:
            self.clear()
            return
        p=e.x,e.y
        if not (0<=e.x<self.cv.winfo_width() and 0<=e.y<self.cv.winfo_height()):
            self.clear()
            return
        self.active='Practice'
        t=time.monotonic()
        q=self.engine.step(self.practice,'Practice',p,t,held,self.mode.get(),self.threshold.get()/100)
        self.paint_path()
        mark=self.engine.mark
        self.showmark((*mark[0],*mark[3]) if mark and self.draw_ring.get() else None)
        if mark:self.report.config(text=(str(mark[4])+' spots' if mark[4]>1 else '1 spot')+' / %d'%round(mark[1]*100))
        if q and not held:
            if WIN:
                hwnd=win.root(self.cv.winfo_id(),2)
                x,y=self.cv.winfo_rootx(),self.cv.winfo_rooty()
                ok=win.move(hwnd,win.bounds(hwnd),(x+p[0],y+p[1]),(x+q[0],y+q[1]),strict=self.engine.steering)
            else:
                self.cv.event_generate('<Motion>',x=q[0],y=q[1],warp=True)
                ok=(p,q)
            if ok:
                if WIN:ok=tuple((a-x,b-y) for a,b in ok)
                self.engine.confirmed(*ok)
                if not self.engine.steering:self.refresh()
            else:self.engine.rejected()
    def eligible(self,name):
        return bool(name and name not in PROTECTED and name not in self.excluded and
                    ((self.all_apps and not self.exclusion_error) or name in self.enabled))
    def toggle_all(self):
        self.all_apps=self.all_flag.get() and not self.exclusion_error
        self.all_flag.set(self.all_apps)
        self.arm=None
        self.focus=None
        self.panel_read=0
        self.clear()
        self.update_allowed()
        self.message('All eligible apps enabled for this session.' if self.all_apps else 'Individual app mode.')
        if self.paused:self.message('Paused. Click Resume to continue.')
    def refresh_exclusions(self):
        self.exlist.delete(0,'end')
        for name in sorted(self.excluded):self.exlist.insert('end',name)
    def store_exclusions(self,names):
        if self.exclusion_error:
            messagebox.showwarning('Exclusions','Could not read the existing exclusion list. Check '+str(self.exclude_file))
            return False
        try:
            HOME.mkdir(exist_ok=True,parents=True)
            tmp=self.exclude_file.with_suffix('.tmp')
            tmp.write_text(json.dumps(sorted(names)),encoding='utf8')
            tmp.replace(self.exclude_file)
        except OSError:
            self.disable()
            messagebox.showerror('Exclusions','Could not save exclusions. Desktop assistance is off.')
            return False
        self.excluded=names
        self.enabled.difference_update(names)
        self.refresh_exclusions()
        self.panel_read=0
        self.clear()
        self.update_allowed()
        return True
    def exclude(self,name):
        name=name.strip().lower()
        if not name or any(c in name for c in '/\\:*?"<>|') or len(name)>255:
            messagebox.showinfo('Exclude app','Enter an executable name, for example notepad.exe')
            return
        if not name.endswith('.exe'):name+='.exe'
        if self.store_exclusions(self.excluded|{name}):
            self.exe_name.set('')
            self.message('Excluded '+name)
    def unexclude(self):
        idx=self.exlist.curselection()
        if idx and self.store_exclusions(self.excluded-{self.exlist.get(idx[0])}):
            self.message('Removed the exclusion.')
    def countdown(self,exclude=False):
        if not WIN:return
        self.excluding=exclude
        self.pause(False)
        self.arm=time.monotonic()+5
        if exclude:self.book.select(self.board)
    def update_allowed(self):
        self.armbutton.config(text='Manage exclusions' if self.all_apps else 'Enable app in 5 seconds',
            command=(lambda:self.book.select(self.exceptions)) if self.all_apps else self.countdown)
        summary=f'All eligible apps · {len(self.excluded)} excluded' if self.all_apps else (', '.join(sorted(self.enabled))[:105] or 'No apps enabled')
        self.allowed.config(text=summary)
    def disable(self):
        self.arm=None
        self.all_flag.set(False)
        self.all_apps=False
        self.focus=None
        self.panel_read=0
        self.enabled.clear()
        self.clear()
        self.update_allowed()
        self.message('All desktop apps disabled.')
    def disallow(self):
        if self.pick.get()=='Practice':return
        name=self.pick.get().split(' | ')[0]
        if self.all_apps:
            self.exclude(name)
            return
        self.enabled.discard(name)
        self.update_allowed()
        self.clear()
    def forget(self):
        name=self.pick.get()
        if not messagebox.askyesno('Forget layout','Remove learned spots and statistics for '+name+'?'):return
        if name=='Practice':self.reset_board()
        self.engine.last_moves.pop(id(self.models.get(name)),None)
        self.models.pop(name,None)
        self.clear()
        self.dirty=True
        self.save()
        self.refresh()
    def erase(self):
        if not messagebox.askyesno('Erase local history','Delete all learned spots, app names and statistics?'):return
        self.disable()
        self.engine.last_moves.clear()
        self.models.clear()
        self.reset_board()
        self.dirty=self.load_error=False
        try:
            FILE.unlink(missing_ok=True)
            FILE.with_suffix('.tmp').unlink(missing_ok=True)
        except OSError:messagebox.showerror('Could not erase',str(FILE))
        self.refresh()
    def update_totals(self):
        assist,saved,n=totals(self.models.values())
        self.desktop_saved.config(text=f'{round(saved):,} px net saved')
        good,bad,eff=breakdown(self.models.values())
        self.net_info.config(text=f'Desktop   ·   {good:,.0f} beneficial px    /    {bad:,.0f} wasted px    /    {eff} efficiency')
        self.desktop_distance.config(text=f'{round(assist):,} px assisted')
    def explain(self,m):
        if self.mode.get()=='Highlight':return 'Highlight only. Select Magnetic to move the pointer.'
        if self.mode.get() in (COMBINED,'Magnetic','Power steering') and self.strength.get()==0:return 'Strength is 0%. Increase it for movement.'
        if not m.get('nudges',0):return 'Prediction hits can occur without a nudge.'
        return 'Net saved measures progress toward a pause or click.'
    def refresh(self):
        programs=sorted({k.partition(' | ')[0] for k in self.models})
        if tuple(self.exe_name.cget('values'))!=tuple(programs):self.exe_name['values']=programs
        names=['Practice']+sorted(self.models)
        if tuple(self.pick.cget('values'))!=tuple(names):self.pick['values']=names
        if self.pick.get() not in names:self.pick.set('Practice')
        hist=self.book.index('current')==1
        m=self.models.get(self.pick.get() if hist else self.active,self.practice)
        if self.book.index('current')==0:m=self.practice
        self.update_totals()
        good,bad,eff=breakdown([m])
        detail=f'{good:,.0f} beneficial px   /   {bad:,.0f} wasted px   /   {eff} efficiency' if m.get('nudges') else self.explain(m)
        self.last_click.config(text=panel.movement_text(self.engine.last_move(m)))
        self.scope.config(text=('Practice only' if m is self.practice else 'Selected desktop layout')+'   /   '+detail)
        for v,s in zip(self.cards,[('%d / %d'%(m['hits'],m['trials'])),f"{m.get('nudges',0):,}",f"{round(m.get('assisted',m['pixels'])):,}",f"{round(good-bad):,}"]):
            v.config(text=str(s))
        if hist:self.heat()
    def heat(self):
        name=self.pick.get()
        if name=='Practice':
            m=self.practice
            w,h=getattr(self,'size',(700,340))
        elif name in self.models:
            m=self.models[name]
            w,h=m['size']
        else:return
        c=self.map
        c.delete('all')
        W,H=c.winfo_width(),c.winfo_height()
        scale=min((W-28)/max(1,w),(H-28)/max(1,h))
        if scale<=0:return
        x0=(W-w*scale)/2
        y0=(H-h*scale)/2
        c.create_rectangle(x0,y0,W-x0,H-y0,outline='#7190a0')
        def draw_region(g,level):
            if 'size' not in g:return
            x,y=g['p']
            a,b=g['size']
            c.create_oval(x0+(x-a)*scale,y0+(y-b)*scale,x0+(x+a)*scale,y0+(y+b)*scale,
                          outline=MINT if not level else '#549da9',width=1 if level else 2)
            for child in g.get('children',()):draw_region(child,level+1)
        for g in self.regions(m):draw_region(g,0)
        for s in m['spots']:
            x,y=s['p']
            x,y=x0+x*scale,y0+y*scale
            d=5+min(13,s['count']**.5*2)
            c.create_oval(x-d,y-d,x+d,y+d,fill=MINT if s['count']>=(3 if self.mode.get()=='Teleport' else 2) else '#89a4b5',outline='')
            c.create_text(x,y,text=str(s['count']),fill=NAVY,font=('Segoe UI',8,'bold'))
        self.summary.config(text=f"Ovals = groups. Numbers = clicks.   Legacy estimate: {m['pixels']:,.0f} px (excluded from net)")
    def desk(self,t):
        esc=win.down(27)
        if esc and not self.escape:self.pause(True)
        self.escape=esc
        if self.paused:return
        if self.arm:
            if t<self.arm:
                self.message('Switch to the app to %s in %d seconds…'%('exclude' if self.excluding else 'enable',int(self.arm-t+1)))
                return
            self.arm=None
            process=win.owner(win.fg())
            name=win.name(process)
            if not name or process==os.getpid() or name in PROTECTED:
                self.message('No eligible app selected. Try again.')
                return
            if self.excluding:
                self.exclude(name)
                return
            if name in self.excluded:
                self.message('Remove '+name+' from Exclusions first.')
                return
            self.enabled.add(name)
            self.update_allowed()
            self.message('Enabled '+name)
        if not self.enabled and not self.all_apps:return
        h=win.fg()
        process=win.owner(h)
        if (h,process)!=self.focus:
            self.clear()
            self.focus=(h,process)
            self.last_app=win.name(process)
        if process==os.getpid():
            self.active='Practice'
            self.message('All eligible apps enabled' if self.all_apps else 'Practice board  /  Selected apps only')
            return
        name=self.last_app
        if not self.eligible(name) or win.down(16):
            self.clear()
            self.message('Bypassed' if win.down(16) else ('Excluded '+name if name in self.excluded else 'Waiting for an enabled app'))
            return
        box=win.bounds(h)
        p=win.cursor()
        if not box or not p or not win.inside(h,p):
            self.clear()
            return
        x0,y0,w,hgt=box
        x,y=p[0]-x0,p[1]-y0
        def safe(a,b):
            return 7<=a<w-7 and 7<=b<hgt-7 and not (a>w-180 and b<60)
        if not safe(x,y):
            self.clear()
            return
        layout=f"{name} | {w} x {hgt}"+(' max' if win.maxed(h) else '')
        if layout not in self.models:
            if not win.buttons():
                self.clear()
                self.message('Ready  /  '+layout+'  /  Click to start learning')
                return
            if len(self.models)>=100:
                self.clear()
                self.message('Layout limit reached. Forget unused layouts.')
                return
            self.models[layout]=dict(new_model(),size=[w,hgt])
            self.engine.step(self.models[layout],(h,box,layout),(x,y),t-.001)
        m=self.models[layout]
        if self.engine.context!=(h,box,layout):self.hide_path()
        self.active=layout
        before=m['clicks'],m.get('scored',0)
        q=self.engine.step(m,(h,box,layout),(x,y),t,win.buttons(),self.mode.get(),self.threshold.get()/100)
        self.paint_path((x0,y0))
        changed=before!=(m['clicks'],m.get('scored',0))
        if changed:self.dirty=True
        mark=self.engine.mark
        target=None
        if mark:
            a,b=map(round,mark[0])
            if safe(a,b) and win.inside(h,(x0+a,y0+b)):target=(x0+a,y0+b,*mark[3])
        if self.ring:self.ring.mark(target if self.draw_ring.get() else None)
        if q and target and safe(*q):
            dest=(x0+q[0],y0+q[1])
            moved=win.move(h,box,p,dest,strict=True) if self.engine.steering else win.move(h,box,p,dest)
            if moved:
                self.engine.confirmed(*((a-x0,b-y0) for a,b in moved))
                self.dirty=True
                self.update_totals()
        if q and self.engine.proposed:self.engine.rejected()
        if changed:self.update_totals()
        self.message(self.mode.get()+'  /  '+layout+'  /  '+str(m['clicks'])+' clicks')
    def poll(self):
        t=time.monotonic()
        try:
            if WIN:
                self.desk(t)
                self.display_tick(t)
            if self.engine.context=='Practice' and self.engine.check_rest(self.practice,t):
                self.refresh()
            if self.path_until and t>=self.path_until:self.hide_path()
            if self.demo_mark and self.engine.mark and t-self.engine.mark[2]>.23:self.showmark(None)
            if t-self.last_stat>.6:
                self.refresh()
                self.last_stat=t
            if t>self.save_due:
                self.save()
                self.save_due=t+15
        except Exception:
            traceback.print_exc()
            self.pause(True)
            self.message('Paused after an error. See console.')
        self.timer=self.r.after(9 if (self.enabled or self.all_apps) and not self.paused else 65,self.poll)
if __name__=='__main__':
    testing=sys.argv[1:]==['--check-startup']
    if testing:
        import tempfile
        sandbox=tempfile.TemporaryDirectory()
        HOME=Path(sandbox.name)
        FILE=HOME/'spots.json'
    root=tk.Tk()
    if testing:root.withdraw()
    app=App(root)
    if testing:
        root.update_idletasks()
        app.close()
        sandbox.cleanup()
    else:
        root.mainloop()
