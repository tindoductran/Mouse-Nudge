import unittest
from unittest.mock import Mock
from MouseNudge import App, PROTECTED

class AppTests(unittest.TestCase):
    def setUp(self):
        a=self.a=App.__new__(App)
        a.enabled={'first.exe'}
        a.excluded={'private.exe'}
        a.paused=False
        a.all_flag=Mock()
        a.clear=Mock()
        a.update_allowed=Mock()
        a.message=Mock()
    def test_switch(self):
        a=self.a
        for enabled in (True,False):
            a.all_flag.get.return_value=enabled
            a.toggle_all()
            self.assertTrue(a.eligible('first.exe'))
            self.assertEqual(a.eligible('later.exe'),enabled)
            for name in [None,'','private.exe',*PROTECTED]:
                self.assertFalse(a.eligible(name))
    def test_disable(self):
        a=self.a
        a.all_apps=True
        a.disable()
        self.assertFalse(a.eligible('first.exe'))
        self.assertFalse(a.eligible('later.exe'))
    def test_bad_exclusions(self):
        a=self.a
        a.exclusion_error=True
        a.all_flag.get.return_value=True
        a.toggle_all()
        self.assertFalse(a.all_apps)
