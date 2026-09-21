"""Tests for the search algorithms' space-complexity metric."""

from src.map_generation.models import City, Map
from src.search_algorithms.a_star import AStarSearch
from src.search_algorithms.base import Node
from src.search_algorithms.bidirectional_bfs import BidirectionalBFS
from src.search_algorithms.id_dfs import IterativeDeepeningDFS
from src.statistic_calculations.search_metrics import SearchMetrics


def zero_heuristic(_city: City, _goal: City) -> float:
    """Return zero so that A* has deterministic uniform-cost behaviour."""
    return 0.0


def test_search_metrics_retains_the_highest_observed_storage():
    """A smaller later observation must not reduce the recorded peak."""
    metrics = SearchMetrics()

    metrics.observe_storage(3)
    metrics.observe_storage(2)
    metrics.observe_storage(5)
    metrics.observe_storage(4)

    assert metrics.max_stored_nodes == 5


def test_storage_count_deduplicates_shared_ancestors_not_nodes():
    """Shared parents count once, while distinct child nodes count separately."""
    city_a = City("A", 0.0, 0.0, 0)
    city_b = City("B", 0.0, 1.0, 1)
    root = Node(city_a)
    first_child = Node(city_b, parent=root, depth=1)
    second_child = Node(city_b, parent=root, depth=1)
    algorithm = AStarSearch(zero_heuristic)

    algorithm._observe_stored_nodes(
        (first_child, second_child, first_child),
    )

    assert algorithm.metrics.max_stored_nodes == 3


def test_iddfs_counts_current_path_and_unexpanded_siblings():
    """ID-DFS storage must include ancestors and pending sibling branches."""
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

    algorithm.solve(map_data, city_a, city_e)

    assert algorithm.metrics.max_stored_nodes == 5


def test_a_star_counts_frontier_nodes_and_their_ancestors():
    """A* storage must include parent paths retained by frontier nodes."""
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

    algorithm.solve(map_data, city_a, city_d)

    assert algorithm.metrics.max_stored_nodes == 4


def test_bidirectional_bfs_counts_nodes_retained_by_both_searches():
    """Nodes representing the meeting city in opposite searches are distinct."""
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

    algorithm.solve(map_data, city_a, city_d)

    assert algorithm.metrics.max_stored_nodes == 5


def test_space_metric_is_reset_before_each_search():
    """A second solve call must not retain the previous search's peak."""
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
        assert algorithm.metrics.max_stored_nodes > 1

        algorithm.solve(single_city_map, city_a, city_a)

        assert algorithm.metrics.max_stored_nodes == 1
