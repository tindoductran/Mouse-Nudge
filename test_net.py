import unittest
from predictor import Engine, new_model, breakdown, totals,learn
from panel import snapshot,drawing

class Net(unittest.TestCase):
    def setUp(self):
        self.m=new_model()
        self.e=Engine()
        self.e.step(self.m,'win',(10,20),0)
        self.clock=.1
        self.spot=learn(self.m,(700,500))
    def move(self,a,b):
        self.e.proposed=(self.spot,self.clock,600,self.m)
        self.e.confirmed(a,b)
    def click(self,p):
        self.clock+=.2
        self.e.step(self.m,'win',p,self.clock,1)
        self.e.step(self.m,'win',p,self.clock+.05)
    def test_mixed(self):
        self.move((0,0),(100,0))
        self.e.step(self.m,'win',(102,0),1.8)
        self.clock=1.85
        self.move((110,0),(90,0))
        self.click((200,0))
        self.click((300,0))
        self.assertEqual(totals([self.m]),(120,80,2))
        self.assertEqual(breakdown([self.m]),(100,20,'67%'))
    def test_negative(self):
        self.move((100,0),(200,0))
        self.click((90,0))
        self.assertEqual(breakdown([self.m]),(0,100,'-100%'))
        data=snapshot({'abc.exe | x':self.m},'abc.exe')
        self.assertEqual(data[3][0],'-100')
        self.assertTrue(any('-100%' in str(row) for row in drawing(data)))
    def test_sideways(self):
        self.move((0,0),(100,0))
        self.click((50,200))
        self.assertEqual(breakdown([self.m]),(0,0,'0%'))
    def test_partial(self):
        self.move((0,0),(3,0))
        self.click((3,4))
        self.assertEqual(breakdown([self.m]),(1,0,'33%'))
    def test_overshoot(self):
        self.move((0,0),(100,0))
        self.click((70,0))
        self.assertEqual(breakdown([self.m]),(40,0,'40%'))
    def test_switch(self):
        self.move((0,0),(100,0))
        self.e.step(self.m,'other',(100,0),1)
        self.e.step(self.m,'win',(200,0),2)
        self.clock=2.1
        self.click((200,0))
        self.assertEqual(breakdown([self.m]),(0,0,'—'))
    def test_drag(self):
        self.move((0,0),(100,0))
        self.e.step(self.m,'win',(200,0),.3,1)
        self.e.step(self.m,'win',(250,0),.4,1)
        self.e.step(self.m,'win',(250,0),.5)
        self.clock=2.1
        self.click((200,0))
        self.assertEqual(breakdown([self.m]),(0,0,'—'))
