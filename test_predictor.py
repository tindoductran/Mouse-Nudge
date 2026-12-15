import unittest
from predictor import *

class Test(unittest.TestCase):
    def setUp(self):
        self.e=Engine()
        self.m=new_model()
        self.train((600,270))
    def train(self,p,n=6):
        for _ in range(n):learn(self.m,p)
    def aim(self,mode='Teleport',held=0,y=270):
        return [q for i in range(18) if (q:=self.e.step(self.m,'app',(100+14*i,y),1+.012*i,held,mode,.80))]
    def test_highlight(self):
        self.assertFalse(self.aim('Highlight'))
        self.assertEqual(self.e.mark[0],[600,270])
    def test_move_once(self):
        self.assertEqual(self.aim(),[(600,270)])
    def test_magnet(self):
        jumps=self.aim('Magnetic')
        self.assertEqual(len(jumps),1)
        self.assertTrue(170<jumps[0][0]<400)
    def test_no_drag(self):
        self.assertFalse(self.aim(held=1))
        self.e.step(self.m,'app',(700,270),1.3)
        self.assertEqual(self.m['clicks'],6)
    def test_drag_from_rest(self):
        self.e.step(self.m,'app',(100,270),.97)
        self.assertFalse(self.aim(held=1))
        self.e.step(self.m,'app',(700,270),1.3)
        self.assertEqual(self.m['clicks'],6)
    def test_ambiguous(self):
        self.train((550,270))
        self.assertFalse(self.aim())
    def test_wrong_direction(self):
        self.assertFalse(self.aim(y=495))
    def test_threshold(self):
        self.m=new_model()
        self.train((600,270),2)
        self.assertFalse(self.aim())
    def test_hits(self):
        self.aim()
        self.e.confirmed((200,270),(600,270))
        self.e.step(self.m,'app',(599,270),1.3,1)
        self.e.step(self.m,'app',(600,270),1.4)
        self.assertEqual((self.m['hits'],self.m['beneficial']),(1,398))
    def test_miss(self):
        self.aim()
        self.e.step(self.m,'app',(350,270),1.3,1)
        self.e.step(self.m,'app',(350,270),1.4)
        self.assertEqual(self.m['spots'][0]['bad'],1)
        self.assertEqual(self.m['pixels'],0)
    def test_switch(self):
        self.aim()
        self.e.step(self.m,'another',(599,270),1.3,1)
        self.e.step(self.m,'another',(600,270),1.4)
        self.assertEqual(self.m['clicks'],6)
    def test_cap(self):
        for i in range(200):learn(self.m,(100*i,80))
        self.assertEqual(len(self.m['spots']),160)
if __name__=='__main__':unittest.main()
