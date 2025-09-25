from __future__ import annotations
from collections.abc import Iterator, Iterable
from itertools import compress
from typing import Tuple, List
from types import NoneType
import numpy as np

from . import Transition, Spn
from .TransitionsDists import StochasticTransition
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
            self.loggers = [ ]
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

    def next(self, spn: Spn, fire: bool = True) -> Tuple[float, Transition]:
        """
        Performs next step of the simulation.

        Returns tuple with delta-t and the next transition.
        """
        raise NotImplementedError()
    
    def simulate(self, spn: Spn, duration: float | int):
        """
        Runs a simulations.
        """
        starting_time = spn.current_time
        for logger in self.loggers:
            _ = logger.before_start(spn)

        while spn.current_time < (starting_time + duration):
            try:
                (timestep, transition) = self.next(spn, fire=False)
                for logger in self.loggers:
                    _ = logger.before_firing(spn, delta_t=timestep, transition=transition)
                tokens = transition.fire_transition(spn)
                for logger in self.loggers:
                    _ = logger.after_firing(spn, delta_t=timestep, transition=transition, tokens=tokens)
            except StopIteration:
                break
            spn.current_time += timestep
            for logger in self.loggers:
                _ = logger.after_next(spn, timestep, transition)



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
            h = [t.weight for t in compress(transitions, inf_hazards)]
            next_transition = self.Rng.choice(list(compress(transitions, inf_hazards)), p = h/np.sum(h))
        else:
            next_transition = self.Rng.choice(transitions, p = hazards/np.sum(hazards))
        next_time = self.Rng.exponential(scale=1/np.sum(hazards))

        if fire:
            next_transition.fire_transition(spn)

        return (next_time, next_transition)



class RaceExecution(SimulationAlgortihm):
    """
    Simulates a Stochastic Petri net using the ?? algorithm described in 
    Rogge-Solti1, van der Aalst, and Weske.

    The algorithm samples a waiting time for each enabled transition and then
    fires the transition with shortest waiting time. Rinse and repeat. 
    It supports instantaneous transitions, as well as transitions that do not
    reset after each iteration.
    """
    _inf: float = float("inf")
    def __init__(self, loggers: BaseLogger |Iterable[BaseLogger] | NoneType = None):
        super().__init__(loggers)

    def _transition_firing_delay(self, t: StochasticTransition, spn: Spn):
        try:
            return t.firing_delay(rng = spn.Rng, spn = spn)
        except AttributeError:
            return 1.0/t.rate(spn=spn)
        
    def _execute_race_policy(self, t: StochasticTransition, spn: Spn, delta_t: float):
        try:
            t.execute_race_policy(spn=spn, delta_t=delta_t)
        except AttributeError:
            pass
    

    def next(self, spn: Spn, fire: bool = True, transitions: List[Transition] | NoneType = None) -> Tuple[float, Transition]:
        if transitions is None:
            transitions: List[Transition] = [t for t in spn.transitions.values() if t.is_enabled(spn)]
        firings: List[float] = [self._transition_firing_delay(t, spn=spn) for t in transitions]
        instantaneous: List[bool] = [np.isclose(f, 0) for f in firings]
        if any(instantaneous):
            h = [t.weight for t in compress(transitions, instantaneous)]
            next_transition = self.Rng.choice(list(compress(transitions, instantaneous)), p = h/np.sum(h))
            if fire:
                next_transition.fire_transition(spn)
            return (0.0, next_transition)
        
        next: Tuple[float, Transition] = min(zip(firings, transitions), key = lambda x: x[0])
        if fire:
            next[1].fire_transition(spn)

        return next
    
    def simulate(self, spn: Spn, duration: float | int):
        """
        Runs a simulations.
        """
        starting_time = spn.current_time
        for logger in self.loggers:
            _ = logger.before_start(spn)

        while spn.current_time < (starting_time + duration):
            try:
                transitions: List[StochasticTransition] = [t for t in spn.transitions.values() if t.is_enabled(spn)]
                (timestep, transition) = self.next(spn, fire=False, transitions=transitions)
                for logger in self.loggers:
                    _ = logger.before_firing(spn, delta_t=timestep, transition=transition)
                tokens = transition.fire_transition(spn)
                for t in transitions:
                    self._execute_race_policy(t, spn=spn, delta_t=timestep)

                for logger in self.loggers:
                    _ = logger.after_firing(spn, delta_t=timestep, transition=transition, tokens=tokens)
            except StopIteration:
                break
            spn.current_time += timestep
            for logger in self.loggers:
                _ = logger.after_next(spn, timestep, transition)
