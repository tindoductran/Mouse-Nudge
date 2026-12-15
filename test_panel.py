import tempfile, unittest
from pathlib import Path
from unittest.mock import Mock,patch
import panel
import MouseNudge as ml
from predictor import Engine,new_model,learn
class TestPanel(unittest.TestCase):
    def test_summary(self):
        models={'test.exe | 640 x 480':dict(new_model(),hits=2,trials=3,nudges=2,beneficial=140,assisted=180),
                'test.exe | 800 x 600':dict(new_model(),hits=1,trials=1,nudges=1,beneficial=20,assisted=20),
                'next.exe | 800 x 600':dict(new_model(),hits=17,trials=18,beneficial=100,assisted=500)}
        data=panel.snapshot(models,'test.exe')
        self.assertEqual(data[1][:4],('260','700','3','20/22'))
        self.assertEqual(data[3][:4],('160','200','3','3/4'))
        self.assertEqual(panel.snapshot(models,None)[3][:4],('—',)*4)
        self.assertEqual(panel.snapshot(models,'next.exe',True)[0],'Paused')
    def test_modes(self):
        b=panel.anchor((0,0,1920,1040),96)
        x,y,w,h=b
        self.assertEqual((x+w,y+h),(1910,1030))
        self.assertTrue(panel.visible('Always visible',b,(x,y)))
        self.assertFalse(panel.visible('Hide on hover',b,(x+20,y+10)))
        self.assertTrue(panel.visible('Hide on hover',b,(x-4,y)))
        self.assertFalse(panel.visible('Hidden',b,(0,0)))
    def test_geometry(self):
        for dpi in (96,120,144,200,300):
            x,y,w,h=panel.anchor((40,10,1280,720),dpi)
            self.assertTrue(x>=40 and y>=10 and x+w<1280 and y+h<720)
    def test_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'display.json'
            self.assertEqual(panel.settings(p),('Hide on hover',True))
            for mode in panel.MODES:
                for ring in (False,True):
                    panel.save_settings(p,mode,ring)
                    self.assertEqual(panel.settings(p),(mode,ring))
    def test_assists_without_ring(self):
        for visibility in panel.MODES:
            app=ml.App.__new__(ml.App)
            app.engine=Engine()
            m=new_model()
            for i in range(5):learn(m,(600,270))
            app.models={'test.exe | 1000 x 700':m}
            app.paused=app.escape=app.dirty=False
            app.arm=app.focus=None
            app.enabled={'test.exe'}
            app.mode=Mock();app.mode.get.return_value='Magnetic'
            app.threshold=Mock();app.threshold.get.return_value=80
            app.draw_ring=Mock();app.draw_ring.get.return_value=False
            app.panel_mode=Mock();app.panel_mode.get.return_value=visibility
            app.message=Mock();app.ring=Mock();app.update_totals=Mock()
            app.showmark=Mock();app.overlay=Mock()
            app.panel_read=app.panel_due=0
            win=Mock()
            win.fg.return_value=12;win.owner.return_value=-9
            win.name.return_value='test.exe'
            win.bounds.return_value=(200,300,1000,700)
            win.maxed.return_value=win.down.return_value=False
            win.buttons.return_value=0;win.inside.return_value=True
            win.move.side_effect=lambda h,box,p,q:(p,q)
            with patch.object(ml,'win',win,create=True):
                for i in range(15):
                    win.cursor.return_value=(300+14*i,570)
                    app.desk(1+i*.012)
                win.cursor.return_value=(800,570)
                win.buttons.return_value=1
                app.desk(1.3)
                win.buttons.return_value=0
                app.desk(1.4)
                app.display_tick(1.5)
            self.assertEqual(m['hits'],1)
            self.assertGreater(m['beneficial'],0)
            self.assertEqual(m['beneficial'],m['assisted'])
            self.assertTrue(all(call.args==(None,) for call in app.ring.mark.call_args_list))
            if visibility=='Hidden':app.overlay.hide.assert_called_once()
            else:self.assertEqual(app.overlay.tick.call_args.args[2][2],'test.exe')
