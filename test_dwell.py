from unittest import TestCase
from predictor import Engine,new_model,learn

class Dwell(TestCase):
    def setUp(self):
        self.e=Engine()
        self.e.trace.rest_seconds=.5  # Exercise the original 500 ms preset.
        self.m=new_model()
        self.move(10,0)
    def move(self,x,t,b=0):
        self.e.step(self.m,'win',(x,50),t,b)
    def click(self,x,t):
        self.move(x,t,1)
        self.move(x,t+.03)
        return self.e.trace.finished
    def test_first_rest(self):
        self.move(80,1)
        self.move(120,4)
        self.assertEqual(self.click(190,4.3),[((80,50),False),((120,50),False),((190,50),False)])
        self.assertEqual(self.m['clicks'],1)
    def test_short(self):
        self.click(10,.1)
        self.move(90,1)
        self.assertEqual(self.click(200,3.99)[0][0],(10,50))
    def test_latest_jitter(self):
        self.click(10,.1)
        self.move(90,1)
        self.move(92,4)
        self.move(180,5)
        self.move(184,6)
        self.move(182,8)
        self.assertEqual(self.click(210,9)[0][0],(182,50))
    def test_slow_progress(self):
        self.click(10,.1)
        for i in range(1,10):self.move(10+4*i,i)
        self.assertEqual(self.click(90,10)[0][0],(10,50))
    def test_score_unchanged(self):
        self.click(10,.1)
        for start,end,t in [(20,60,.5),(80,110,4.1)]:
            self.move(start,t)
            self.e.proposed=(self.m['spots'][0],t,600,self.m)
            self.e.confirmed((start,50),(end,50))
        pts=self.click(150,5)
        self.assertEqual(pts[0][0],(60,50))
        self.assertEqual([p for p,assist in pts if assist],[(110,50)])
        self.assertEqual(self.m['beneficial'],70)
    def test_context_reset(self):
        self.move(90,1)
        self.move(90,5)
        self.e.reset()
        self.move(110,6)
        self.assertFalse(self.click(140,6.4))
