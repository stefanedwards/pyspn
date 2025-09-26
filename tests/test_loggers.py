import pytest
import tempfile
import pandas as pd
from pandas.testing import assert_frame_equal

from PySPN import Spn, Transition
from PySPN.loggers import MarkingLogger, EventLogLogger

class SpnStub(dict, Spn):
    current_time = 0
    def marking(self):
        return self

class TransitionStub(Transition):
    def __init__(self, id):
        self.id = str(id)

def test_MarkingLogger():
    ml = MarkingLogger()
    spn = SpnStub({'p1':1,'p2':2})

    ml.before_start(spn)
    assert_frame_equal(ml.get_marking(),
        pd.DataFrame({
            'timestamp': [ 0 ],
            'transition': [ pd.NA ],
            'p1': [ 1 ],
            'p2': [ 2 ]
        }))
    
    t1 = TransitionStub("t1")
    t2 = TransitionStub("t2")

    delta_t1 = 2.33
    spn.current_time += delta_t1
    spn['p2'] = 3
    ml.after_firing(spn, delta_t=delta_t1, transition=t1, tokens=None)

    assert_frame_equal(ml.get_marking(),
        pd.DataFrame({
            'timestamp': [ 0, delta_t1 ],
            'transition': [ pd.NA, 't1' ],
            'p1': [ 1, 1 ],
            'p2': [ 2, 3 ]
        }))
    
    delta_t2 = 1/2.0
    spn.current_time += delta_t2
    spn['p1'] = 0
    ml.after_firing(spn, delta_t=delta_t2, transition=t2, tokens=None)

    assert_frame_equal(ml.get_marking(),
        pd.DataFrame({
            'timestamp': [ 0, delta_t1, delta_t1+delta_t2 ],
            'transition': [ pd.NA, 't1', 't2' ],
            'p1': [ 1, 1, 0 ],
            'p2': [ 2, 3, 3 ]
        }))

def test_EventLogLogger_fn_as_str():
    spn = SpnStub({'p1':1,'p2':2})
    t1 = TransitionStub("t1")

    (fileobj,fn) = tempfile.mkstemp()
    logger = EventLogLogger(fn)
    logger.after_firing(spn, 0.0, t1, (1, []))
    logger.close()

    with open(fileobj, 'rt') as f:
        lines = f.readlines()

    assert lines[0] == "Time_Stamp,ID,Event\n"
    assert lines[1] == "0,1,t1\n"


    
