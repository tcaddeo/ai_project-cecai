import pytest
from src.search_algorithms.base import Node
from src.search_algorithms.id_dfs import IterativeDeepeningDFS
from src.map_generation.models import Map, City


class TestIterativeDeepeningDFSInitialization:
    """Test cases for IterativeDeepeningDFS initialization and basic setup"""

    def test_init(self):
        """Test initializing the algorithm with max depth"""
        algo = IterativeDeepeningDFS(max_depth=5)
        assert algo.max_depth == 5
        assert algo.current_depth_limit == algo.max_depth


class TestEnqueue:
    """Test cases for _enqueue method implementing DFS order"""

    def test_enqueue_lifo_behavior(self):
        """Test that _enqueue inserts at index 0 to act as a stack"""
        algo = IterativeDeepeningDFS(max_depth=3)
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        node1 = Node(city=city1)
        node2 = Node(city=city2)

        algo.frontier = []
        algo._enqueue(node1)
        assert algo.frontier == [node1]

        algo._enqueue(node2)
        assert algo.frontier == [node2, node1]


class TestIsExplored:
    """Test cases for _is_in_path helper method"""

    def test_is_explored_returns_true_for_ancestors(self):
        """Test that _is_in_path identifies ancestors in the current branch"""
        algo = IterativeDeepeningDFS(max_depth=3)

        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        node1 = Node(city=city1)
        node2 = Node(city=city2, parent=node1)
        node3 = Node(city=city3, parent=node2)

        assert algo._is_explored(city1, node3) is True
        assert algo._is_explored(city2, node3) is True
        assert algo._is_explored(city3, node3) is True

    def test_is_explored_returns_false_for_unvisited_city(self):
        """Test that _is_in_path returns False when target city is not in ancestry"""
        algo = IterativeDeepeningDFS(max_depth=3)

        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        node1 = Node(city=city1)
        node2 = Node(city=city2, parent=node1)

        assert algo._is_explored(city3, node2) is False


class TestIterativeDeepeningDFSSolve:
    """Test cases for solve and _depth_search_limited methods"""

    def test_solve_goal_is_start(self):
        """Test finding path when start city is the goal city"""
        start = City("Paris", 48.0, 2.0, 0)
        map_obj = Map([start], {})
        algo = IterativeDeepeningDFS(max_depth=2)

        path = algo.solve(map_obj, start, start)

        assert [node.city for node in path] == [start]

    def test_solve_direct_path(self):
        """Test finding a direct path within max depth"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        map_obj = Map([city1, city2], {city1: {city2: 100.0}})
        algo = IterativeDeepeningDFS(max_depth=1)

        path = algo.solve(map_obj, city1, city2)

        assert [node.city for node in path] == [city1, city2]

    def test_solve_multi_hop_path(self):
        """Test finding a multi-hop path when depth limit is sufficient"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        streets = {
            city1: {city2: 100.0},
            city2: {city3: 100.0}
        }
        map_obj = Map([city1, city2, city3], streets)
        algo = IterativeDeepeningDFS(max_depth=2)

        path = algo.solve(map_obj, city1, city3)

        assert [node.city for node in path] == [city1, city2, city3]

    def test_solve_exceeds_max_depth(self):
        """Test returning None when goal exists but requires greater depth than max_depth"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        streets = {
            city1: {city2: 100.0},
            city2: {city3: 100.0}
        }
        map_obj = Map([city1, city2, city3], streets)
        algo = IterativeDeepeningDFS(max_depth=1)  # City 3 requires depth 2

        path = algo.solve(map_obj, city1, city3)

        assert path is None

    def test_solve_no_path_exists(self):
        """Test when goal is completely disconnected from start"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        streets = {city1: {city2: 100.0}}
        map_obj = Map([city1, city2, city3], streets)
        algo = IterativeDeepeningDFS(max_depth=5)

        path = algo.solve(map_obj, city1, city3)

        assert path is None

    def test_solve_city_not_in_streets(self):
        """Test when expanding a node for a city not listed in map.streets"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        # city1 is in streets, but city2 has no key entry in map.streets
        streets = {city1: {city2: 100.0}}
        map_obj = Map([city1, city2], streets)
        algo = IterativeDeepeningDFS(max_depth=3)

        path = algo.solve(map_obj, city2, city1)

        assert path is None

    def test_solve_with_cycle_prevents_infinite_loop(self):
        """Test that cycles in streets are safely skipped via _is_in_path"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        # Cycle: city1 -> city2 -> city1
        streets = {
            city1: {city2: 100.0},
            city2: {city1: 100.0, city3: 100.0}
        }
        map_obj = Map([city1, city2, city3], streets)
        algo = IterativeDeepeningDFS(max_depth=3)

        path = algo.solve(map_obj, city1, city3)

        assert [node.city for node in path] == [city1, city2, city3]

class TestIterativeDeepeningDFSOptimality:
    """Test cases verifying ID-DFS properties (e.g., finding shallower solutions first)"""

    def test_solve_finds_shallower_path_first(self):
        """
        Test that ID-DFS returns the shallower path (depth 1)
        instead of a longer path (depth 2) to the same goal.

        Graph:
          A -> C (Direct path, depth 1)
          A -> B -> C (Deeper path, depth 2)
        """
        city_a = City("Paris", 48.0, 2.0, 0)
        city_b = City("Lyon", 45.0, 4.0, 1)
        city_c = City("Marseille", 43.0, 5.0, 2)

        # Both a direct path A -> C and a longer path A -> B -> C exist
        streets = {
            city_a: {city_b: 100.0, city_c: 500.0},
            city_b: {city_c: 100.0}
        }
        map_obj = Map([city_a, city_b, city_c], streets)
        algo = IterativeDeepeningDFS(max_depth=3)

        path = algo.solve(map_obj, city_a, city_c)

        # Must return the 1-hop path [A, C], NOT [A, B, C]
        assert [node.city for node in path] == [city_a, city_c]
        assert len(path) == 2