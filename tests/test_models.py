import pytest

from PySPN import Spn, Transition
from PySPN.loggers import MarkingLogger, EventLogLogger
from PySPN.models import *

def test_LV():
    spn = LotkaVolterra()
    assert True
