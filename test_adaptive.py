import unittest
from predictor import Engine,targets,learn,new_model

class Adaptive(unittest.TestCase):
    def setUp(self):
        self.m=new_model()
        for x in (200,310,420,530,640):learn(self.m,(x,55))
    def sweep(self,x=200,strength=32,mode='Magnetic'):
        e=Engine()
        e.strength=strength
        seen=[]
        moves=[]
        y=720
        for i in range(120):
            y-=7
            if y<=60:break
            p=(x,y)
            q=e.step(self.m,'tabs',p,i*.012,mode=mode,threshold=.80)
            if e.mark and (not seen or seen[-1]!=e.mark[4]):seen.append(e.mark[4])
            if q:
                moves.append((e.mark[4],y-q[1]))
                self.assertEqual(q[0],x)
                self.assertGreaterEqual(q[1],94)
                e.confirmed(p,q)
                y=q[1]
        return seen,moves,e
    def test_pair(self):
        m=new_model()
        learn(m,(190,54))
        self.assertEqual(targets(m),[])
        learn(m,(300,57))
        self.assertEqual(len(targets(m)[0]['members']),2)
        self.assertFalse(targets(m,0))
    def test_refine(self):
        seen,moves,e=self.sweep()
        self.assertEqual(seen,[5,2,1])
        self.assertEqual([x[0] for x in moves],[5,2])
        self.assertEqual(e.trial['amount'],sum(v for _,v in moves))
    def test_alternate_branch(self):
        self.assertEqual(self.sweep(640,mode='Highlight')[0],[5,3,2,1])
    def test_all_levels_highlight_only(self):
        seen,moves,e=self.sweep(mode='Highlight')
        self.assertEqual(seen,[5,2,1])
        self.assertFalse(moves)
    def test_skip_ambiguous_single(self):
        self.assertNotIn(1,self.sweep(255,mode='Highlight')[0])
    def test_strength_cap(self):
        for strength in range(0,91,5):
            seen,moves,e=self.sweep(strength=strength)
            self.assertLessEqual(e.used,round(328.125*strength/100)+.01)
            self.assertLessEqual(len(moves),3)
            self.assertTrue(all(a[0]>b[0] for a,b in zip(moves,moves[1:])))
    def test_no_teleport(self):
        self.assertFalse(self.sweep(mode='Teleport')[1])
    def test_no_extra_nudge_while_held(self):
        e=Engine()
        for i in range(65):
            p=(200,720-8*i)
            q=e.step(self.m,'tabs',p,i*.013,buttons=int(i>=16),mode='Magnetic')
            if q:
                self.assertLess(i,16)
                e.confirmed(p,q)
        self.assertIsNone(e.mark)
