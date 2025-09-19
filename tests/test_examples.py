import pytest
import re
import numpy as np
from PySPN import Spn,ExponentialTransition,Transition,InhibitoryArc,Place,Gillespies
from PySPN.models import OneServer


def test_one_server():
    spn = OneServer()
    
    s = Gillespies()
    s.simulate(spn, duration=100)

    assert spn.transitions["Arrive"].n_fired > 0
    assert spn.transitions["Approach"].n_fired > 0
    assert spn.transitions["Service"].n_fired > 0
    assert spn.current_time >= 100


