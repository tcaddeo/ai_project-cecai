import pytest
from src.search_algorithms.base import SearchAlgorithm, Node
from src.map_generation.models import Map, City


# Minimal concrete implementation for testing the abstract base class
class SimpleSearchAlgorithm(SearchAlgorithm):
    """Minimal FIFO implementation just for testing the base class"""
    def _enqueue(self, node: Node) -> None:
        self.frontier.append(node)


class TestNode:
    """Test cases for Node class"""

    def test_node_creation_with_city_only(self):
        """Test creating a node with just a city"""
        city = City("Paris", 48.0, 2.0, 0)
        node = Node(city=city, depth=1)

        assert node.city == city
        assert node.parent is None
        assert node.depth == 1

    def test_node_creation_with_parent(self):
        """Test creating a node with a parent"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        parent_node = Node(city=city1)
        child_node = Node(city=city2, parent=parent_node)

        assert child_node.city == city2
        assert child_node.parent == parent_node

    def test_get_path_single_node(self):
        """Test get_path with a single node (no parent)"""
        city = City("Paris", 48.0, 2.0, 0)
        node = Node(city=city)

        path = node.get_path()

        assert len(path) == 1
        assert path[0].city == city

    def test_get_path_two_nodes(self):
        """Test get_path with two nodes"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        node1 = Node(city=city1)
        node2 = Node(city=city2, parent=node1)

        path = node2.get_path()

        assert len(path) == 2
        assert path[0].city == city1
        assert path[1].city == city2

    def test_get_path_multiple_nodes(self):
        """Test get_path with multiple nodes"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        node1 = Node(city=city1)
        node2 = Node(city=city2, parent=node1)
        node3 = Node(city=city3, parent=node2)

        path = node3.get_path()

        assert len(path) == 3
        assert [node.city for node in path] == [city1, city2, city3]

    def test_get_path_proper_reversal(self):
        """Test that get_path properly reverses the chain"""
        cities = [City(f"City{i}", float(i), float(i), i) for i in range(5)]

        # Build chain backwards
        node = None
        for city in cities:
            node = Node(city=city, parent=node)

        path = node.get_path()

        assert [node.city for node in path] == cities


class TestSearchAlgorithmAbstract:
    """Test SearchAlgorithm abstract class behavior"""

    def test_cannot_instantiate_abstract_class(self):
        """Test that SearchAlgorithm cannot be instantiated directly"""
        with pytest.raises(TypeError):
            SearchAlgorithm()

    def test_concrete_implementation_required(self):
        """Test that subclass must implement _enqueue"""
        class IncompleteAlgorithm(SearchAlgorithm):
            pass

        with pytest.raises(TypeError):
            IncompleteAlgorithm()

    def test_simple_search_can_be_instantiated(self):
        """Test that concrete implementation can be instantiated"""
        algo = SimpleSearchAlgorithm()
        assert isinstance(algo, SearchAlgorithm)


class TestSearchAlgorithmSolve:
    """Test cases for solve method"""

    def test_solve_goal_is_start(self):
        """Test when goal is the start city"""
        start = City("Paris", 48.0, 2.0, 0)
        goal = start

        map_obj = Map([start], {})
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, start, goal)

        assert [node.city for node in path] == [start]

    def test_solve_direct_path(self):
        """Test finding a direct path between two cities"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        map_obj = Map([city1, city2], {city1: {city2: 100.0}})
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city2)

        assert [node.city for node in path] == [city1, city2]

    def test_solve_multi_hop_path(self):
        """Test finding a path with multiple hops"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        streets = {
            city1: {city2: 100.0},
            city2: {city3: 100.0}
        }
        map_obj = Map([city1, city2, city3], streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city3)

        assert [node.city for node in path] == [city1, city2, city3]

    def test_solve_no_path_exists(self):
        """Test when no path exists to goal"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        # city1 and city2 are connected, but city3 is isolated
        streets = {city1: {city2: 100.0}}
        map_obj = Map([city1, city2, city3], streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city3)

        assert path is None

    def test_solve_goal_not_in_streets(self):
        """Test when goal city has no outgoing streets"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        # Only city1 has streets defined
        streets = {city1: {city2: 100.0}}
        map_obj = Map([city1, city2], streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city2)

        assert [node.city for node in path] == [city1, city2]

    def test_solve_with_cycle(self):
        """Test that algorithm handles cycles correctly"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        # Create a cycle: 1->2->3->1
        streets = {
            city1: {city2: 100.0},
            city2: {city3: 100.0},
            city3: {city1: 100.0}
        }
        map_obj = Map([city1, city2, city3], streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city3)

        assert [node.city for node in path] == [city1, city2, city3]

    def test_solve_empty_streets(self):
        """Test with cities but no streets"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        map_obj = Map([city1, city2], {})
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city2)

        assert path is None

    def test_solve_with_multiple_paths(self):
        """Test that algorithm finds a path when multiple exist"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)
        city4 = City("Toulouse", 43.0, 1.0, 3)

        # Multiple paths to city4
        streets = {
            city1: {city2: 100.0, city4: 500.0},
            city2: {city3: 100.0},
            city3: {city4: 100.0}
        }
        map_obj = Map([city1, city2, city3, city4], streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city4)

        assert path is not None
        assert path[0].city == city1
        assert path[-1].city == city4

    def test_solve_multiple_calls_resets_state(self):
        """Test that calling solve twice doesn't interfere"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        streets = {city1: {city2: 100.0}, city2: {city3: 100.0}}
        map_obj = Map([city1, city2, city3], streets)
        algo = SimpleSearchAlgorithm()

        # First search
        path1 = algo.solve(map_obj, city1, city2)
        assert [node.city for node in path1] == [city1, city2]

        # Second search on same instance
        path2 = algo.solve(map_obj, city1, city3)
        assert [node.city for node in path2] == [city1, city2, city3]


class TestChooseFromFrontier:
    """Test _choose_from_frontier method"""

    def test_choose_from_frontier_always_first(self):
        """Test that _choose_from_frontier always picks first element"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        streets = {
            city1: {city2: 100.0, city3: 100.0}
        }
        map_obj = Map([city1, city2, city3], streets)
        algo = SimpleSearchAlgorithm()

        # Should find city2 (added first to frontier)
        path = algo.solve(map_obj, city1, city2)

        assert [node.city for node in path] == [city1, city2]


