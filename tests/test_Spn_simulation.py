import pytest
import re
from PySPN import Arc, Transition, Place, InhibitoryArc, Spn

def test_Spn_simple_1():
    spn = Spn()
    p1 = Place("p1")
    spn.add(p1, Transition("t1"), Place("p2"), Transition("t2"))
    spn.transitions["t2"].register_outgoing(p1)
    
    with pytest.warns(UserWarning):
        spn.simulate(5)
    assert spn.current_time == 0
    p1.tokens = 1
    spn.simulate(5)
    assert p1.token_count() == 0
    assert spn.places["p2"].token_count() == 1
    assert spn.transitions["t1"].n_fired == 3
    assert spn.transitions["t2"].n_fired == 2
    assert spn.current_time == 5
