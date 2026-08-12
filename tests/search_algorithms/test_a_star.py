import pytest

from src.map_generation.models import City, Map
from src.search_algorithms.a_star import (
    AStarNode,
    AStarSearch,
    find_city_by_name,
    geographic_heuristic,
)
from src.search_algorithms.base import Node, SearchAlgorithm


def zero_heuristic(_city: City, _goal: City) -> float:
    """Return zero so that A* behaves like uniform-cost search."""
    return 0.0


class TestAStarInitialization:
    """Test cases for AStarSearch initialization and inheritance."""

    def test_init(self):
        """Test initializing A* with its default heuristic."""
        algorithm = AStarSearch()

        assert isinstance(algorithm, SearchAlgorithm)
        assert algorithm.heuristic is geographic_heuristic

    def test_init_with_custom_heuristic(self):
        """Test initializing A* with a custom heuristic."""
        algorithm = AStarSearch(zero_heuristic)

        assert algorithm.heuristic is zero_heuristic


class TestGeographicHeuristic:
    """Test cases for the default geographic heuristic."""

    def test_heuristic_is_zero_for_the_same_city(self):
        """Test that a city has no estimated distance from itself."""
        city = City("Cagliari", 39.2238, 9.1217, 0)

        estimated_distance = geographic_heuristic(city, city)

        assert estimated_distance == pytest.approx(0.0)

    def test_heuristic_is_positive_for_different_cities(self):
        """Test that two different locations have a positive distance."""
        cagliari = City("Cagliari", 39.2238, 9.1217, 0)
        rome = City("Rome", 41.9028, 12.4964, 1)

        estimated_distance = geographic_heuristic(cagliari, rome)

        assert estimated_distance > 0.0


class TestAStarEnqueue:
    """Test cases for the A* frontier ordering policy."""

    def test_enqueue_orders_nodes_by_estimated_total_cost(self):
        """Test that the node with the lowest f-score is placed first."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        expensive = AStarNode(city_a, estimated_total_cost=10.0)
        cheap = AStarNode(city_b, estimated_total_cost=2.0)
        algorithm = AStarSearch()
        algorithm.frontier = []

        algorithm._enqueue(expensive)
        algorithm._enqueue(cheap)

        assert algorithm.frontier == [cheap, expensive]

    def test_enqueue_preserves_insertion_order_for_equal_costs(self):
        """Test stable frontier ordering when two nodes have equal f-scores."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        first = AStarNode(city_a, estimated_total_cost=5.0)
        second = AStarNode(city_b, estimated_total_cost=5.0)
        algorithm = AStarSearch()
        algorithm.frontier = []

        algorithm._enqueue(first)
        algorithm._enqueue(second)

        assert algorithm.frontier == [first, second]

    def test_enqueue_rejects_generic_nodes(self):
        """Test that the A* frontier only accepts AStarNode objects."""
        algorithm = AStarSearch()
        algorithm.frontier = []
        node = Node(City("A", 0.0, 0.0, 0))

        with pytest.raises(TypeError):
            algorithm._enqueue(node)


class TestAStarSolve:
    """Test cases for the AStarSearch solve method."""

    def test_solve_goal_is_start(self):
        """Test finding a path when the starting city is the goal."""
        start = City("A", 0.0, 0.0, 0)
        map_data = Map([start], {})
        algorithm = AStarSearch(zero_heuristic)

        path = algorithm.solve(map_data, start, start)

        assert [node.city for node in path] == [start]

    def test_solve_direct_path(self):
        """Test finding a direct path between two cities."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        map_data = Map(
            [city_a, city_b],
            {city_a: {city_b: 3.0}},
        )
        algorithm = AStarSearch(zero_heuristic)

        path = algorithm.solve(map_data, city_a, city_b)

        assert [node.city for node in path] == [city_a, city_b]

    def test_solve_multi_hop_path(self):
        """Test finding a path containing multiple streets."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 2.0},
                city_b: {city_c: 4.0},
            },
        )
        algorithm = AStarSearch(zero_heuristic)

        path = algorithm.solve(map_data, city_a, city_c)

        assert [node.city for node in path] == [city_a, city_b, city_c]

    def test_solve_returns_none_when_no_path_exists(self):
        """Test returning None when the goal is disconnected."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {city_a: {city_b: 1.0}},
        )
        algorithm = AStarSearch(zero_heuristic)

        path = algorithm.solve(map_data, city_a, city_c)

        assert path is None

    def test_solve_returns_none_for_city_outside_map(self):
        """Test returning None when start or goal is outside the map."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        outside_city = City("Outside", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b],
            {city_a: {city_b: 1.0}},
        )
        algorithm = AStarSearch(zero_heuristic)

        assert algorithm.solve(map_data, outside_city, city_b) is None
        assert algorithm.solve(map_data, city_a, outside_city) is None

    def test_solve_with_cycle_prevents_infinite_loop(self):
        """Test that positive-cost cycles do not cause repeated expansion."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 1.0},
                city_b: {city_a: 1.0, city_c: 1.0},
            },
        )
        algorithm = AStarSearch(zero_heuristic)

        path = algorithm.solve(map_data, city_a, city_c)

        assert [node.city for node in path] == [city_a, city_b, city_c]

    def test_solve_multiple_calls_reset_state(self):
        """Test that consecutive searches do not share frontier state."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 1.0},
                city_b: {city_c: 1.0},
            },
        )
        algorithm = AStarSearch(zero_heuristic)

        first_path = algorithm.solve(map_data, city_a, city_b)
        second_path = algorithm.solve(map_data, city_a, city_c)

        assert [node.city for node in first_path] == [city_a, city_b]
        assert [node.city for node in second_path] == [city_a, city_b, city_c]


