from PySPN import models
from PySPN.simulators import Gillespies
from PySPN.loggers import MarkingLogger

def test_Gillespie():
    spn = models.OneServer()
    logger = MarkingLogger()
    
    g = Gillespies(logger)
    g.simulate(spn, 30)

    M = logger.get_marking()
    assert len(M) > 2
    assert any(M["Queue"] > 0)
    assert all(M["Server"] <= 1)
    assert all(M["Server"] >= 0)
    assert all(M["timestamp"].diff()[1:] >= 0)


