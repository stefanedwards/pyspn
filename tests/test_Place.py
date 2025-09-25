import pytest
from PySPN import Arc, Token, Transition, Place, InhibitoryArc

def test_place():
    p = Place("p1")
    assert repr(p) == "Place(p1)"
    assert p.label == p.id

    p.label = "Place 1"
    assert repr(p) == "Place(p1: Place 1)"


def test_integerish_tokens():
    p = Place("p1", tokens=2)
    assert p.token_count() == 2
    p = Place("p1", tokens=2.0)
    assert p.token_count() == 2.0

    with pytest.raises(TypeError):
        p.push_tokens(Token(2))
    p.push_tokens(2)
    assert p.token_count() == 4.0

    assert p.pop_tokens(0) is None
    with pytest.raises(ValueError) as ex_inf:
        p.pop_tokens(-1)
    assert ex_inf.match("`n` should not be negative")
    with pytest.raises(ValueError) as ex_inf:
        p.pop_tokens(p.token_count() + 1)
    assert ex_inf.match("Requested more tokens from P")
    assert p.pop_tokens(1) is None


def test_token():
    p = Place("p1", tokens=[Token(1)])
    assert p.token_count() == 1

    with pytest.raises(TypeError):
        p.push_tokens(2)
    with pytest.raises(TypeError):
        p.push_tokens(Token(2)) # pyright: ignore[reportArgumentType]
    p.push_tokens([Token(3)]) ## Must be a list
    assert p.token_count() == 2

    res = p.pop_tokens(2)
    assert isinstance(res, list)
    assert len(res) == 2
    assert repr(res[0]) == "Token(1)"
    assert repr(res[1]) == "Token(3)"





