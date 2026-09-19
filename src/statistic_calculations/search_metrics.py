"""Data structures used to collect search algorithm metrics."""

from dataclasses import dataclass, field

from src.map_generation.models import City


@dataclass
class SearchMetrics:
    """Store the time and space metrics collected during a search.

    The generation and expansion orders are stored separately so that they
    can also be used by the search visualisation.

    :param generated_nodes: Number of nodes generated during the search.
    :param expanded_nodes: Number of nodes expanded during the search.
    :param max_stored_nodes: Maximum number of simultaneously stored nodes.
    :param generated_order: Cities in the order in which their nodes were
        generated.
    :param expanded_order: Cities in the order in which their nodes were
        expanded.
    """

    generated_nodes: int = 0
    expanded_nodes: int = 0
    max_stored_nodes: int = 0

    generated_order: list[City] = field(default_factory=list)
    expanded_order: list[City] = field(default_factory=list)

    def record_generated(self, city: City) -> None:
        """Record the generation of a node associated with a city.

        :param city: City associated with the generated node.
        :type city: City
        :return: None
        :rtype: None
        """
        self.generated_nodes += 1
        self.generated_order.append(city)

    def record_expanded(self, city: City) -> None:
        """Record the expansion of a node associated with a city.

        :param city: City associated with the expanded node.
        :type city: City
        :return: None
        :rtype: None
        """
        self.expanded_nodes += 1
        self.expanded_order.append(city)

    def observe_storage(self, stored_nodes: int) -> None:
        """Update the maximum number of simultaneously stored search nodes.

        :param stored_nodes: Number of search nodes currently retained in
            memory.
        :type stored_nodes: int
        :return: None
        :rtype: None
        """
        self.max_stored_nodes = max(stored_nodes, self.max_stored_nodes)
