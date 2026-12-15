"""Run in the actual build interpreter to find its working Tcl/Tk libraries."""
import json, os
from pathlib import Path
import sys, tkinter, _tkinter
from tkinter import ttk, messagebox

def library_paths(base,tcl_version,tk_version):
    base=Path(base)
    result={}
    for key,prefix,version,script in (
            ('TCL_LIBRARY','tcl',tcl_version,'init.tcl'),
            ('TK_LIBRARY','tk',tk_version,'tk.tcl')):
        for parent in (base/'tcl',base/'lib',base/'Library'/'lib'):
            folder=parent/(prefix+version)
            if (folder/script).is_file():
                result[key]=str(folder)
                break
    return result

def locate():
    print("Python",sys.version,"base",sys.base_prefix,flush=True)
    if sys.platform=='win32':
        for key,path in library_paths(sys.base_prefix,_tkinter.TCL_VERSION,_tkinter.TK_VERSION).items():
            os.environ.setdefault(key,path)
    for key in ('TCL_LIBRARY','TK_LIBRARY'):
        print(key,os.environ.get(key,'automatic lookup'),flush=True)
    root=tkinter.Tk()
    root.withdraw()
    try:
        ttk.Notebook(root)
        root.update_idletasks()
        return dict(tcl=str(root.tk.eval('info library')),
                    tk=str(root.tk.eval('set tk_library')),
                    extension=_tkinter.__file__,package=str(Path(tkinter.__file__).parent))
    finally:root.destroy()

if __name__=='__main__':
    Path(sys.argv[1]).write_text(json.dumps(locate()),encoding='utf8')
