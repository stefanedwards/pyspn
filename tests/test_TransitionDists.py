import pytest
import re
import numpy as np
from PySPN import UniformTransition


def test_uniform_transition():
    t = UniformTransition("",low=0,high=1)
    f = t.firing_rate(1, rng=np.random.default_rng(),spn=None)
    assert f >= 0 and f < 1


