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
        super().__init__()

    def _enqueue(self, node: Node) -> None:
        """
        Enqueues node, implementing the Iterative Deepening DFS algorithm
        :param node: Node to be enqueued
        :type node: Node
        """
        self.frontier.insert(0, node) # The depth limit is checked in the depth_limited_search method

    def solve(self, map:Map, start:City, goal:City) -> list[City] | None:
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
        :rtype: list[City] | None
        """
        for limit in range(0, self.max_depth + 1):
            result = self._depth_search_limited(map, start, goal, limit)
            if result is not None:
                return result
        return None

    def _depth_search_limited(self, map:Map, start:City, goal:City, depth_limit:int) -> list[City] | None:
        """
        Depth-limited search algorithm
        :param map: Map to search
        :type map: Map
        :param start: Starting city
        :type start: City
        :param goal: Goal city
        :type goal: City
        :param depth_limit: Depth-limit for the search
        :type depth_limit: int
        :return node: Solution node if found, else None
        :rtype: list[City] | None
        """
        self.frontier = [Node(city=start, depth=0)]

        while self.frontier:
            node = self._remove_first()

            if node.city == goal:
                return self.solution(node)

            # Here metrics will be added (total number of expanded nodes, etc.)

            if (node.depth < depth_limit) and (node.city in map.streets):  # Node expansion
                for neighbor_city in map.streets[node.city].keys():
                    # Check path ancestors to prevent loops without ruining global optimality
                    if not self._is_in_path(node, neighbor_city):
                        successor = Node(city=neighbor_city, parent=node, depth=node.depth + 1)
                        self._enqueue(successor)

        return None

    def _is_in_path(self, node: Node, city: City) -> bool:
        """
        Checks if city exists in the branch ancestry of parent_node.
        :param node: Branch node
        :type node: Node
        :param city: City to be checked
        :type city: City
        :return: True if target_node's city exists, else False
        :rtype: bool
        """
        curr = node
        while curr is not None:
            if curr.city == city:
                return True
            curr = curr.parent
        return False