import unittest
from PySPN import Arc, Transition, Place, InhibitoryArc

class TestArcs(unittest.TestCase):
    def test_incoming(self):
        p1 = Place("p1", tokens=1)
        t1 = Transition("t1").enable()
        a = Arc()
        t1.register_incoming(p1, a)

        self.assertTrue(t1.is_enabled())
        a.multiplicity = 2
        self.assertFalse(t1.is_enabled())

        p1.tokens = 0
        self.assertFalse(t1.is_enabled())
    
    def test_inhibitory(self):
        p1 = Place("p1", tokens=1)
        t1 = Transition("t1").enable()
        t1.register_conditional(p1, InhibitoryArc())
        self.assertFalse(t1.is_enabled())

        p1.tokens = 0
        self.assertTrue(t1.is_enabled())