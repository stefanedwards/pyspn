import pandas as pd
import pytest
import re
from PySPN import Arc, Transition, Place, InhibitoryArc, Spn, ExponentialTransition

def test_Spn_simple_1():
    spn = Spn()
    p1 = Place("p1")
    spn.add(p1, Transition("t1"), Place("p2"), Transition("t2"))
    spn.transitions["t2"].register_outgoing(p1)
    
    with pytest.warns(UserWarning):
        result = spn.simulate(5)
    assert spn.current_time == 0
    assert type(result[0]) == list
    assert len(result[0]) == 0
    assert type(result[1]) is pd.DataFrame
    M = result[1]
    assert list(M.columns) == ["timestamp","p1","p2"]
    assert M.values.flatten().tolist() == [0,0,0]
    
    p1.tokens = 1
    result = spn.simulate(5)
    assert p1.token_count() == 0
    assert spn.places["p2"].token_count() == 1
    assert spn.transitions["t1"].n_fired == 3
    assert spn.transitions["t2"].n_fired == 2
    assert spn.current_time == 5
    assert type(result[0]) == list
    assert len(result[0]) == 5
    assert type(result[1]) is pd.DataFrame
    M = result[1]
    assert list(M.columns) == ["timestamp","p1","p2"]
    print(M)
    assert M.iloc[:,0].tolist() == [0,1,2,3,4,5]
    assert M.iloc[:,1].tolist() == [1,0,1,0,1,0]
    assert M.iloc[:,2].tolist() == [0,1,0,1,0,1]

    assert spn.markings.iloc[:,0].tolist() == [0,0,1,2,3,4,5]
    assert spn.markings.iloc[:,1].tolist() == [0,1,0,1,0,1,0]
    assert spn.markings.iloc[:,2].tolist() == [0,0,1,0,1,0,1]

def test_Spn_w_exponential():
    spn = Spn()
    p1 = Place("q","Queue")
    p2 = Place("s","Server")
    t1 = ExponentialTransition("t1",scale=1.0/1.0,label="Arrive")
    t2 = Transition("t2",label="Approach")
    t3 = ExponentialTransition("t3",scale=1.0/1.1,label="Service")
    spn.add(t1,p1,t2,p2,t3)
    spn.add(p2,InhibitoryArc(),t2)
    spn.simulate(5)