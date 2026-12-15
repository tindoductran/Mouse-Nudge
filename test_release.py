import unittest, tempfile, hashlib, zipfile
from pathlib import Path
from build_windows import package, STEM
import panel
class Release(unittest.TestCase):
    def test_brand(self):
        self.assertEqual(next(item[5] for item in panel.drawing(panel.snapshot({},None)) if item[0]=='text'),'Mouse Nudge')
    def test_packaging(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            source=out/'dist'
            (source/'_internal').mkdir(parents=True)
            with self.assertRaises(RuntimeError):package(source,out)
            (source/'Mouse Nudge.exe').write_bytes(b'fixture')
            (source/'_internal'/'data').write_bytes(b'data')
            (out/'spots.json').write_text('{}')
            package(source,out)
            z=out/(STEM+'.zip')
            with zipfile.ZipFile(z) as f:
                self.assertEqual(set(f.namelist()),{'Mouse Nudge/Mouse Nudge.exe','Mouse Nudge/_internal/data','Mouse Nudge/README.txt'})
            self.assertEqual(hashlib.sha256(z.read_bytes()).hexdigest(),(out/(STEM+'.sha256.txt')).read_text().split()[0])
