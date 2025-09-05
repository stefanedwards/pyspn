import pytest
import re
from PySPN import Arc, Transition, Place, InhibitoryArc, Spn

def test_add_bads():
    spn = Spn()
    spn.add()  # Does nothing

    with pytest.raises(ValueError) as ex_info:
        spn.add(9)
    assert ex_info.match(re.escape("Cannot add <class 'int'>-type object to Petri net."))


def test_add_place():
    spn = Spn()
    p = Place("1")
    spn.add(p)

    assert spn.places["1"] is p

def test_add_transition():
    spn = Spn()
    t = Transition("1")
    spn.add(t)

    assert spn.transitions["1"] is t

def test_add_multiple_transitions():
    spn = Spn()
    t = Transition("1")
    spn.add(t)

    assert spn.transitions["1"] is t
    t = Transition("1")
    spn.add(t)
    assert spn.transitions["1"] is t
    spn.add(Transition("2"))
    assert list(spn.transitions.keys()) == ["1","2"]

def test_add_transaction_arc_transaction():
    spn = Spn()
    t1 = Transition("t1")
    t2 = Transition("t2")
    with pytest.raises(ValueError):
        spn.add(t1, 1, t2)

def test_add_transaction_arc_transaction():
    spn = Spn()
    t1 = Transition("t1")
    t2 = Transition("t2")
    with pytest.raises(ValueError) as ex_info:
        spn.add(t1, 1, t2)
    assert ex_info.match(re.escape("Attempting to add a transition-arc-transition pathway: T(t1) -- T(t2)"))


def test_add_place_transition_place():
    spn = Spn()
    t = Transition("p1")
    p1 = Place("p1")
    p2 = Place("p2")

    spn.add(p1, t, p2)

    assert list(t.incoming_arcs.keys())[0] is p1
    assert list(t.outgoing_arcs.keys())[0] is p2

def test_add_place_int_transition():
    spn = Spn()
    t = Transition("p1")
    p1 = Place("p1")

    spn.add(p1, 3, t)

    arcset = list(t.incoming_arcs.items())[0]
    arc = arcset[1]
    assert arcset[0] is p1
    assert isinstance(arc, Arc)
    assert arc.multiplicity == 3

def test_add_place_arc_place():
    spn = Spn()
    p1 = Place("p76")
    p2 = Place("p32")
    with pytest.raises(ValueError) as ex_info:
        spn.add(p1, 1, p2)
    assert ex_info.match(re.escape("Attempting to add a place-arc-place pathway: P(p76) -- P(p32)"))


def test_add_transition_place_transition():
    spn = Spn()
    t1 = Transition("t1")
    t2 = Transition("t2")
    p1 = Place("p1")
    p2 = Place("p2")

    spn.add(t1, p1, t2)

    assert list(t1.outgoing_arcs.keys())[0] is p1
    assert list(t2.incoming_arcs.keys())[0] is p1

## Sets ----------------------------------------
def test_add_set():
    spn = Spn()
    s = (Place("p1"), Place("p2"))
    spn.add(s)

    assert sorted(list(spn.places.values()), key=lambda x: x.id) == list(s)

def test_add_place_right_join():
    spn = Spn()
    t1 = Transition("t1")
    t2 = Transition("t2")
    p1 = Place("p1")

    spn.add(p1, (t1, t2))

    assert t1.incoming_arcs[p1] is not None
    assert t2.incoming_arcs[p1] is not None

def test_add_transition_right_join():
    spn = Spn()
    t1 = Transition("t1")
    p1 = Place("p1")
    p2 = Place("p2")

    spn.add(t1, (p1, p2))
    
    assert t1.outgoing_arcs[p1] is not None
    assert t1.outgoing_arcs[p2] is not None

def test_add_place_left_join():
    spn = Spn()
    t1 = Transition("t1")
    t2 = Transition("t2")
    p1 = Place("p1")

    spn.add((t1, t2), p1)

    assert t1.outgoing_arcs[p1] is not None
    assert t2.outgoing_arcs[p1] is not None

def test_add_transition_left_join():
    spn = Spn()
    t1 = Transition("t1")
    p1 = Place("p1")
    p2 = Place("p2")

    spn.add((p1, p2), t1)

    assert t1.incoming_arcs[p1] is not None
    assert t1.incoming_arcs[p2] is not None