from __future__ import annotations
from collections.abc import Callable
import inspect
from typing import List, Dict, Tuple, Any, Iterator
from types import NoneType
import warnings
import numpy as np

def is_number(x) -> bool:
    return isinstance(x, int) or isinstance(x, float)

class Token(object):
    """
    Base class for tokens
    """
    def __init__(self, id):
        self.id = id
    def __repr__(self):
        return f"{type(self).__name__}({self.id})"

class Arc(object):
    """
    Basic Arc class.
    
    Forms basis for all arcs between places and transitions.
    """
    def __init__(self, multiplicity: int | float = 1):
        """
        Initializes basic Arc object.

        Args:
            multiplicity (Number): Number of tokens at place to move / require.
        """
        self.multiplicity = multiplicity
    
    def __repr__(self):
        return f"{type(self).__name__}({self.multiplicity})"

    def enables_transition(self,
                           place: Place, 
                           transition: Transition,
                           spn: Spn | NoneType = None) -> bool: # type: ignore
        """
        Returns True if `place` has tokens required by `transition`.
        
        Args:
            place A Place object representing the attached Place.
            transition The other end of the arc.
            spn The local SPN network, with all its states, tokens, etc.
        """
        return self.multiplicity <= place.token_count()
    
class InhibitoryArc(Arc):
    """
    Simple inhibitory arc.
    """
    def __init__(self, multiplicity: int = 1, comp: str = ">="):
        """
        :
        :param comp Comparison operator for `n` op <tokens in place>;
            - `>=` (default) will inhibit if there are n or more tokens
            - `>` will inhibit if there are more than n tokens
            - `<=` will inhibit if there are n or less tokens
            - `<` will inhibit if there are less than n tokens
            - `==`/`=` will inhibit if there is exactly n tokens
        """
        self.multiplicity = multiplicity
        if comp not in (">","<","=","==", "<=", ">="):
            raise ValueError("`comp` must be a valid comparison")
        self.comp = comp

    def __repr__(self):
        return f"{type(self).__name__}({self.comp} {self.multiplicity})"

    def enables_transition(self,
                           place: Place, 
                           transition: Transition,
                           spn: Spn | NoneType = None) -> bool: # type: ignore
        """
        Returns True if `place` has tokens required by `n`, depending
        on `comp`..
        
        :param n Number of tokens in attached Place.
        :param place A Place object representing the attached Place.
        :param transition The other end of the arc.
        :param spn The local SPN network, with all its states, tokens, etc.
        """
        n = place.token_count()
        if (self.comp == "=" or self.comp == "==") and n == self.multiplicity:
            return False
        elif self.comp == ">=" and n >= self.multiplicity:
            return False
        elif self.comp == ">" and n > self.multiplicity:
            return False
        elif self.comp == "<" and n < self.multiplicity:
            return False
        elif self.comp == "<=" and n <= self.multiplicity:
            return False

        return True

class Place(object):
    """A Place-node object."""

    tokens: int | float | List = 0

    id: str
    label: str

    def __init__(self,
                 id: str,
                 label: str | NoneType = None,
                 tokens: int | float | List = 0):
        self.id = id
        self.label = label or id
        self.tokens = tokens

    def __repr__(self):
        if self.label == self.id:
            return f"{type(self).__name__}({self.id})"
        return f"{type(self).__name__}({self.id}: {self.label})"
    
    def __str__(self):
        return f"Place {self.id}, #tokens: {self.tokens}"
    
    def token_count(self) -> int | float:
        if is_number(self.tokens):
            return self.tokens  # pyright: ignore[reportReturnType]
        return len(self.tokens) # pyright: ignore[reportArgumentType]
    
    def push_tokens(self, new_tokens: int | float | List) -> NoneType:
        if is_number(self.tokens):
            if not is_number(new_tokens):
                raise TypeError(f"Trying to push token-objects onto a count-type place, P({self.label}).")
            self.tokens += new_tokens # pyright: ignore[reportOperatorIssue]
        
        else:
            if is_number(new_tokens):
                raise TypeError(f"Trying to push token-counts onto an object container-type place, P({self.label}).")
            self.tokens.extend(new_tokens) # pyright: ignore[reportArgumentType, reportAttributeAccessIssue]

    
    def pop_tokens(self, n: int | float = 1) -> List | NoneType:
        """
        Pop tokens from the place.

        If tokens are objects, they are popped in a FIFO manner.

        Args:
            n (int): Number of tokens to remove.
               Negative values raises `ValueError`.
               `0` is noop.
        """
        if n == 0:
            return
        elif n < 0:
            raise ValueError("`n` should not be negative.")
        elif n > self.token_count():
            #TODO: What to do, if we attempt to pop more tokens than at place?
            raise ValueError(f"Requested more tokens from P({self.id}) than currently holding ({self.token_count()}).")
        
        if is_number(self.tokens):
            self.tokens -= n # pyright: ignore[reportOperatorIssue]
            return
        
        return [self.tokens.pop(0) for x in range(int(n))] # pyright: ignore[reportAttributeAccessIssue]