class TestEnqueue:
    """Test _enqueue is called correctly"""

    def test_add_to_frontier_called_on_expansion(self):
        """Test that _enqueue is called when expanding nodes"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)
        city4 = City("Toulouse", 43.0, 1.0, 3)

        streets = {
            city1: {city2: 100.0},
            city2: {city3: 100.0, city4: 100.0}
        }
        map_obj = Map([city1, city2, city3, city4], streets)
        algo = SimpleSearchAlgorithm()

        # Should successfully expand and add to frontier
        path = algo.solve(map_obj, city1, city3)

        assert [node.city for node in path] == [city1, city2, city3]


class TestExploredSet:
    """Test that explored set prevents revisiting nodes"""

    def test_explored_set_prevents_cycles(self):
        """Test that explored set prevents infinite loops in cycles"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        # Create a simple cycle
        streets = {
            city1: {city2: 100.0},
            city2: {city1: 100.0}
        }
        map_obj = Map([city1, city2], streets)
        algo = SimpleSearchAlgorithm()

        # Should terminate without infinite loop
        path = algo.solve(map_obj, city1, city2)

        assert [node.city for node in path] == [city1, city2]

    def test_explored_set_marks_expanded_nodes(self):
        """Test that nodes are marked as explored after expansion"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)
        city3 = City("Marseille", 43.0, 5.0, 2)

        streets = {
            city1: {city2: 100.0, city3: 100.0},
            city2: {city3: 100.0}
        }
        map_obj = Map([city1, city2, city3], streets)
        algo = SimpleSearchAlgorithm()

        # Should find direct path to city3, not via city2
        path = algo.solve(map_obj, city1, city3)

        assert [node.city for node in path] == [city1, city3]


class TestReturnTypes:
    """Test return types and values"""

    def test_solve_returns_list_of_nodes(self):
        """Test that solve returns a list of Node objects"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        streets = {city1: {city2: 100.0}}
        map_obj = Map([city1, city2], streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city2)

        assert isinstance(path, list)
        assert all(isinstance(node, Node) for node in path)

    def test_solve_returns_none_when_no_path(self):
        """Test that solve returns None when no path exists"""
        city1 = City("Paris", 48.0, 2.0, 0)
        city2 = City("Lyon", 45.0, 4.0, 1)

        map_obj = Map([city1, city2], {})
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city1, city2)

        assert path is None

    def test_get_path_returns_list_of_nodes(self):
        """Test that get_path returns a list of Node objects"""
        city = City("Paris", 48.0, 2.0, 0)
        node = Node(city=city)

        path = node.get_path()

        assert isinstance(path, list)
        assert all(isinstance(n, Node) for n in path)


