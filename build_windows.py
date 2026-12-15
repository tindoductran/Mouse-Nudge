"""Build the portable Windows release from a clean temporary environment."""
from pathlib import Path
import os,json,traceback
import hashlib, subprocess, sys, tempfile, zipfile, shutil
ROOT = Path(__file__).resolve().parent
NAME = 'Mouse Nudge'
STEM = 'Mouse-Nudge-3.9-beta3-Windows'

def package(folder, out):
    if not (folder / (NAME+'.exe')).is_file() or not (folder/'_internal').is_dir():
        raise RuntimeError('Missing Windows executable or runtime')
    shutil.copy2(ROOT/'README.txt',folder/'README.txt')
    archive=out/(STEM+'.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob('*')):
            if f.is_file():z.write(f,Path(NAME)/f.relative_to(folder))
    with zipfile.ZipFile(archive) as z:
        if z.testzip():raise RuntimeError('ZIP verification failed')
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    (out/(STEM+'.sha256.txt')).write_text(digest+'  '+archive.name+'\n',encoding='ascii')
    return archive

def tk_options(info,work):
    package_dir=Path(info['package'])
    extension=Path(info['extension'])
    tcl,tk=Path(info['tcl']),Path(info['tk'])
    for f in (package_dir/'__init__.py',package_dir/'ttk.py',extension,tcl/'init.tcl',tk/'tk.tcl'):
        if not f.is_file():raise RuntimeError('Incomplete Tcl/Tk installation. Missing '+str(f))
    # The live probe has already verified Tk. Avoid silently excluding tkinter
    # when the freezer's own isolated probe cannot discover it.
    hooks=work/'hooks'
    pre=hooks/'pre_find_module_path'
    pre.mkdir(parents=True)
    (pre/'hook-tkinter.py').write_text('def pre_find_module_path(api):\n    pass\n',encoding='utf8')
    runtime=work/'load_tk.py'
    runtime.write_text("""import os,sys
os.environ['TCL_LIBRARY']=os.path.join(sys._MEIPASS,'_tcl_data')
os.environ['TK_LIBRARY']=os.path.join(sys._MEIPASS,'_tk_data')
""",encoding='utf8')
    args=['--additional-hooks-dir',hooks,'--runtime-hook',runtime,
          '--hidden-import','tkinter','--hidden-import','tkinter.ttk',
          '--hidden-import','tkinter.messagebox','--hidden-import','_tkinter',
          '--add-binary',str(extension)+':.',
          '--add-data',str(tcl)+':_tcl_data','--add-data',str(tk)+':_tk_data']
    for prefix in ('tcl','tk'):
        for f in extension.parent.glob(prefix+'[0-9]*.dll'):
            args+=['--add-binary',str(f)+':.']
    return args

def probe_interpreters(run,work,env):
    # Discover the base install before any attempt to open Tk in the venv.
    base_file=work/'base.json'
    run(sys.executable,ROOT/'tk_probe.py',base_file,environment=env)
    base=json.loads(base_file.read_text(encoding='utf8'))
    build_env=dict(env,TCL_LIBRARY=base['tcl'],TK_LIBRARY=base['tk'])
    run(sys.executable,'-m','venv',work/'env')
    py=work/'env'/'Scripts'/'python.exe'
    run(py,ROOT/'tk_probe.py',work/'tk.json',environment=build_env)
    info=json.loads((work/'tk.json').read_text(encoding='utf8'))
    return py,info,build_env

def main():
    if sys.platform!='win32':sys.exit('Run this builder on Windows.')
    log=ROOT/'Build-log.txt'
    env=os.environ.copy()
    for key in ('PYTHONHOME','PYTHONPATH','TCL_LIBRARY','TK_LIBRARY','TCLLIBPATH'):
        env.pop(key,None)
    with log.open('w',encoding='utf8') as stream:
        def run(*args,cwd=ROOT,environment=env,timeout=None):
            print('>',*args,flush=True)
            print('>',*args,file=stream,flush=True)
            subprocess.run(args,cwd=cwd,env=environment,stdout=stream,stderr=subprocess.STDOUT,
                           timeout=timeout,check=True)
        try:
            run(sys.executable,'-m','unittest','discover')
            with tempfile.TemporaryDirectory(prefix='MouseNudgeBuild-') as temp:
                work=Path(temp)
                py,info,build_env=probe_interpreters(run,work,env)
                print(info,file=stream,flush=True)
                options=tk_options(info,work)
                print('Downloading build tools. This can take a few minutes.')
                run(py,'-m','pip','install','pyinstaller>=6.10,<7')
                run(py,'-m','PyInstaller','--clean','--onedir','--windowed','--noupx',
                    '--name',NAME,'--specpath',work,'--distpath',work/'dist',
                    '--workpath',work/'build',*options,ROOT/'MouseNudge.py',environment=build_env)
                folder=work/'dist'/NAME
                print('Checking the packaged window. Close any error dialog to continue.')
                run(folder/(NAME+'.exe'),'--check-startup',cwd=folder,timeout=45)
                out=ROOT/'Release'
                out.mkdir(exist_ok=True)
                path=package(folder,out)
                print('Startup check passed. Built',path,flush=True)
        except Exception:
            traceback.print_exc(file=stream)
            print('Build stopped. See Build-log.txt in this folder. No verified release from this run.')
            return 1
    return 0

if __name__=='__main__':
    sys.exit(main())
