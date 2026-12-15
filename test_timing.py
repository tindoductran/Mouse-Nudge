import unittest,tempfile
from pathlib import Path
import panel
from predictor import Engine,new_model,learn

class Timing(unittest.TestCase):
    def run_case(self,ms,wait):
        e=Engine()
        m=new_model()
        self.assertEqual(e.trace.rest_seconds,.3)
        if ms:e.trace.rest_seconds=ms/1000
        def step(y,t,b=0):e.step(m,'win',(20,y),t,b)
        step(0,0)
        step(0,.04,1)
        step(0,.08)
        e.proposed=(m['spots'][0],.16,600,m)
        e.confirmed((20,10),(20,80))
        step(120,.24)
        step(0,.24+wait,1)
        step(0,.24+wait+.05)
        return bool(e.trace.finished.pauses),m['beneficial'],m['wasted']
    def test_default(self):
        self.assertEqual(self.run_case(None,.299),(False,0,70))
        self.assertEqual(self.run_case(None,.300),(True,70,0))
    def test_all_presets(self):
        for ms in panel.TIMINGS:
            self.assertEqual(self.run_case(ms,(ms-1)/1000),(False,0,70))
            self.assertEqual(self.run_case(ms,ms/1000),(True,70,0))
    def test_persist(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'display.json'
            self.assertEqual(panel.pause_ms(p),300)
            panel.save_settings(p,'Hidden',False,True,250)
            self.assertEqual(panel.pause_ms(p),250)
            p.write_text('{"pause_ms": -1}')
            self.assertEqual(panel.pause_ms(p),300)
