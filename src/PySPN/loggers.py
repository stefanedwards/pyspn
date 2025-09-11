from __future__ import annotations
from typing import List, Dict
import numpy as np
import pandas as pd

from . import Transition, Spn

class BaseLogger(object):
    """
    Base class for a logger.
    """
    def before_start(self, spn: Spn):
        """
        Called before running a simulation.

        Args:
            spn: A Spn-object
        """
        pass

    def after_next(self, spn: Spn, delta_t: float, transition: Transition):
        """
        Called after a step has been performed.

        Args:
            spn: A Spn-object.
            delta_t: The timestep taken, relative to previous.
              Note, the model's current time is available through `spn`.
            transition: The transition that fired.
        """
        pass

    def before_firing(self, spn: Spn, delta_t: float, transition: Transition):
        """
        Called immediately prior to firing the selected transition.

        Args:
            spn: A Spn-object.
            delta_t: The timestep taken, relative to previous.
              Note, the model's current time is available through `spn`.
            transition: The transition that fired.
        """
        pass

    def before_firing(self, spn: Spn, delta_t: float, transition: Transition):
        """
        Called immediately after firing the selected transition.

        Args:
            spn: A Spn-object.
            delta_t: The timestep taken, relative to previous.
              Note, the model's current time is available through `spn`.
            transition: The transition that fired.
        """
        pass

class MarkingLogger(BaseLogger):
    """
    Generates a n x (p+2) Pandas dataframe of the markings and transition fired 
    at each timestep.
    """
    markings: List[Dict[str,float]]
    ts: List[float]
    firings: List[str] = [ ]

    def before_start(self, spn: Spn):
        self.markings = [ dict(spn.marking()) ]
        self.ts = [ spn.current_time ]
        self.firings = [ pd.NA ]
    
    def after_next(self, spn: Spn, delta_t: float, transition: Transition):
        self.ts.append(spn.current_time)
        self.markings.append(dict(spn.marking()))
        self.firings.append(transition.id)
    
    def get_marking(self) -> pd.DataFrame:
        """
        Returns the logged marking-matrix with columns `"timestamp"`, `"transition"` and 
        following columns for each place in model.
        """
        M = pd.DataFrame(self.markings) 
        M.insert(0, "timestamp", self.ts, allow_duplicates=True)
        M.insert(1, "transition", self.firings, allow_duplicates=True)
        return M

