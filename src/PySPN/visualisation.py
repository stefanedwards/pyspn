from typing import Dict,Any
from graphviz import Digraph

from . import Spn, Transition, Arc, InhibitoryArc, Place


class SpnDigraph(Digraph):
    """
    Create a graph of the Stochastic Petri net.

    This class extends graphviz' Digraph class, so refer to 
    https://graphviz.readthedocs.io/en/stable/ for use.

    To render the graph, use `.render`. See also `.source` for digraph source
    (easy to copy-paste into an online graph renderer).
    """

    _inf = float("inf")
    def __init__(self, spn: Spn, top_to_bottom: bool = True, **kwargs):
        """
        Create a Digraph object based on a Stochastic Petri net.

        Args:
            spn (Spn): The SPN to create a graph over.
            top_to_bottom (bool): Whether to arrange the graph top-to-bottom.
            kwargs: Additional arguments passed on to the Digraph initalization.
                See https://graphviz.readthedocs.io/en/stable/api.html#graphviz.Digraph
                For `graph_attr` and its like, see
                https://www.graphviz.org/doc/info/attrs.html
        """
        graph_attr = kwargs.get("graph_attr", dict())
        self._top_to_bottom = top_to_bottom
        graph_attr["rankdir"] = "TB" if top_to_bottom else "LR"
        
        kwargs["graph_attr"] = graph_attr
        super().__init__(engine = "dot", **kwargs)
        self.add(spn)

    def add(self, obj, print_place_labels: bool=False):
        """
        Add a Stochastic Petri net, Transition, or Place to the graph.

        Args:
            obj: The object to add.
            print_place_labels (bool): Whether to print the place's id or label.
        """
        if isinstance(obj, Spn):
            for p in obj.places.values():
                self.add_place(p, print_place_labels=print_place_labels)
            for t in obj.transitions.values():
                self.add_transition(t)
        elif isinstance(obj, Transition):
            self.add_transition(obj)
        elif isinstance(obj, Place):
            self.add_place(obj, print_place_labels=print_place_labels)

    def add_place(self, place: Place, print_place_labels: bool=False):
        """
        Add a Place to the graph.

        Args:
            place (Place): The place to add.
            print_place_labels (bool): Whether to print the place's id or label.
        """
        args = {
            "name": place.id,
            "shape": "circle",
            "height": "0.6",
            "width": "0.6",
            "fixedsize": "true"}
        if print_place_labels:
            args["xlabel"] = place.label
        vt = "&#9679;"
        match int(place.token_count()):
            case 0:
                args["label"] = ""
            case 1:
                args["label"] = f"<{vt}>"
            case 2:
                args["label"] = f"<{vt}{vt}>"
            case 3:
                args["label"] = f"<{vt}{vt}&nbsp;{vt}>"
            case 4:
                args["label"] = f"<{vt}{vt}&nbsp;{vt}{vt}>"
            case _:
                args["label"] = str(place.token_count())
        self.node(**args)

    def add_transition(self, transition: Transition):
        """
        Add a Transition to the graph.

        Args:
            transition (Transition): The place to add.
        """
        args = {
            "name": transition.label,
            "shape": "rectangle",
            "color": "black",
            "label": "",
            "fixedsize": "true",
            "xlabel": transition.node_label()
        }
        args["width"] = "0.2"
        args["height"] = "0.6"
        if self._top_to_bottom:
            args["width"],args["height"] = args["height"],args["width"]
        if transition._rate == self._inf:
            args["style"] = "filled"
        self.node(**args)

        ## now add arcs
        for p,arc in transition.incoming_arcs.items():
            self.edge(**self._format_arc(p.id, transition.id, arc))
        for p,arc in transition.outgoing_arcs.items():
            self.edge(**self._format_arc(transition.id, p.id, arc))
        for p,arc in transition.conditional_arcs.items():
            args = self._format_arc(p.id, transition.id, arc)
            args["arrowhead"] = "odot"
            self.edge(**args)

    def _format_arc(self, source: str, dest: str, arc: Arc) -> Dict[str,Any]:
        return {
            "tail_name": source,
            "head_name": dest,
            "xlabel": str(arc.multiplicity) if arc.multiplicity != 1 else None
        }
    


            

    