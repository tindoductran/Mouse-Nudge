from unittest import TestCase
from predictor import Engine,new_model,learn
import panel,trail,tempfile
from pathlib import Path

class Trails(TestCase):
    def setUp(self):
        self.m=new_model()
        self.e=Engine()
        self.e.trace.rest_seconds=.5  # Exercise the original 500 ms preset.
        self.e.step(self.m,'test',(10,30),0)
        self.click(10,.1)
    def click(self,x,t):
        self.e.step(self.m,'test',(x,30),t,1)
        self.e.step(self.m,'test',(x,30),t+.03)
    def move(self,x,y):
        self.e.proposed=(self.m['spots'][0],.25,600,self.m)
        self.e.confirmed((x,30),(y,30))
    def test_multi(self):
        self.assertFalse(self.e.trace.finished)
        self.e.step(self.m,'test',(11,22),.2)
        self.move(20,70)
        self.move(85,75)
        self.click(100,.6)
        pts=self.e.trace.finished
        self.assertEqual(pts[0][0],(10,30))
        self.assertEqual(pts[-1][0],(100,30))
        self.assertIn(((11,22),False),pts)
        self.assertEqual([c for _,c,w in trail.strokes(pts) if w==5 and c!=trail.INK],[trail.MINT,trail.CORAL])
        self.assertEqual(self.e.trace.points,[((100,30),False)])
        self.assertEqual(self.m['beneficial']-self.m['wasted'],40)
    def test_neutral(self):
        self.move(20,80)
        self.click(50,.6)
        self.assertIn(trail.GOLD,[c for _,c,w in trail.strokes(self.e.trace.finished)])
    def test_disabled(self):
        self.e.trace.clear()
        self.e.trace.enabled=False
        self.move(20,70)
        self.click(90,.6)
        self.assertEqual(self.m['beneficial'],50)
        self.assertFalse(self.e.trace.points)
        self.assertFalse(self.e.trace.finished)
    def test_switched(self):
        self.move(20,70)
        self.e.step(self.m,'other',(12,30),.4)
        self.e.step(self.m,'test',(12,30),.5)
        self.click(90,.6)
        self.assertFalse(self.e.trace.finished)
    def test_compact(self):
        self.move(20,70)
        for i in range(6000):self.e.trace.add((i,0))
        self.click(80,.6)
        self.assertLessEqual(len(self.e.trace.finished),2048)
        self.assertEqual(self.e.trace.finished[1:3],[((20,30),False),((70,30),True)])
    def test_settings(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'display.json'
            self.assertTrue(panel.path_on(p))
            p.write_text('{"ring":false}')
            self.assertTrue(panel.path_on(p))
            panel.save_settings(p,'Hidden',False,False)
            self.assertFalse(panel.path_on(p))
