import pytest
import re
import numpy as np
from PySPN import Spn,ExponentialTransition,Transition,InhibitoryArc,Place

def test_one_server():
    spn = Spn()
    p1 = Place("q","Queue")
    p2 = Place("s","Server")
    t1 = ExponentialTransition("t1",scale=1.0/1.0,label="Arrive")
    t2 = Transition("t2", label="Approach", firing_rate=float('inf'))
    t3 = ExponentialTransition("t3",scale=1.0/1.1,label="Service")
    spn.add(t1,p1,t2,p2,t3)
    spn.add(p2,InhibitoryArc(),t2)

    (t,M) = spn.simulate(duration=100)
    assert 't2' in t
    assert spn.current_time > 100


