import unittest
import trail, test_adaptive
from predictor import COMBINED,Engine,learn,new_model

class Combined(unittest.TestCase):
    def sweep(self,strength=32):
        sim=test_adaptive.Adaptive()
        sim.setUp()
        return sim.sweep(mode=COMBINED,strength=strength)

    def test_refine_after_boost(self):
        _,moves,e=self.sweep()
        self.assertEqual(e.magnetic_count,2)
        self.assertGreater(moves[0][1],15)
        self.assertTrue(any(n==5 and v<15 for n,v in moves))
        self.assertTrue(any(n==2 and v>15 for n,v in moves))
        self.assertEqual(e.nudges,len(moves))
        self.assertEqual(e.used,sum(v for n,v in moves))

    def test_limits(self):
        for strength in (0,1,16,32,50,70,90):
            _,moves,e=self.sweep(strength)
            self.assertLessEqual(e.used,6.5*strength)
            self.assertLessEqual(e.magnetic_count,3)

    def test_stop_or_reverse(self):
        for delta in (0,7):
            e=Engine()
            m=new_model()
            for _ in range(9):learn(m,(200,55))
            y=720
            for i in range(40):
                y-=7
                dest=e.step(m,'tabs',(200,y),i*.012,mode=COMBINED)
                if dest:
                    e.confirmed((200,y),dest)
                    y=dest[1]
                    if e.steering:break
            self.assertTrue(e.steering)
            for j in range(1,10):
                y+=delta
                self.assertIsNone(e.step(m,'tabs',(200,y),(i+j)*.012,mode=COMBINED))

    def test_small_segments(self):
        pts=[((1,2),False),((3,2),True),((10,2),False),((8,2),True),((50,2),False)]
        self.assertEqual([c for _,c,w in trail.strokes(pts) if w==5 and c!=trail.INK],[trail.MINT,trail.CORAL])
        self.assertEqual(len(list(trail.counter(pts,300))),10)
        self.assertFalse(list(trail.counter([((3,5),False)],300)))
