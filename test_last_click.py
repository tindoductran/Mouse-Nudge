from unittest import TestCase
import panel
from predictor import Engine,learn,new_model

class LastClick(TestCase):
    def setUp(self):
        self.e=Engine()
        self.m=new_model()
        self.spot=learn(self.m,(800,20))
        self.step((0,0),0)
    def step(self,p,t,b=0):
        self.e.step(self.m,'app',p,t,b)
    def click(self,p,t):
        self.step(p,t,1)
        self.step(p,t+.02)
    def assist(self,a,b,t):
        self.e.proposed=(self.spot,t,500,self.m)
        self.e.confirmed(a,b)
    def result(self):
        return self.e.last_move(self.m)[1:]
    def test_example(self):
        for enabled in (True,False):
            self.setUp()
            self.e.trace.enabled=enabled
            self.step((200,0),.1)
            self.assist((200,0),(300,0),.1)
            self.step((300,0),.11)
            self.click((300,200),.6)
            self.assertEqual(self.result(),(400,100))
            data=panel.snapshot({'app':self.m},'app',False,self.e.desktop_move({'app':self.m}))
            self.assertEqual(data[-1],'Last click   ·   You 80% (400 px)   ·   Assisted 20% (100 px)   ·   Total 500 px')
            self.assertEqual(list(panel.drawing(data))[-1][5],data[-1])
    def test_backtrack(self):
        self.step((30,40),.1)
        self.click((0,0),.3)
        self.assertEqual(self.result(),(100,0))
        self.click((0,0),.5)
        self.assertEqual(self.result(),(100,0))
        self.click((3,4),.7)
        self.assertEqual(self.result(),(5,0))
    def test_long_rest(self):
        self.step((100,0),.1)
        self.assist((100,0),(150,0),.1)
        self.click((190,0),3.5)
        self.assertEqual(self.result(),(40,0))
    def test_two_nudges(self):
        self.step((20,0),.1)
        self.assist((21,0),(31,0),.1)
        self.step((41,0),.2)
        self.assist((41,0),(39,0),.2)
        self.click((48,0),.5)
        self.assertEqual(self.result(),(40,12))
    def test_drag(self):
        self.step((75,0),.1,1)
        self.step((95,0),.2,1)
        self.step((95,0),.3)
        self.assertIsNone(self.e.last_move(self.m))
    def test_launch_and_empty(self):
        self.assertEqual(self.e.strength,50)
        self.click((0,0),.1)
        self.assertIsNone(self.e.last_move(self.m))
        self.assertNotIn('%',panel.movement_text(None))
    def test_latest_layout(self):
        self.click((30,0),.1)
        other=new_model()
        self.e.step(other,'other',(40,0),.3)
        self.e.step(other,'other',(90,0),.4,1)
        self.e.step(other,'other',(90,0),.5)
        self.assertEqual(self.e.desktop_move({'a':self.m,'b':other})[1:],(50,0))
        self.assertEqual(self.result(),(30,0))
