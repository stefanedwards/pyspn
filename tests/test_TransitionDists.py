import pytest
import re
import numpy as np
from PySPN import UniformTransition


def test_uniform_transition():
    t = UniformTransition("",low=0,high=1)
    t.firing_rate(  1, np.random.default_rng())

