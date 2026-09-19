from .base import SearchAlgorithm, Node
from ..map_generation.models import City, Map


class IterativeDeepeningDFS(SearchAlgorithm):
    """
    Iterative Deepening DFS class
    """
    def __init__(self, max_depth:int) -> None:
        """
        Initialises the algorithm with a max depth which will stop the algorithm even if no solution is found
        :param max_depth: Maximum depth limit
        :type max_depth: int
        """
        self.max_depth = max_depth
        self.current_depth_limit = max_depth
        super().__init__()

    def _enqueue(self, node: Node) -> None:
        """
        Enqueues node, implementing the Iterative Deepening DFS algorithm
        :param node: Node to be enqueued
        :type node: Node
        """
        self.frontier.insert(0, node)

    def solve(self, map:Map, start:City, goal:City) -> list[Node] | None:
        """
        In this algorithm, the solve method has to be overridden w.r.t. the general search tree algorithm,
        because it is unfeasible to implement ID-DFS without introducing the depth-limited-search algorithm.
        :param map: Map to search
        :type map: Map
        :param start: Starting city
        :type start: City
        :param goal: Goal city
        :type goal: City
        :return: Solution path if found, else None
        :rtype: list[Node] | None
        """
        self._reset_metrics()

        for limit in range(0, self.max_depth + 1):
            self.current_depth_limit = limit
            result = self._general_search_tree(map, start, goal)
            if result is not None:
                return result
        return None

    def _can_expand(self, node: Node) -> bool:
        """Return whether a node is above the current depth limit.

        :param node: Node selected from the frontier.
        :type node: Node
        :return: True when successors can be generated without exceeding the
            current limit.
        :rtype: bool
        """
        return node.depth < self.current_depth_limit


    def _is_explored(self, city:City, parent_node:Node | None = None) -> bool:
        """
        Checks if city exists in the branch ancestry of parent_node.
        :param parent_node: Branch node
        :type parent_node: Node
        :param city: City to be checked
        :type city: City
        :return: True if target_node's city exists, else False
        :rtype: bool
        """
        curr = parent_node
        while curr is not None:
            if curr.city == city:
                return True
            curr = curr.parent
        return False

    def _mark_explored(self, city:City) -> None:
        """
        NO-OP: Marks city as explored. NOT REQUIRED BY ID-DFS
        :param city: City to mark as explored
        :type city: City
        """
        pass # pragma: no cover
