from __future__ import annotations
import numpy as np
from types import NoneType
from . import Transition

class StochasticTransition(Transition):
    """
    Intermediate class for all distribution-/stochastic based transitions.

    Defines the firing_rate as an exponential random variate based on the sum
    of hazards.
    """
    def __init__(self,
                 id: str,
                 label: str | None = None,
                 weight: float = 1,
                 check_incoming: bool = True):
        super().__init__(id=id,label=label,weight=weight,check_incoming=check_incoming)

    def firing_rate(self, h: float, rng: np.random._generator.Generator) -> float:
        return rng.exponential(h)


class UniformTransition(StochasticTransition):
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

    def hazard(self, spn: Spn | NoneType = None) -> float:
        rng = np.default_rng() if spn is None else spn.Rng
        return rng.uniform(low=self.low, high=self.high, size=1).item()

class ExponentialTransition(StochasticTransition):
    def __init__(self,
                 id: str,
                 scale: float,
                 label: str | None = None,
                 weight: float = 1,
                 check_incoming: bool = True):
        super().__init__(id=id,label=label,weight=weight,check_incoming=check_incoming)
        self.scale = float(scale)

    def hazard(self, spn: Spn | NoneType = None) -> float:
        rng = np.default_rng() if spn is None else spn.Rng
        return rng.exponential(self.scale,1).item()
