import pytest
import re

from PySPN.models import OneServer
from PySPN.visualisation import *


def test_OneServer():
    spn = OneServer()
    g = SpnDigraph(spn)

    assert "Arrive -> Queue" in g.source
    assert "Approach -> Server" in g.source
    assert "Server -> Approach" in g.source
    assert "Server -> Service" in g.source

    # Tests that conditional/inhibitory arcs are drawn with an odot arrowhead.    
    assert re.search(r"^\s*Server -> Approach \[[-\]]*arrowhead=odot", g.source, re.MULTILINE)
