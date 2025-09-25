from __future__ import annotations
from . import Spn, Place, Transition, InhibitoryArc, ExponentialTransition




def OneServer() -> Spn:
    spn = Spn()
    p1 = Place("Queue")
    p2 = Place("Server")
    t1 = ExponentialTransition("Arrive", 1)
    t2 = Transition("Approach", rate=float('inf'))
    t3 = ExponentialTransition("Service", 1.0/1.1)
    spn.add(t1,p1,t2,p2,t3)
    spn.add(p2,InhibitoryArc(),t2)

    return spn



def LotkaVolterra() -> Spn:
    """
    
    """
    spn = Spn()
    Y1 = Place("Y1", tokens=1.0)
    Y2 = Place("Y2")
    k1 = Transition("k1")
    k2 = Transition("k2")
    k3 = Transition("k3")
    k1.hazard = lambda self,spn: 1*spn.places["Y1"].token_count()
    k2.hazard = lambda self,spn: 0.1*spn.places["Y1"].token_count()*spn.places["Y2"].token_count()
    k3.hazard = lambda self,spn: 0.1*spn.places["Y2"].token_count()

    spn.add(Y1,k1,2,Y1)
    spn.add(Y1,k2,2,Y2,k2)
    spn.add(Y2,k3)

    return spn




