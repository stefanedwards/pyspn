import pytest
import re
import numpy as np
from PySPN import Spn,UniformTransition


class SpnStub(dict, Spn):
    current_time = 0

def test_uniform_transition():
    t = UniformTransition("",low=0,high=1)
    f = t.firing_delay(rng=np.random.default_rng(), spn=SpnStub())
    assert f >= 0 and f < 1


