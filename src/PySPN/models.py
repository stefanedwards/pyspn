from __future__ import annotations
from . import Spn, Place, Transition, InhibitoryArc


def OneServer() -> Spn:
    spn = Spn()
    p1 = Place("Queue")
    p2 = Place("Server")
    t1 = Transition("Arrive", firing_rate=1.0)
    t2 = Transition("Approach", firing_rate=float('inf'))
    t3 = Transition("Service", firing_rate = 1.0/1.1)
    spn.add(t1,p1,t2,p2,t3)
    spn.add(p2,InhibitoryArc(),t2)

    return spn
