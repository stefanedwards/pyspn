import pytest
from PySPN import Arc, Transition, Place, InhibitoryArc


def test_incoming_disables():
    p1 = Place("p1", tokens=1)
    t1 = Transition("t1").enable()
    a = Arc()
    t1.register_incoming(p1, a)
    assert t1.incoming_arcs[p1] is a
    assert t1.is_enabled()
    assert repr(a) == "Arc(1)"

    a.multiplicity = 2
    assert not t1.is_enabled()
    assert repr(a) == "Arc(2)"

    p1.tokens = 0
    assert not t1.is_enabled()

def setup_inhibitory(comp):
    p1 = Place("p1", tokens=1)
    t1 = Transition("t1").enable()
    a = InhibitoryArc(comp=comp)
    t1.register_conditional(p1, a)
    return (p1,t1,a)

def test_inhibitory_eq():
    (p1,t1,a) = setup_inhibitory("=")
    assert repr(a) == "InhibitoryArc(= 1)"
    p1.tokens = 1
    assert t1.is_enabled() == False
    p1.tokens = 1.1
    assert t1.is_enabled() == True
    p1.tokens = 0.9
    assert t1.is_enabled() == True

def test_inhibitory_gt():
    (p1,t1,a) = setup_inhibitory(">")
    assert repr(a) == "InhibitoryArc(> 1)"
    p1.tokens = 1.1
    assert t1.is_enabled() == False
    p1.tokens = 1
    assert t1.is_enabled() == True
    p1.tokens = 0.9
    assert t1.is_enabled() == True

def test_inhibitory_ge():
    (p1,t1,a) = setup_inhibitory(">=")
    assert repr(a) == "InhibitoryArc(>= 1)"
    p1.tokens = 1.1
    assert t1.is_enabled() == False
    p1.tokens = 1
    assert t1.is_enabled() == False
    p1.tokens = 0.9
    assert t1.is_enabled() == True

def test_inhibitory_lt():
    (p1,t1,a) = setup_inhibitory("<")
    assert repr(a) == "InhibitoryArc(< 1)"
    p1.tokens = 1.1
    assert t1.is_enabled() == True
    p1.tokens = 1
    assert t1.is_enabled() == True
    p1.tokens = 0.9
    assert t1.is_enabled() == False

def test_inhibitory_le():
    (p1,t1,a) = setup_inhibitory("<=")
    assert repr(a) == "InhibitoryArc(<= 1)"
    p1.tokens = 1.1
    assert t1.is_enabled() == True
    p1.tokens = 1
    assert t1.is_enabled() == False
    p1.tokens = 0.9
    assert t1.is_enabled() == False

def test_inhibitory_le_two():
    (p1,t1,a) = setup_inhibitory("<=")
    a.multiplicity = 2
    assert repr(a) == "InhibitoryArc(<= 2)"
    p1.tokens = 3
    assert t1.is_enabled() == True
    p1.tokens = 2
    assert t1.is_enabled() == False

def test_inhibitory_invalid():
    with pytest.raises(ValueError) as ex_info:
        InhibitoryArc(2, "not-equal")
    assert ex_info.match("`comp` must be a valid comparison")

def test_outgoing():
    p1 = Place("p1", tokens=1)
    t1 = Transition("t1").enable()
    a = Arc()
    t1.register_outgoing(p1, a)

    assert t1.outgoing_arcs[p1] is a

    