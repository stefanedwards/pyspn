import pytest
import re
from PySPN import Arc, Transition, Place, InhibitoryArc, Spn

def test_source():
    p1 = Place("p1", tokens = 2)
    t1 = Transition("source")
    
    t1.register_outgoing(p1)
    t = t1.fire_transition()
    assert t1.n_fired == 1
    assert p1.tokens == 3
    assert p1.token_count() == 3
    assert t == (1, list())

    t = t1.fire_transition()
    assert t1.n_fired == 2
    assert p1.tokens == 4
    assert p1.token_count() == 4
    assert t == (1, list())

def test_sink():
    p1 = Place("p1", tokens = 2)
    t1 = Transition("sink")

    t1.register_incoming(p1)
    t = t1.fire_transition()
    assert t1.n_fired == 1
    assert p1.tokens == 1
    assert p1.token_count() == 1
    assert t == (1, list())

    t = t1.fire_transition()
    assert t1.n_fired == 2
    assert p1.tokens == 0
    assert p1.token_count() == 0
    assert t == (1, list())

    assert not t1.is_enabled()
    with pytest.raises(ValueError) as ex_info:
        t1.fire_transition()
    assert ex_info.match(re.escape("Requested more tokens from P(p1) than currently holding (0)."))

def test_move_token_object():
    class myToken(object):
        pass
    token = myToken()
    p1 = Place("p1", tokens = [ token ] )
    p2 = Place("p2", tokens = [ ] )
    t1 = Transition("t1")

    t1.register_incoming(p1)
    t1.register_outgoing(p2)
    t = t1.fire_transition()
    assert t1.n_fired == 1
    assert p1.token_count() == 0
    assert p2.token_count() == 1
    assert p2.tokens[0] is token
    assert t == (1, [ token ])

# Test hazards and firing rate
def test_hazard_and_firing_rate_one():
    t = Transition("", weight=1.0, firing_rate=1.0)
    assert t.hazard() == 1.0
    assert t.firing_rate(h=0,rng=None,spn=None) == 1.0

def test_hazard_and_firing_rate_halfish():
    t = Transition("", weight=.4, firing_rate=2.0)
    assert t.hazard() == 0.8
    assert t.firing_rate(h=0,rng=None,spn=None) == 0.5

def test_hazard_and_firing_rate_triple():
    t = Transition("", weight=1.2, firing_rate=0.8)
    assert t.hazard() == 0.96
    assert t.firing_rate(h=0,rng=None,spn=None) == 1.25

def test_hazard_and_firing_instantaneous():
    t = Transition("", weight=1.0, firing_rate=float("inf"))
    assert t.hazard() == float("inf")
    assert t.firing_rate(h=0,rng=None,spn=None) == 0.0



# Test settings guard wrapper function ---===================================---
def call_guard_function(t):
    return t._guard_function(spn='SPN',t='T')

def test_gf_none():
    t = Transition('')
    def xx(t):
        return t
    t.set_guard_function(xx)
    assert call_guard_function(t) == 'T'
    t.set_guard_function(None)
    assert call_guard_function(t)

def test_gf_empty():
    t = Transition('')
    s = "Hello, friend"
    def xx():
        return s
    t.set_guard_function(xx)
    assert call_guard_function(t) == "Hello, friend"
    s = "new global value"
    assert call_guard_function(t) == s

def test_gf_both():
    t = Transition('')
    def xx(t,spn):
        return (spn,t)
    t.set_guard_function(xx)
    assert call_guard_function(t) == ('SPN','T')
    ## Redefining method also works
    def xx(spn,t):
        return (spn,t,"NEW!")
    t.set_guard_function(xx)
    assert call_guard_function(t) == ('SPN','T',"NEW!")

def test_gf_t():
    t = Transition('')
    def xx(t):
        return ("A", t)
    t.set_guard_function(xx)
    assert call_guard_function(t) == ('A','T')

def test_gf_spn():
    t = Transition('')
    def xx(spn):
        return ("A", spn)
    t.set_guard_function(xx)
    assert call_guard_function(t) == ('A','SPN')

def test_gf_superfluous():
    t = Transition('')
    def xx(t, woops):
        return ("A", t)
    t.set_guard_function(xx)
    with pytest.raises(TypeError):
        call_guard_function(t)
    
    
