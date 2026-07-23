from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from ..map_generation.models import Map, City


@dataclass
class Node:
    """Simple node for tree search - only tracks city and parent"""
    city: City
    parent: Optional['Node'] = None
    depth: int = 0

    def get_path(self) -> list[City]:
        """Reconstruct the path from start to this node
        :return: a list of City objects
        :rtype: list[City]
        """
        path = []
        node = self
        while node is not None:
            path.append(node.city)
            node = node.parent
        return list(reversed(path))

class SearchAlgorithm(ABC):
    """
    Template Method Pattern: Implements general tree search algorithm.
    Subclasses must implement _add_to_frontier() to define their search strategy.
    """

    def solve(self, map:Map, start:City, goal:City):
        """General tree search algorithm"""
        self.frontier = [Node(city=start)]
        self.explored = set()  # Reset for each search

        while self.frontier:
            node = self._remove_first()

            if node.city == goal:
                return self.solution(node)

            self.explored.add(node.city)

            # Here metrics will be added (total number of expanded nodes, etc.)

            if node.city in map.streets: # Node expansion
                for neighbor_city in map.streets[node.city].keys():
                    if neighbor_city not in self.explored:
                        successor = Node(city=neighbor_city, parent=node, depth=node.depth + 1)
                        self._enqueue(successor)  # Only this differs

        return None

    def solution(self, node:Node) -> list[City]:
        """Returns the solution of the search algorithm for the given node."""
        return node.get_path()

    def _remove_first(self) -> Node:
        """Always choose first element from frontier
        :return: First node of the frontier
        :rtype: Node
        """
        return self.frontier.pop(0)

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
