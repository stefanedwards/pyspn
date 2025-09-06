from __future__ import annotations
from typing import List, Dict, Generator
from types import NoneType
from datetime import datetime, time, timedelta
import numpy as np
import warnings
from PySPN import Arc,InhibitoryArc,Transition,Place

class Spn(object):
    """A SPN model object"""
    
    places: Dict[str, Place]
    transitions: Dict[str, Transition]

    _rng = np.random.default_rng()

    def __init__(self, start_time : int | float = 0):
        self.places = { }
        self.transitions = { }
        self.current_time = start_time

    def add(self, *args) -> Spn:
        """Adds places or transitions to the network.
        
        Arcs are added left-to-right; a transition listed after a place is 
        added as an out-going arc from the place. A place listed after a 
        place is added as an in-going arc from transition to place.
        """
        if len(args) == 0:
            return self
        elif len(args) == 1:
            if isinstance(args[0], tuple):
                self.add(*args[0])
            elif isinstance(args[0], Place):
                p: Place = args[0]
                self.places[p.id] = p
            elif isinstance(args[0], Transition):
                t: Transition = args[0]
                self.transitions[t.id] = t
            else:
                raise ValueError(f"Cannot add {type(args[0])}-type object to Petri net.")
            return self
            
        for i in range(len(args)-1):
            if not (isinstance(args[i], Place) or isinstance(args[i], Transition) 
                    or isinstance(args[i], tuple)):
                continue
            if (isinstance(args[i], Place) and isinstance(args[i+1], Place)) \
                or (isinstance(args[i], Transition) and isinstance(args[i+1], Transition)):
                self.add(args[i]).add(args[i+1])
                
            elif isinstance(args[i], Place):
                p: Place = args[i]
                t: Transition
                a: Arc = Arc()
                ## scan ahead
                for j in (1,2):
                    if len(args) == (i + j):
                        break
                    if isinstance(args[i+j], Transition):
                        t: Transition = args[i+j]
                        t.register_incoming(p, a)
                        self.add(p).add(t)
                        break
                    if isinstance(args[i+j], Place):
                        p2: Place = args[i+j]
                        raise ValueError(f"Attempting to add a place-arc-place pathway: P({p.id}) -- P({p2.id})")
                    if isinstance(args[i+j], int):
                        a = Arc(int(args[i+j]))
                        continue
                    if isinstance(args[i+j], Arc):
                        a = args[i+j]
                        continue
                    if isinstance(args[i+j], tuple):
                        for nested_arg in args[i+j]:
                            self.add(p, a, nested_arg)
                        continue
            elif isinstance(args[i], Transition):
                p: Place
                t: Transition = args[i]
                a: Arc = Arc()
                ## scan ahead
                for j in (1,2):
                    if len(args) == (i + j):
                        break
                    if isinstance(args[i+j], Place):
                        p: Place = args[i+j]
                        t.register_outgoing(p, a)
                        self.add(p).add(t)
                        break
                    if isinstance(args[i+j], Transition):
                        t2: Transition = args[i+j]
                        raise ValueError(f"Attempting to add a transition-arc-transition pathway: T({t.id}) -- T({t2.id})")
                    if isinstance(args[i+j], int):
                        a = Arc(int(args[i+j]))
                        continue
                    if isinstance(args[i+j], Arc):
                        a = args[i+j]
                        continue
                    if isinstance(args[i+j], tuple):
                        for nested_arg in args[i+j]:
                            self.add(t, a, nested_arg)
                        continue
            elif isinstance(args[i], tuple):
                for nested_arg in args[i]:
                    try:
                        self.add(nested_arg, args[i+1], args[i+2])
                    except IndexError:
                        self.add(nested_arg, args[i+1])

    def simulate(self, duration : float | int):
        starting_time = self.current_time
        while self.current_time < (starting_time + duration):
            transitions = list(self._find_enabled_transitions())
            hazards = list(self._get_hazards(transitions))
            if len(hazards) == 0:
                warnings.warn(UserWarning("No transitions are enabled! Simulation stopping..."))
                break
            if all((float(x) == 1.00 for x in hazards)):
                next_time = 1
            else:
                next_time = self._rng.exponential(np.sum(hazards))
            next_transition: Transition = self._rng.choice(transitions, p = hazards)
            next_transition.fire_transition(self)
            self.current_time += next_time
                    

    def _find_enabled_transitions(self) -> Generator[Transition]:
        for t in self.transitions.values():
            if t.is_enabled(self):
                yield t
    
    def _get_hazards(self, transitions: Generator[Transition]) -> Generator[float]:
        for t in self._find_enabled_transitions():
            yield t.hazard(self)
    







        
    
    