class Transition(object):
    """
    A transition object.

    This transition object is the most simple type.

    Other types:
    """

    incoming_arcs: Dict[Place, Arc]
    outgoing_arcs: Dict[Place, Arc]
    conditional_arcs: Dict[Place, Arc]

    n_fired: int = 0
    weight: float
    check_incoming: bool

    _is_enabled: bool = True
    _guard_function: Callable[[Transition, Spn], bool] = lambda t, spn: True # type: ignore
    _rate: float 
    
    def __init__(self, 
                 id: str, 
                 label: None | str = None,
                 weight: float = 1.0,
                 rate: float = 1.0,
                 check_incoming: bool = True):
        """
        Initializes a base Transition object.

        The base Transition class is by itself a non-stochastic Transition with
        a constant size firing rate (= size of time step).

        Args:
            id (str): The transition's id.
            label (str): An alternate label for displaying; defaults to `id`.
            weight (float): A proportional weight for increasing the chance
                of the transition's firing.
            rate (float): The rate of firing. Stepsize is `1/firing_rate`.
                For instantaneous firing, set to `float('inf')`.
            check_incoming (bool): When True (default), checks that all incoming
                places has tokens required for this transition.
        """
        self.id = str(id)
        self.label = str(label) if label else self.id        
        self.weight = float(weight)
        self._rate = float(rate)
        self.check_incoming = bool(check_incoming)

        self.incoming_arcs = { }
        self.outgoing_arcs = { }
        self.conditional_arcs = { }
    
    def hazard(self, spn: Spn | NoneType = None) -> float: # type: ignore
        """
        Calculates the hazard of this transition firing, given the current state.
        """
        return self.weight * self._rate
        
    def rate(self, spn: Spn | NoneType = None) -> float: # type: ignore
        """
        The expected firing rate of the transition, given the current network.
        """
        return self._rate
    
    def __repr__(self):
        return f"{type(self).__name__}({self.label})"
    
    def node_label(self):
        if self.weight == 1.0:
            return self.label
        return self.label + "\n" + str(self.weight)

    def enable(self) -> Transition:
        """
        Enables the transition to fire.
        Whether the transition is able to fire still depends on incoming
        and conditional arcs in the net's current state.
        """
        self._is_enabled = True
        return self

    def disable(self) -> Transition:
        """
        Prevents the transition from firing, regardless of the net's current state.
        """
        self._is_enabled = False
        return self
    
    def set_guard_function(self, fn: Callable[..., bool] | NoneType = None):
        """
        Sets an optional guard function for the transition.

        Args:
            fn: Either `None` to remove a guard function, or a callabe function.
                The function may accepts the following arguments:
                - `spn`: The local SPN object
                - `t`: The transition itself. Places and arcs are accessible
                    via this object.
                
                The guard function's return value must evaluate to True to enable
                the transition.
        """
        if fn is None:
            self._guard_function = lambda t,spn: True
            return
        
        # build wrapper around passed function that accepts all arguments
        parameters = list(inspect.signature(fn).parameters.keys())
        if len(parameters) == 0:
            self._guard_function = lambda t,spn: fn()
        elif 'spn' in parameters and 't' in parameters:
            self._guard_function = lambda t,spn: fn(spn = spn, t = t)
        elif 't' in parameters:
            self._guard_function = lambda t,spn: fn(t = t)
        elif 'spn' in parameters:
            self._guard_function = lambda t,spn: fn(spn = spn)


    def is_enabled(self, spn: Spn | NoneType = None): # type: ignore
        """
        Checks whether the transition, with all its incoming and conditional arcs,
        and own state, is enabled to fire.
        """
        if self._is_enabled == False:
            return False
        
        if not self._guard_function(spn): # pyright: ignore[reportCallIssue]
            return False

        if self.check_incoming:
            for p,a in self.incoming_arcs.items():
                if a.enables_transition(place=p, transition=self, spn=spn) == False:
                    return False
        for p,a in self.conditional_arcs.items():
            if a.enables_transition(place=p, transition=self, spn=spn) == False:
                return False
        return True
    
    def register_incoming(self, place: Place, arc: Arc | NoneType = None) -> Transition:
        if arc is None:
            arc = Arc()
        if isinstance(arc, InhibitoryArc):
            self.register_conditional(place = place, arc = arc)
            return self
        if place in self.incoming_arcs.keys():
            warnings.warn(f"Replacing arc from P({place.id}) to T({self.id}).")
        self.incoming_arcs[place] = arc
        return self
    
    def register_outgoing(self, place: Place, arc: Arc | NoneType = None) -> Transition:
        if arc is None:
            arc = Arc()
        if place.id in (x.id for x in self.outgoing_arcs.keys()):
            warnings.warn(f"Replacing arc from T({self.id}) to P({place.id}).")
        self.outgoing_arcs[place] = arc
        return self
    
    def register_conditional(self, place: Place, arc: Arc | NoneType = None) -> Transition:
        if arc is None:
            arc = InhibitoryArc()
        if place.id in (x.id for x in self.conditional_arcs.keys()):
            warnings.warn(f"Replacing conditional arc from P({place.id}) to T({self.id}).")
        self.conditional_arcs[place] = arc
        return self
    

    def fire_transition(self, spn: Spn | NoneType = None) -> Tuple[int | float, List]: # type: ignore
        """
        Forces a transition to fire, collecting tokens from incoming arcs and positioning 
        them along outgoing arcs.

        Note:
        Does not check if the transition is enabled. May result in invalid states if
        removing more tokens than a place holds.

        Returns:
            tuple counting the total number of tokens passed through, and a 
              list of token-objects.
        """
        ## Collect incoming tokens
        tokens_int: int | float = 0
        tokens_list = [ ]

        for p,iarc in self.incoming_arcs.items():
            p_tokens = p.pop_tokens(iarc.multiplicity)
            if p_tokens is None:
                tokens_int += iarc.multiplicity
            else:
                tokens_list.extend(p_tokens)
        
        # Distribute said tokens
        i = 0
        for p,oarc in self.outgoing_arcs.items():
            j = i + oarc.multiplicity
            if is_number(p.tokens):
                p.push_tokens(oarc.multiplicity)
            elif j > len(tokens_list):
                raise NotImplementedError(f"Generating token-objects is currently not implemented. T({self.id})")
            else:
                p.push_tokens(tokens_list[i:j])
            i = j
        
        self.n_fired += 1

        return (max(tokens_int, i), tokens_list)
    
    def places(self) -> Iterator[Place]:
        jaob = 43
        collection = _PlaceCollection(
            {p.id:p for p in self.incoming_arcs},
            {p.id:p for p in self.outgoing_arcs},
            {p.id:p for p in self.conditional_arcs})
        for kv in collection:
            yield kv[1]
        
class _PlaceCollection(object):
    """
    Private class used by Transaction to allow us to iterate over the union
    set of Places in incoming, outgoing and conditional.
    """
    def __init__(self, incoming, outgoing, condition):
        self.incoming: Dict[str, Place] = incoming
        self.outgoing: Dict[str, Place] = outgoing
        self.condition: Dict[str, Place] = condition
    
    def keys(self):
        inc = set(self.incoming.keys())
        out = set(self.outgoing.keys())
        con = set(self.condition.keys())

        for k in inc:
            yield k
        for k in out.difference(inc):
            yield k
        for k in con.difference(out).difference(inc):
            yield k

    def __iter__(self):
        inc = set(self.incoming.keys())
        out = set(self.outgoing.keys())
        con = set(self.condition.keys())

        for k in inc:
            yield (k,self.incoming[k])
        for k in out.difference(inc):
            yield (k,self.outgoing[k])
        for k in con.difference(out).difference(inc):
            yield (k,self.condition[k])
    
            
        
    