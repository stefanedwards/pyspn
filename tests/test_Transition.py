import pytest
import re
from PySPN import Arc, Transition, Place, InhibitoryArc, Spn

def test_source():
    p1 = Place("p1", tokens = 2)
    t1 = Transition("source")

    assert repr(t1) == "Transition(source)"
    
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
    assert repr(t1) == "Transition(sink)"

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

def test_enabling():
    p1 = Place("p1", tokens = 2)
    t1 = Transition("sink")
    t1.register_incoming(p1)

    assert t1.is_enabled(Spn())
    t1.enable()
    assert t1.is_enabled(Spn())
    t1.disable()
    assert t1.is_enabled(Spn()) == False
    t1.enable()
    assert t1.is_enabled(Spn())
    p1.tokens = 0
    t1.enable()
    assert t1.is_enabled(Spn()) == False

    t1.check_incoming = False
    assert t1.is_enabled(Spn())

def test_overwriting_incoming():
    p1 = Place("p1")
    t1 = Transition("t1")
    a1 = Arc(1)
    a2 = Arc(2)
    t1.register_incoming(p1, a1)
    assert len(t1.incoming_arcs) == 1
    with pytest.warns(UserWarning):
        t1.register_incoming(p1, a2)
    assert len(t1.incoming_arcs) == 1
    assert t1.incoming_arcs[p1] is a2

def test_overwriting_outgoing():
    p1 = Place("p1")
    t1 = Transition("t1")
    a1 = Arc(1)
    a2 = Arc(2)
    t1.register_outgoing(p1, a1)
    assert len(t1.outgoing_arcs) == 1
    with pytest.warns(UserWarning):
        t1.register_outgoing(p1, a2)
    assert len(t1.outgoing_arcs) == 1
    assert t1.outgoing_arcs[p1] is a2

def test_overwriting_conditional():
    p1 = Place("p1")
    t1 = Transition("t1")
    a1 = Arc(1)
    a2 = Arc(2)
    t1.register_incoming(p1) ## not a problem to have both
    t1.register_conditional(p1, a1)
    assert len(t1.conditional_arcs) == 1
    with pytest.warns(UserWarning):
        t1.register_conditional(p1, a2)
    assert len(t1.conditional_arcs) == 1
    assert t1.conditional_arcs[p1] is a2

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
    assert p2.tokens[0] is token # pyright: ignore[reportIndexIssue]
    assert t == (1, [ token ])

def test_move_tokens():
    p1 = Place("p1", tokens = 1 )
    p2 = Place("p2", tokens = 0 )
    t1 = Transition("t1")

    t1.register_incoming(p1)
    t1.register_outgoing(p2)
    t = t1.fire_transition()
    assert t1.n_fired == 1
    assert p1.token_count() == 0
    assert p2.token_count() == 1
    assert p2.tokens == 1
    assert t == (1, [ ])

# Test hazards and firing rate
def test_hazard_and_firing_rate_one():
    t = Transition("", weight=1.0, rate=1.0)
    assert t.hazard() == 1.0
    assert t.rate(spn=None) == 1.0

def test_hazard_and_firing_rate_halfish():
    t = Transition("", weight=.4, rate=2.0)
    assert t.hazard() == 0.8
    assert t.rate(spn=None) == 2.0

def test_hazard_and_firing_rate_triple():
    t = Transition("", weight=1.2, rate=0.8)
    assert t.hazard() == 0.96
    assert t.rate(spn=None) == 0.8

def test_hazard_and_firing_instantaneous():
    t = Transition("", weight=1.0, rate=float("inf"))
    assert t.hazard() == float("inf")
    assert t.rate(spn=None) == float("inf")

# Test settings guard wrapper function ---===================================---
def call_guard_function(t):
    return t._guard_function(spn='SPN',t='T')

def test_guard_function_none():
    t = Transition('')
    def xx(t):
        return t
    t.set_guard_function(xx)
    assert call_guard_function(t) == 'T'
    t.set_guard_function(None)
    assert call_guard_function(t)

def test_guard_function_empty():
    t = Transition('')
    s = "Hello, friend"
    def xx():
        return s
    t.set_guard_function(xx) # pyright: ignore[reportArgumentType]
    assert call_guard_function(t) == "Hello, friend"
    s = "new global value"
    assert call_guard_function(t) == s

def test_guard_function_both():
    t = Transition('')
    def xx(t,spn): # pyright: ignore[reportRedeclaration]
        return (spn,t)
    t.set_guard_function(xx) # pyright: ignore[reportArgumentType]
    assert call_guard_function(t) == ('SPN','T')
    ## Redefining method also works
    def xx(spn,t):
        return (spn,t,"NEW!")
    t.set_guard_function(xx) # pyright: ignore[reportArgumentType]
    assert call_guard_function(t) == ('SPN','T',"NEW!")

def test_guard_function_t():
    t = Transition('')
    def xx(t):
        return ("A", t)
    t.set_guard_function(xx) # pyright: ignore[reportArgumentType]
    assert call_guard_function(t) == ('A','T')

def test_guard_function_spn():
    t = Transition('')
    def xx(spn):
        return ("A", spn)
    t.set_guard_function(xx) # pyright: ignore[reportArgumentType]
    assert call_guard_function(t) == ('A','SPN')

def test_guard_function_superfluous():
    t = Transition('')
    def xx(t, woops):
        return ("A", t)
    t.set_guard_function(xx) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        call_guard_function(t)
    
    
## Transition places -----------------------------------------------------------

def test_place_iteration():
    p1 = Place("p1")
    p2 = Place("p2")
    p3 = Place("p3")
    
    t = Transition("t")
    t.register_incoming(p1)
    t.register_incoming(p2)
    t.register_outgoing(p2)
    t.register_conditional(p3)
    t.register_conditional(p1)
    t.register_outgoing(p3)

    places = [p.id for p in t.places()]
    places.sort()
    assert places == ['p1','p2','p3']

