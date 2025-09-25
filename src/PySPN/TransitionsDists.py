from __future__ import annotations
from enum import Enum
import numpy as np
from types import NoneType
from . import Transition,Spn

class RACE_POLICY(Enum):
    RESAMPLING = 0  # Transition loses track of progress, i.e., firing delay is resampled
    AGE = 1         # Transition may continue or be paused. Progress is not lost.
    ENABLED = 2     # Transition keeps progress, if still enabled.

class StochasticTransition(Transition):
    """
    Intermediate class for all distribution-/stochastic based transitions.

    Args:
        weight (float): Ignored in these classes.

    """
    remaining_delay: float = 0
    dist_name: str

    def __init__(self,
                 id: str,
                 label: str | None = None,
                 weight: float = 1,
                 check_incoming: bool = True,
                 execution_policy: RACE_POLICY = RACE_POLICY.RESAMPLING):
        self.execution_policy = execution_policy
        super().__init__(id=id,label=label,weight=weight,check_incoming=check_incoming)

    def node_label(self):
        return self.label + "\n" + self.dist_name
    
    def _firing_delay(self, delay: float, current_time: int | float) -> float:
        """
        Wrapper function for handling firing delay, depending on execution policy.
        
        """
        self.sampled_delay = delay
        if self.execution_policy is RACE_POLICY.RESAMPLING:
            return delay
        if np.isclose(self.remaining_delay, 0):
            return delay
        return self.remaining_delay
    
    def firing_delay(self, rng: np.random._generator.Generator, spn: Spn) -> float:
        """
        Returns time to next firing, depending on execution policy, and
        assuming the transition is enabled.
        """
        raise NotImplementedError()
        

    def execute_race_policy(self, spn: Spn, delta_t: float) -> NoneType:
        """
        Updates transition's internal progress, depending on the race policy.
        Call only on transitions that were enabled prior to firing.
        """
        is_enabled = self.is_enabled(spn)
        if self.execution_policy is RACE_POLICY.AGE:
            self.remaining_delay -= delta_t
        elif self.execution_policy is RACE_POLICY.ENABLED and is_enabled:
            self.remaining_delay -= delta_t
        elif self.execution_policy is RACE_POLICY.ENABLED and not is_enabled:
            self.remaining_delay = 0



class UniformTransition(StochasticTransition):
    dist_name = "uniform"
    def __init__(self,
                 id: str,
                 low: float,
                 high: float,
                 label: str | None = None,
                 weight: float = 1,
                 check_incoming: bool = True):
        super().__init__(id=id,label=label,weight=weight,check_incoming=check_incoming)
        self.low = float(low)
        self.high = float(high)
        self._rate = (self.low + self.high) / 2.0

    def firing_delay(self, rng: np.random._generator.Generator, spn: Spn) -> float:
        delay = rng.uniform(low=self.low, high=self.high, size=1).item()
        return super()._firing_delay(delay=delay, current_time=spn.current_time)
        

class ExponentialTransition(StochasticTransition):
    dist_name = "expon"
    def __init__(self,
                 id: str,
                 scale: float,
                 label: str | None = None,
                 weight: float = 1,
                 check_incoming: bool = True):
        super().__init__(id=id,label=label,weight=weight,check_incoming=check_incoming)
        self.scale = float(scale)
        self._rate = self.scale

    def firing_delay(self, rng: np.random._generator.Generator, spn: Spn) -> float:
        delay = rng.exponential(self.scale,1).item()
        return super()._firing_delay(delay=delay, current_time=spn.current_time)
    
class NormalTransition(StochasticTransition):
    dist_name = "norm"
    def __init__(self,
                 id: str,
                 mean: float,
                 sd: float,
                 label: str | None == None,
                 weight: float = 1,
                 check_incoming: bool = True):
        super().__init__(id=id,label=label,weight=weight,check_incoming=check_incoming)
        self.mean = float(mean)
        self.sd = float(sd)
        self._rate = self.mean

    def firing_delay(self, rng: np.random._generator.Generator, spn: Spn) -> float:
        delay = rng.normal(loc=self.mean, scale=self.sd, size=1).item()
        return super()._firing_delay(delay=delay, current_time=spn.current_time)
    
# TODO:
# - Cauchy
# - Triang
# - Weibull min
# - Weibull max
# - Lognorm
# - Gamma
# - Poisson
# - Exponpow
# Source: https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.normal.html