class TestAbstractMethods:
    """Test abstract method enforcement"""

    def test_enqueue_abstract_method_not_callable(self):
        """Test that _enqueue implementation works correctly"""
        algo = SimpleSearchAlgorithm()
        algo.frontier = []  # Initialize frontier
        city = City("Paris", 48.0, 2.0, 0)
        node = Node(city=city)

        # Should not raise, as SimpleSearchAlgorithm implements _enqueue
        algo._enqueue(node)
        assert len(algo.frontier) == 1
        assert algo.frontier[0] == node


class TestEdgeCases:
    """Test edge cases and boundary conditions"""

    def test_single_city_map(self):
        """Test with a map containing only one city"""
        city = City("Paris", 48.0, 2.0, 0)
        map_obj = Map([city], {})
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, city, city)

        assert [node.city for node in path] == [city]

    def test_large_path(self):
        """Test finding a path in a long chain"""
        cities = [City(f"City{i}", float(i), float(i), i) for i in range(10)]

        streets = {}
        for i in range(len(cities) - 1):
            streets[cities[i]] = {cities[i + 1]: 100.0}

        map_obj = Map(cities, streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, cities[0], cities[9])

        assert [node.city for node in path] == cities

    def test_complex_graph(self):
        """Test with a more complex graph structure"""
        cities = [City(f"City{i}", float(i), float(i), i) for i in range(5)]

        streets = {
            cities[0]: {cities[1]: 10.0, cities[2]: 20.0},
            cities[1]: {cities[3]: 30.0},
            cities[2]: {cities[3]: 25.0, cities[4]: 40.0},
            cities[3]: {cities[4]: 5.0}
        }

        map_obj = Map(cities, streets)
        algo = SimpleSearchAlgorithm()

        path = algo.solve(map_obj, cities[0], cities[4])

        assert path is not None
        assert path[0].city == cities[0]
        assert path[-1].city == cities[4]

class TestExploredHooks:
    """Unit tests for _mark_explored and _is_explored hooks in SearchAlgorithm base class."""

    def test_mark_explored_adds_city_to_explored_set(self):
        """Test that _mark_explored adds the city to self.explored."""
        algo = SimpleSearchAlgorithm()
        algo.explored = set()
        paris = City("Paris", 48.8566, 2.3522, 0)

        algo._mark_explored(paris)

        assert paris in algo.explored
        assert len(algo.explored) == 1

    def test_is_explored_returns_correct_status_ignoring_parent_node(self):
        """
        Test that _is_explored returns True if city is in self.explored,
        and False if not, verifying that parent_node is safely ignored.
        """
        algo = SimpleSearchAlgorithm()
        algo.explored = set()

        paris = City("Paris", 48.8566, 2.3522, 0)
        lyon = City("Lyon", 45.7640, 4.8357, 1)

        algo.explored.add(paris)
        dummy_node = Node(city=lyon)

        # Checked against explored set
        assert algo._is_explored(paris) is True
        assert algo._is_explored(paris, parent_node=dummy_node) is True

        # Unvisited city
        assert algo._is_explored(lyon) is False
        assert algo._is_explored(lyon, parent_node=dummy_node) is False