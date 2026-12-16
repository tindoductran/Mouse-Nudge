import unittest
from predictor import Engine,learn,new_model
from trail import strokes,MINT

class Steering(unittest.TestCase):
    def setUp(self):
        self.e=Engine()
        self.m=new_model()
        for x in (200,310,420,530,640):learn(self.m,(x,55))
        self.p=(200,720)
        self.t=0
    def sample(self,dy=-7,dx=0,buttons=0,mode='Power steering'):
        self.t+=.012
        self.p=(self.p[0]+dx,self.p[1]+dy)
        return self.e.step(self.m,'tabs',self.p,self.t,buttons,mode,.8)
    def start(self):
        for i in range(45):
            q=self.sample()
            if q:
                self.e.confirmed(self.p,q)
                self.p=q
                return
        self.fail('No initial assist')
    def test_repeated_group_and_trail(self):
        self.sample(0)
        self.sample(0,buttons=1)
        self.sample(0)
        for i in range(34):
            q=self.sample()
            if q:
                self.assertEqual(self.e.mark[4],5)
                self.assertTrue(0<self.p[1]-q[1]<=14)
                self.e.confirmed(self.p,q)
                self.p=q
        self.assertGreater(self.e.nudges,4)
        self.assertLessEqual(self.e.used,208)
        self.sample(0,buttons=1)
        self.sample(0)
        green=sum(c==MINT and w==5 for _,c,w in strokes(self.e.trace.finished))
        self.assertEqual(green,self.m['nudges'])
        self.assertGreater(green,4)
    def test_echo_and_stop(self):
        self.start()
        for _ in range(40):self.assertIsNone(self.sample(0))
    def test_reverse(self):
        self.start()
        for _ in range(10):self.assertIsNone(self.sample(7))
    def test_perpendicular(self):
        self.start()
        for _ in range(8):self.assertIsNone(self.sample(0,6))
    def test_drag(self):
        self.start()
        for _ in range(12):self.assertIsNone(self.sample(buttons=1))
    def test_zero(self):
        self.e.strength=0
        for _ in range(80):self.assertIsNone(self.sample())
    def test_rejected(self):
        self.start()
        for _ in range(12):
            if self.sample():
                self.e.rejected()
                break
        self.assertIsNone(self.e.proposed)
        self.assertEqual(self.m['nudges'],1)
        self.start()
        self.assertEqual(self.m['nudges'],2)
    def test_one_spot(self):
        self.m=new_model()
        for _ in range(10):learn(self.m,(200,55))
        for _ in range(9):self.start()
        self.assertEqual(self.e.nudges,9)
