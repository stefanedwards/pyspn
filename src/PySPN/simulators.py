from __future__ import annotations
from collections.abc import Iterator, Iterable
from itertools import compress
from typing import Tuple
from types import NoneType
import numpy as np

from . import Transition, Spn
from .loggers import BaseLogger

class SimulationAlgortihm(object):
    """
    Base class for simulating a Stochastic Petri net.
    """
    Rng: np.random._generator.Generator
    loggers: Iterable[BaseLogger]

    def __init__(self, loggers: BaseLogger | Iterable[BaseLogger] | NoneType = None):
        self.Rng = np.random.default_rng()
        if loggers is None:
            pass
        elif isinstance(loggers, BaseLogger):
            self.loggers = [loggers]
        else:
            self.loggers = loggers

    def before_start(self, spn: Spn):
        """
        Called before starting a simulation.
        Useful for setup of tracking variables, connections to databases, etc.

        Implementation not required.
        """
        pass

    def next(self, spn: Spn) -> Tuple[float, Transition]:
        """
        Performs next step of the simulation.

        Returns tuple with delta-t and the next transition.
        """
        raise NotImplementedError()
    
    def simulate(self, spn: Spn, duration: float | int):
        """
        Runs a simulations.
        """
        raise NotImplementedError()



class Gillespies(SimulationAlgortihm):
    """
    Simulates a Stochastic Petri net using Gillespie's algoritm with a twist.

    This implementation supports instantaneous transitions, which have precedence
    over ordinary transitions. In case of multiple instantaneous transitions,
    these are sampled uniformly, with probabilities equal their respective weights.
    """
    _inf: float = float("inf")
    def __init__(self, loggers: BaseLogger |Iterable[BaseLogger] | NoneType = None):
        super().__init__(loggers)
        

    def next(self, spn: Spn, fire: bool = True) -> Tuple[float, Transition]:
        transitions = [t for t in spn.transitions.values() if t.is_enabled(spn)]
        hazards = [t.hazard(spn) for t in transitions]
        if len(hazards) == 0:
            raise StopIteration("No transitions are enabled.")
        
        next_transition: Transition
        # Check for instantaneous transitions
        inf_hazards = [x == self._inf for x in hazards]
        if any(inf_hazards):
            next_transition = self.Rng.choice(list(compress(transitions, inf_hazards)))
        else:
            next_transition = self.Rng.choice(transitions, p = hazards/np.sum(hazards))
        next_time = self.Rng.exponential(scale=1/np.sum(hazards))

        if fire:
            next_transition.fire_transition(spn)

        return (next_time, next_transition)
    
    def simulate(self, spn: Spn, duration: float | int):
        starting_time = spn.current_time
        for logger in self.loggers:
            _ = logger.before_start(spn)

        while spn.current_time < (starting_time + duration):
            try:
                (timestep, transition) = self.next(spn, fire=False)
                for logger in self.loggers:
                    _ = logger.before_firing(spn, delta_t=timestep, transition=transition)
                transition.fire_transition(spn)
                for logger in self.loggers:
                    _ = logger.before_firing(spn, delta_t=timestep, transition=transition)
            except StopIteration:
                break
            spn.current_time += timestep
            for logger in self.loggers:
                _ = logger.after_next(spn, timestep, transition)
        



class StochasticDelayDistributions(SimulationAlgortihm):
    pass
    