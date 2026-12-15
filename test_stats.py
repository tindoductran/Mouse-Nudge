from unittest import TestCase
from predictor import Engine,learn,new_model,totals
class Stats(TestCase):
    def setUp(self):
        self.e=Engine()
        self.m=new_model()
        for i in range(4):learn(self.m,(600,270))
    def sweep(self,mode='Magnetic',confirm=True):
        for i in range(17):
            t=.012*i
            p=100+14*i,270
            q=self.e.step(self.m,'app',p,t,mode=mode)
            if q and confirm:
                self.e.confirmed(p,q)
                self.e.confirmed(p,q)
                return q[0]-p[0]
    def click(self,x,t=.4):
        self.e.step(self.m,'app',(x,270),t,1)
        self.e.step(self.m,'app',(x,270),t+.05)
    def test_before_after(self):
        d=self.sweep()
        self.assertGreater(d,0)
        self.assertEqual(totals([self.m]),(d,0,1))
        self.click(600)
        self.assertEqual(totals([self.m]),(d,d,1))
    def test_miss(self):
        d=self.sweep()
        self.click(410)
        self.assertEqual(totals([self.m]),(d,d,1))
    def test_no_move(self):
        self.sweep('Highlight')
        self.click(600)
        self.assertEqual(self.m['hits'],1)
        self.assertEqual(totals([self.m]),(0,0,0))
    def test_denied(self):
        self.sweep(confirm=False)
        self.click(600)
        self.assertEqual(totals([self.m]),(0,0,0))
    def test_late(self):
        d=self.sweep()
        self.click(600,2.3)
        self.assertEqual(totals([self.m]),(d,d,1))
    def test_old_records(self):
        del self.m['assisted'],self.m['nudges']
        self.m['pixels']=200.
        self.assertEqual(totals([self.m]),(200,0,0))
        d=self.sweep()
        self.click(600)
        self.assertEqual(totals([self.m,{'pixels':88}]),(288+d,d,1))
