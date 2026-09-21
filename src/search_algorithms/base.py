from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from collections.abc import Iterable

from ..map_generation.models import Map, City
from ..statistic_calculations.search_metrics import SearchMetrics


@dataclass
class Node:
    """Simple node for tree search - only tracks city and parent"""
    city: City
    parent: Optional['Node'] = None
    depth: int = 0

    def get_path(self) -> list['Node']:
        """Reconstruct the path from start to this node
        :return: a list of Node objects
        :rtype: list[Node]
        """
        path = []
        node = self
        while node is not None:
            path.append(node)
            node = node.parent
        return list(reversed(path))

class SearchAlgorithm(ABC):
    """
    Template Method Pattern: Implements general tree search algorithm.
    Subclasses must implement _add_to_frontier() to define their search strategy.
    """
    def __init__(self) -> None:
        """Initialise the metrics associated with the search algorithm."""
        self.metrics = SearchMetrics()

    def _observe_stored_nodes(
            self,
            *node_groups: Iterable[Node],
    ) -> None:
        """Record the number of distinct search-tree nodes currently retained.

        Nodes reachable through parent references are included because those
        ancestors must remain in memory to reconstruct the corresponding paths.

        :param node_groups: Collections of nodes currently retained by the search.
        :type node_groups: Iterable[Node]
        :return: None
        :rtype: None
        """
        pending = [
            node
            for group in node_groups
            for node in group
        ]
        retained_node_ids: set[int] = set()

        while pending:
            node = pending.pop()
            node_id = id(node)

            if node_id in retained_node_ids:
                continue

            retained_node_ids.add(node_id)

            if node.parent is not None:
                pending.append(node.parent)

        self.metrics.observe_storage(len(retained_node_ids))


    def solve(self, map: Map, start:City, goal:City) -> list[Node] | None:
        """Solves the search algorithm
        :param map: Map to search
        :type map: Map
        :param start: Starting city
        :type start: City
        :param goal: Goal city
        :type goal: City
        :return: List of Node objects
        :rtype: list[Node] | None
        """
        self._reset_metrics()
        return self._general_search_tree(map, start, goal)

    def _general_search_tree(self, map:Map, start:City, goal:City) -> list[Node] | None:
        """General tree search algorithm
        :param map: Map to search
        :type map: Map
        :param start: Starting city
        :type start: City
        :param goal: Goal city
        :type goal: City
        :return: a list of Node objects
        :rtype: list[Node] | None
        """
        root = Node(city=start)
        self.frontier = [root]
        self.explored = set()  # Reset for each search
        self.metrics.record_generated(root.city)
        self._observe_stored_nodes(self.frontier)

        while self.frontier:
            node = self._remove_first()
            self._observe_stored_nodes(self.frontier, (node,))

            if node.city == goal:
                return self.solution(node)

            if not self._can_expand(node):
                continue

            self._mark_explored(node.city)
            self.metrics.record_expanded(node.city)

            if node.city in map.streets: # Node expansion
                for neighbor_city in map.streets[node.city].keys():
                    if not self._is_explored(neighbor_city, node):
                        successor = Node(city=neighbor_city, parent=node, depth=node.depth + 1)
                        self._enqueue(successor)  # Only this differs
                        self.metrics.record_generated(successor.city)
                        self._observe_stored_nodes(self.frontier, (node,))

        return None

    def solution(self, node:Node) -> list[Node]:
        """Returns the solution of the search algorithm for the given node.
        :param node: Final node
        :type node: Node
        :return: List of Node objects
        :rtype: list[Node] | None
        """
        return node.get_path()

    def _remove_first(self) -> Node:
        """Always choose first element from frontier
        :return: First node of the frontier
        :rtype: Node
        """
        return self.frontier.pop(0)

    def _reset_metrics(self) -> None:
        """Clear all metrics before starting an independent search."""
        self.metrics = SearchMetrics()

    def _can_expand(self, node: Node) -> bool:
        """Return whether the successors of a node may be generated.

        The default search has no depth limit. Depth-limited algorithms can
        override this hook to stop before generating nodes beyond their
        current limit.

        :param node: Node selected from the frontier.
        :type node: Node
        :return: True when the node can be expanded.
        :rtype: bool
        """
        return True

    def _mark_explored(self, city:City) -> None:
        """Default hook for marking a city as explored. Algorithms that use different strategies (ID-DFS) override this method.
        :param city: City to mark as explored
        :type city: City
        """
        self.explored.add(city)

    def _is_explored(self, city:City, parent_node:Node | None = None) -> bool:
        """
        Default hook for checking if a city is explored or not. ID-DFS overrides this by checking the path.
        :param city: City to check
        :type city: City
        :param parent_node: Parent node to check (Required by ID-DFS to match method signatures, it is unused otherwise).
        :type parent_node: Node | None
        :return: True or False
        :rtype: bool
        """
        return city in self.explored

    @abstractmethod
    def _enqueue(self, node: Node) -> None:
        """
        Strategy method: defines the frontier ordering policy.
        Different search algorithms differ only in how nodes are inserted into the frontier.
        For example, BFS will simply append the node, while A* will calculate heuristics and add to the frontier the node in the correct position.
        :param node: Node to add to frontier
        :type node: Node

        Note: pragma no cover is added to skip "pass" instruction, so that 100% coverage is reached.
        """
        pass  # pragma: no cover