class TestAStarOptimality:
    """Test cases verifying the minimum-cost property of A*."""

    def test_solve_finds_the_least_cost_path(self):
        """Test choosing a cheaper multi-hop path over a direct path."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 5.0, city_c: 1.0},
                city_c: {city_b: 1.0},
                city_b: {},
            },
        )
        algorithm = AStarSearch(zero_heuristic)

        path = algorithm.solve(map_data, city_a, city_b)

        assert [node.city for node in path] == [city_a, city_c, city_b]

    def test_solve_reopens_city_when_better_path_is_found(self):
        """Test reopening an expanded city after finding a cheaper path."""
        start = City("Start", 0.0, 0.0, 0)
        city_a = City("A", 0.0, 1.0, 1)
        city_b = City("B", 0.0, 2.0, 2)
        goal = City("Goal", 0.0, 3.0, 3)
        map_data = Map(
            [start, city_a, city_b, goal],
            {
                start: {city_a: 3.0, city_b: 1.0},
                city_a: {goal: 2.0},
                city_b: {city_a: 1.0},
                goal: {},
            },
        )
        estimates = {
            start: 0.0,
            city_a: 0.0,
            city_b: 2.0,
            goal: 0.0,
        }
        algorithm = AStarSearch(lambda city, _goal: estimates[city])

        path = algorithm.solve(map_data, start, goal)

        assert [node.city for node in path] == [start, city_b, city_a, goal]

    def test_solve_skips_obsolete_frontier_entries(self):
        """Test that an old, more expensive node is not expanded again."""
        class CountingNeighbors(dict):
            """Dictionary recording how many times its items are inspected."""

            def __init__(self):
                super().__init__()
                self.items_calls = 0

            def items(self):
                self.items_calls += 1
                return super().items()

        start = City("Start", 0.0, 0.0, 0)
        city_a = City("A", 0.0, 1.0, 1)
        city_b = City("B", 0.0, 2.0, 2)
        goal = City("Goal", 0.0, 3.0, 3)
        city_a_neighbors = CountingNeighbors()
        map_data = Map(
            [start, city_a, city_b, goal],
            {
                start: {city_a: 5.0, city_b: 1.0},
                city_a: city_a_neighbors,
                city_b: {city_a: 1.0},
                goal: {},
            },
        )
        algorithm = AStarSearch(zero_heuristic)

        path = algorithm.solve(map_data, start, goal)

        assert path is None
        assert city_a_neighbors.items_calls == 1

    def test_default_heuristic_finds_the_least_cost_path(self):
        """Test A* optimality using the project's geographic heuristic."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 120.0, city_c: 300.0},
                city_b: {city_c: 120.0},
                city_c: {},
            },
        )
        algorithm = AStarSearch()

        path = algorithm.solve(map_data, city_a, city_c)

        assert [node.city for node in path] == [city_a, city_b, city_c]


class TestFindCityByName:
    """Test cases for the city-name lookup helper."""

    def test_find_city_ignores_case_and_whitespace(self):
        """Test finding a city using a normalized name."""
        paris = City("Paris", 48.8566, 2.3522, 0)
        lyon = City("Lyon", 45.7640, 4.8357, 1)
        map_data = Map([paris, lyon], {})

        assert find_city_by_name(map_data, "  PARIS  ") == paris

    def test_find_city_raises_for_unknown_name(self):
        """Test raising ValueError when the city does not exist."""
        paris = City("Paris", 48.8566, 2.3522, 0)
        map_data = Map([paris], {})

        with pytest.raises(ValueError, match="City not found"):
            find_city_by_name(map_data, "Lyon")
