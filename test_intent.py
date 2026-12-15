from unittest import TestCase
from predictor import Engine,new_model,totals
from trail import strokes,MINT,CORAL,PURPLE

class Intent(TestCase):
    def setUp(self):
        self.e=Engine()
        self.e.trace.rest_seconds=.5  # Exercise the original 500 ms preset.
        self.m=new_model()
        self.step(0,0)
        self.click(0,.05)
    def step(self,y,t,b=0):
        self.e.step(self.m,'win',(20,y),t,b)
    def click(self,y,t):
        self.step(y,t,1)
        self.step(y,t+.04)
        return self.e.trace.finished
    def nudge(self,a,b,t):
        self.step(a,t)
        self.e.proposed=(self.m['spots'][0],t,500,self.m)
        self.e.confirmed((20,a),(20,b))
    def test_read_and_return(self):
        self.nudge(20,90,.15)
        self.step(160,.25)
        self.step(160,.75)
        self.assertEqual(totals([self.m]),(70,70,1))
        self.assertEqual((self.m['clicks'],self.m['trials'],len(self.m['spots'])),(1,0,1))
        self.step(160,.95)
        self.nudge(130,60,1)
        route=self.click(0,1.2)
        self.assertEqual(route.pauses,[(20,160)])
        colors=[c for _,c,w in strokes(route)]
        self.assertEqual(colors.count(MINT),4)
        self.assertEqual(colors.count(PURPLE),1)
        self.assertNotIn(CORAL,colors)
        self.assertEqual(totals([self.m]),(140,140,2))
        self.assertEqual(self.m['scored'],140)
    def test_short_turn(self):
        self.nudge(20,90,.25)
        self.step(160,.375)
        self.step(100,.874)
        route=self.click(0,1)
        self.assertFalse(route.pauses)
        self.assertEqual(totals([self.m]),(70,-70,1))
    def test_two_without_assists(self):
        self.step(50,.25)
        self.step(55,.45)
        self.step(90,.75)
        self.step(90,1.25)
        route=self.click(12,1.5)
        self.assertEqual(route.pauses,[(20,55),(20,90)])
        self.assertEqual(self.m['clicks'],2)
    def test_long_rest(self):
        self.step(50,.25)
        self.step(90,.85)
        route=self.click(10,4)
        self.assertEqual(route.pauses,[(20,90)])
        self.assertEqual(route[0][0],(20,90))
    def test_hidden(self):
        self.e.trace.clear()
        self.e.trace.enabled=False
        self.nudge(20,80,.25)
        self.step(120,.375)
        self.step(120,.875)
        self.click(0,1)
        self.assertEqual(totals([self.m]),(60,60,1))
        self.assertFalse(self.e.trace.finished)
    def test_bad_nudge_before_rest(self):
        self.nudge(20,80,.25)
        self.step(5,.375)
        self.step(5,.875)
        route=self.click(100,1)
        self.assertIn(CORAL,[c for _,c,_ in strokes(route)])
        self.assertEqual(totals([self.m]),(60,-60,1))
    def test_rest_before_first_click(self):
        self.e.reset()
        self.step(72,1)
        route=self.click(120,1.5)
        self.assertEqual(route.pauses,[(20,72)])
