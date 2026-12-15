import unittest
from predictor import Engine,targets,learn,new_model,inside_target
from ring_shape import raster

class Groups(unittest.TestCase):
    def setUp(self):
        self.m=new_model()
        for x in (300,410,520):learn(self.m,(x,60))
    def run_move(self,strength,mode='Magnetic',buttons=0):
        e=Engine()
        e.strength=strength
        moves=[]
        for i in range(18):
            y=530-11*i
            q=e.step(self.m,'tabs',(300,y),i*.012,buttons,mode,.80)
            if q:
                self.assertEqual(q[0],300)
                self.assertGreater(q[1],125)
                moves.append(y-q[1])
                e.confirmed((300,y),q)
        self.assertLessEqual(len(moves),1)
        return e,sum(moves)
    def test_group(self):
        groups=targets(self.m)
        self.assertEqual(len(groups),1)
        self.assertTrue(all(inside_target(groups[0],s['p']) for s in self.m['spots']))
    def test_range(self):
        self.assertFalse(targets(self.m,90))
        self.assertFalse(targets(self.m,0))
    def test_non_chain(self):
        for x in range(630,1300,110):learn(self.m,(x,60))
        groups=targets(self.m)
        self.assertGreaterEqual(len(groups),2)
        for group in groups:self.assertLessEqual(group['size'][0],320)
    def test_no_teleport_to_new_group(self):
        self.assertEqual(self.run_move(90,'Teleport')[1],0)
    def test_strength(self):
        values=[self.run_move(v)[1] for v in (0,16,32,50,70,90)]
        self.assertEqual(values[0],0)
        self.assertTrue(all(b>a for a,b in zip(values,values[1:])),values)
        self.assertEqual(values[2],69)  # 66% of the sweep budget for the broad group
    def test_feedback(self):
        e,amount=self.run_move(50)
        e.step(self.m,'tabs',(460,60),.4,1)
        e.step(self.m,'tabs',(460,60),.45)
        self.assertEqual(self.m['hits'],1)
        self.assertGreater(self.m['beneficial'],0)
        self.assertLess(self.m['beneficial'],amount)
    def test_held(self):
        self.assertEqual(self.run_move(90,buttons=1)[1],0)
    def test_hollow(self):
        w,h,p=raster(135,25)
        self.assertEqual(len(p),w*h*4)
        self.assertEqual(p[4*(w*(h//2)+w//2)+3],0)
        self.assertEqual(p[4*(w*(h//2)+w//2+135)+3],255)
        self.assertEqual(p[4*(w*6+w//2)+3],255)
    def test_inside(self):
        e=Engine()
        for i in range(17):
            self.assertIsNone(e.step(self.m,'tabs',(320+10*i,60),.01*i,mode='Magnetic'))
