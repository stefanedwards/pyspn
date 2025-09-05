import pytest
from PySPN import Arc, Transition, Place, InhibitoryArc


def test_incoming_disables():
    p1 = Place("p1", tokens=1)
    t1 = Transition("t1").enable()
    a = Arc()
    t1.register_incoming(p1, a)
    assert t1.incoming_arcs[p1] is a

    assert t1.is_enabled()

    a.multiplicity = 2
    assert not t1.is_enabled()

    p1.tokens = 0
    assert not t1.is_enabled()
    
def test_inhibitory_disables():
    p1 = Place("p1", tokens=1)
    t1 = Transition("t1").enable()
    a = InhibitoryArc()
    t1.register_conditional(p1, a)
    assert t1.conditional_arcs[p1] is a
    assert not t1.is_enabled()

    p1.tokens = 0
    assert t1.is_enabled()

def test_outgoing():
    p1 = Place("p1", tokens=1)
    t1 = Transition("t1").enable()
    a = Arc()
    t1.register_outgoing(p1, a)

    assert t1.outgoing_arcs[p1] is a

    