from __future__ import annotations
from typing import List, Dict
from types import NoneType

class Arc(object):
    """
    Basic Arc class.
    
    Forms basis for all arcs between places and transitions.
    """
    def __init__(self, multiplicity: int = 1):
        """
        Initializes basic Arc object.

        Args:
            multiplicity (int): Number of tokens at place to move / require.
        """
        self.multiplicity = multiplicity

    def enables_transition(self,
                           place: Place, 
                           transition: Transition,
                           spn: Spn | NoneType = None) -> bool: # type: ignore
        """
        Returns True if `place` has tokens required by `transition`.
        
        :param place A Place object representing the attached Place.
        :param transition The other end of the arc.
        :param spn The local SPN network, with all its states, tokens, etc.
        """
        return self.multiplicity <= place.token_count()
    
class InhibitoryArc(object):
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

    tokens: int | List = 0

    id: str
    label: str

    def __init__(self,
                 id: str,
                 label: str | NoneType = None,
                 tokens: int | List = 0):
        self.id = id
        self.label = label or id
        self.tokens = tokens
    
    def token_count(self):
        if isinstance(self.tokens, int):
            return self.tokens
        return len(self.tokens)
    
    def push_tokens(self, new_tokens: int | List) -> NoneType:
        if isinstance(self.tokens, int):
            if not isinstance(new_tokens, int):
                raise ValueError(f"Trying to push token-objects onto a count-type place, P({self.label}).")
            self.tokens += new_tokens
        
        else:
            if isinstance(new_tokens, int):
                raise ValueError(f"Trying to push token-counts onto an object container-type place, P({self.label}).")
            self.tokens.extend(new_tokens)

    
    def pop_tokens(self, n: int = 1) -> List | NoneType:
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
        
        if isinstance(self.tokens, int):
            self.tokens -= n
            return
        
        return [self.tokens.pop(0) for x in range(n)]


class Transition(object):
    """
    A transition object.

    This transition object is the most simple type.

    Other types:
    """

    incoming_arcs: Dict[Place, Arc]
    outgoing_arcs: Dict[Place, Arc]
    conditional_arcs: Dict[Place, Arc]

    _is_enabled: bool = True
    n_fired: int = 0
    weight: float
    
    def __init__(self, 
                 id: str, 
                 label: None | str = None,
                 weight: float = 1):
        self.id = id
        self.label = label or id
        self.weight = weight
        self.incoming_arcs = { }
        self.outgoing_arcs = { }
        self.conditional_arcs = { }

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

    def is_enabled(self, spn: Spn | NoneType = None): # type: ignore
        """
        Checks whether the transition, with all its incoming and conditional arcs,
        and own state, is enabled to fire.
        """
        if self._is_enabled == False:
            return False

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
            raise UserWarning(f"Replacing arc from P({place.id}) to T({self.id}).")
        self.incoming_arcs[place] = arc
        return self
    
    def register_outgoing(self, place: Place, arc: Arc | NoneType = None) -> Transition:
        if arc is None:
            arc = Arc()
        if place.id in (x.id for x in self.outgoing_arcs.keys()):
            raise UserWarning(f"Replacing arc from T({self.id}) to P({place.id}).")
        self.outgoing_arcs[place] = arc
        return self
    
    def register_conditional(self, place: Place, arc: Arc | NoneType = None) -> Transition:
        if arc is None:
            arc = InhibitoryArc()
        if place.id in (x.id for x in self.conditional_arcs.keys()):
            raise UserWarning(f"Replacing conditional arc from P({place.id}) to T({self.id}).")
        self.conditional_arcs[place] = arc
        return self
    
    def hazard(self, spn: Spn | NoneType = None) -> float:
        """
        Calculates the hazard of this transition firing, given the current state.
        """
        return self.weight
    
    def fire_transition(self, spn: Spn | NoneType = None) -> NoneType: # type: ignore
        """
        Forces a transition to fire, collecting tokens from incoming arcs and positioning 
        them along outgoing arcs.

        Note:
        Does not check if the transition is enabled. May result in invalid states if
        removing more tokens than a place holds.
        """
        ## Collect incoming tokens
        tokens_int = 0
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
            if isinstance(p.tokens, int):
                p.push_tokens(oarc.multiplicity)
            elif j > len(tokens_list):
                raise NotImplementedError(f"Generating token-objects is currently not implemented. T({self.id})")
            else:
                p.push_tokens(tokens_list[i:j])
            i = j
        
        self.n_fired += 1
        

            
        
        



