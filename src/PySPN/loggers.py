from __future__ import annotations
from typing import List, Dict, Tuple, TextIO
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

    def after_firing(self, spn: Spn, delta_t: float, transition: Transition, tokens: Tuple[int, List]):
        """
        Called immediately after firing the selected transition.

        Args:
            spn: A Spn-object.
            delta_t: The timestep taken, relative to previous.
              Note, the model's current time is available through `spn`.
            transition: The transition that fired.
            tokens: Tuple returned from Transition.fire_transition.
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
    
    def after_firing(self, spn: Spn, delta_t: float, transition: Transition, tokens: Tuple[int, List]):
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

# From V1 --------------------

class EventLogLogger(BaseLogger):
    """
    Writes an event log to a connection (e.g., a file) which details which tokens
    passed through a transition when it fired.
    """

    def __init__(self, fn: str | TextIO, writer_args: Dict = None, **kwargs):
        """
        Args:
            writer_args: Dictionary of arguments to pass on to csv.writer.
        """
        import csv

        if isinstance(fn, str):
            if not 'newline' in kwargs:
                kwargs['newline'] = ""
            self.fn = open(fn, "wt", **kwargs)
        else:
            self.fn = fn

        try:
            self.fn.writerow(["Time_Stamp","ID","Event"])
        except AttributeError:
            # Not a csv writer, do something else
            if writer_args is None:
                writer_args = { }
            fn = csv.writer(self.fn, **writer_args)
            fn.writerow(["Time_Stamp","ID","Event"])
        self.writer = fn        

    def after_firing(self, spn: Spn, delta_t: float, transition: Transition, tokens: Tuple[int, List]):
        n_tokens = tokens[0]
        token_list = tokens[1]
        if n_tokens > 0:
            self.writer.writerow([round(spn.current_time, 2), n_tokens, transition.id])
        for token in token_list:
            self.writer.writerow([round(spn.current_time, 2), str(token), transition.id])
    
    def close(self):
        self.fn.close()


class ProtocolLogger(BaseLogger):
    """
    Writes a log with the number of tokens per place invovled in a firing.
    """
    def __init__(self, fn: str | TextIO, writer_args: Dict = None, **kwargs):
        """
        Args:
            writer_args: Dictionary of arguments to pass on to csv.writer.
        """
        import csv

        if isinstance(fn, str):
            if not 'newline' in kwargs:
                kwargs['newline'] = ""
            self.fn = open(fn, "wt", **kwargs)
        else:
            self.fn = fn

        try:
            self.fn.writerow(["Event","Time","Marking"])
        except AttributeError:
            # Not a csv writer, do something else
            if writer_args is None:
                writer_args = { }
            fn = csv.writer(self.fn, **writer_args)
            fn.writerow(["Event","Time","Marking"])
        self.writer = fn

    def before_firing(self, spn: Spn, delta_t: float, transition: Transition):
        for p in transition.places():
            self.writer.writerow([p.id, round(spn.current_time + delta_t, 2), p.token_count()])

    def after_firing(self, spn: Spn, delta_t: float, transition: Transition, tokens: Tuple[int, List]):
        for p in transition.places():
            self.writer.writerow([p.id, round(spn.current_time, 2), p.token_count()])