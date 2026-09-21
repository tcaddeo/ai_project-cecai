"""Tests for the search algorithms' time-complexity metrics."""

from src.map_generation.models import City, Map
from src.search_algorithms.a_star import AStarSearch
from src.search_algorithms.bidirectional_bfs import BidirectionalBFS
from src.search_algorithms.id_dfs import IterativeDeepeningDFS
from src.statistic_calculations.search_metrics import SearchMetrics


def zero_heuristic(_city: City, _goal: City) -> float:
    """Return zero so that A* has deterministic uniform-cost behaviour."""
    return 0.0


def test_search_metrics_records_generation_and_expansion_order():
    """Generated and expanded counters must preserve their event orders."""
    city_a = City("A", 0.0, 0.0, 0)
    city_b = City("B", 0.0, 1.0, 1)
    metrics = SearchMetrics()

    metrics.record_generated(city_a)
    metrics.record_generated(city_b)
    metrics.record_expanded(city_a)

    assert metrics.generated_nodes == 2
    assert metrics.expanded_nodes == 1
    assert metrics.generated_order == [city_a, city_b]
    assert metrics.expanded_order == [city_a]


def test_iddfs_accumulates_time_metrics_across_depth_iterations():
    """ID-DFS must count work repeated at every increasing depth limit."""
    city_a = City("A", 0.0, 0.0, 0)
    city_b = City("B", 0.0, 1.0, 1)
    city_c = City("C", 0.0, 2.0, 2)
    city_d = City("D", 0.0, 3.0, 3)
    city_e = City("E", 0.0, 4.0, 4)
    map_data = Map(
        [city_a, city_b, city_c, city_d, city_e],
        {
            city_a: {city_c: 1.0, city_b: 1.0},
            city_b: {city_d: 1.0, city_e: 1.0},
        },
    )
    algorithm = IterativeDeepeningDFS(max_depth=2)

    path = algorithm.solve(map_data, city_a, city_e)

    assert [node.city for node in path] == [city_a, city_b, city_e]
    assert algorithm.metrics.generated_nodes == 9
    assert algorithm.metrics.expanded_nodes == 3
    assert algorithm.metrics.generated_order == [
        city_a,
        city_a,
        city_c,
        city_b,
        city_a,
        city_c,
        city_b,
        city_d,
        city_e,
    ]
    assert algorithm.metrics.expanded_order == [city_a, city_a, city_b]


def test_a_star_counts_generated_and_expanded_nodes():
    """A* must count every generated node and not expand the goal node."""
    city_a = City("A", 0.0, 0.0, 0)
    city_b = City("B", 0.0, 1.0, 1)
    city_c = City("C", 0.0, 2.0, 2)
    city_d = City("D", 0.0, 3.0, 3)
    map_data = Map(
        [city_a, city_b, city_c, city_d],
        {
            city_a: {city_b: 1.0, city_c: 1.0},
            city_b: {city_d: 1.0},
        },
    )
    algorithm = AStarSearch(zero_heuristic)

    path = algorithm.solve(map_data, city_a, city_d)

    assert [node.city for node in path] == [city_a, city_b, city_d]
    assert algorithm.metrics.generated_nodes == 4
    assert algorithm.metrics.expanded_nodes == 3
    assert algorithm.metrics.generated_order == [city_a, city_b, city_c, city_d]
    assert algorithm.metrics.expanded_order == [city_a, city_b, city_c]


def test_bidirectional_bfs_counts_work_from_both_directions():
    """Bidirectional BFS must combine generation and expansion events."""
    city_a = City("A", 0.0, 0.0, 0)
    city_b = City("B", 0.0, 1.0, 1)
    city_c = City("C", 0.0, 2.0, 2)
    city_d = City("D", 0.0, 3.0, 3)
    map_data = Map(
        [city_a, city_b, city_c, city_d],
        {
            city_a: {city_b: 1.0},
            city_b: {city_c: 1.0},
            city_c: {city_d: 1.0},
        },
    )
    algorithm = BidirectionalBFS()

    path = algorithm.solve(map_data, city_a, city_d)

    assert [node.city for node in path] == [city_a, city_b, city_c, city_d]
    assert algorithm.metrics.generated_nodes == 5
    assert algorithm.metrics.expanded_nodes == 3
    assert algorithm.metrics.generated_order == [
        city_a,
        city_d,
        city_b,
        city_c,
        city_c,
    ]
    assert algorithm.metrics.expanded_order == [city_a, city_d, city_b]


def test_time_metrics_are_reset_before_each_search():
    """A second solve call must not retain counters or orders from the first."""
    city_a = City("A", 0.0, 0.0, 0)
    city_b = City("B", 0.0, 1.0, 1)
    connected_map = Map(
        [city_a, city_b],
        {city_a: {city_b: 1.0}},
    )
    single_city_map = Map([city_a], {})
    algorithms = [
        IterativeDeepeningDFS(max_depth=1),
        AStarSearch(zero_heuristic),
        BidirectionalBFS(),
    ]

    for algorithm in algorithms:
        algorithm.solve(connected_map, city_a, city_b)
        assert algorithm.metrics.generated_nodes > 1

        algorithm.solve(single_city_map, city_a, city_a)

        assert algorithm.metrics.generated_nodes == 1
        assert algorithm.metrics.expanded_nodes == 0
        assert algorithm.metrics.generated_order == [city_a]
        assert algorithm.metrics.expanded_order == []
