import tempfile,unittest
from pathlib import Path
from build_windows import tk_options

class BuilderChecks(unittest.TestCase):
    def test_tk_files(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            info={k:str(base/k) for k in ['package','extension','tcl','tk']}
            with self.assertRaises(RuntimeError):tk_options(info,base)
            for name in ['package/__init__.py','package/ttk.py','extension','tk/tk.tcl','tcl/init.tcl','tk86t.dll','tcl86t.dll']:
                file=base/name
                file.parent.mkdir(exist_ok=True)
                file.touch()
            args=tk_options(info,base)
            self.assertIn('tkinter',args)
            self.assertIn('tkinter.ttk',args)
            self.assertIn(info['tk']+':_tk_data',args)
            self.assertIn(info['tcl']+':_tcl_data',args)
            self.assertEqual(args.count('--add-binary'),3)
            for script in base.rglob('*.py'):
                compile(script.read_text(),str(script),'exec')

class ProbeTests(unittest.TestCase):
    def test_python313_layout(self):
        from tk_probe import library_paths
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/'Python313'
            for script in ('tcl8.6/init.tcl','tk8.6/tk.tcl','tcl8.5/init.tcl'):
                p=base/'tcl'/script
                p.parent.mkdir(parents=True,exist_ok=True)
                p.touch()
            self.assertEqual(library_paths(base,'8.6','8.6'),{
                'TCL_LIBRARY':str(base/'tcl'/'tcl8.6'),'TK_LIBRARY':str(base/'tcl'/'tk8.6')})
    def test_env_before_probe(self):
        import json,sys
        from build_windows import probe_interpreters
        with tempfile.TemporaryDirectory() as d:
            work=Path(d)
            calls=[]
            paths={'tcl':'Python 313/tcl/tcl8.6','tk':'Python 313/tcl/tk8.6'}
            clean={}
            def run(*args,environment=None):
                calls.append(args[0])
                if args[1]=='-m':return
                if args[0]!=sys.executable:
                    self.assertEqual(environment['TCL_LIBRARY'],paths['tcl'])
                    self.assertEqual(environment['TK_LIBRARY'],paths['tk'])
                args[-1].write_text(json.dumps(paths),encoding='utf8')
            py,info,env=probe_interpreters(run,work,clean)
            self.assertEqual(calls,[sys.executable,sys.executable,py])
            self.assertEqual(clean,{})
