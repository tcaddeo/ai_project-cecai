import random
from collections import deque

import pytest

from scripts.generate_benchmark_map import generate_benchmark_map
from src.map_generation.models import Map
from src.statistic_calculations.tree_benchmark import (
    build_tree_test_set,
    print_tree_benchmark,
    run_tree_benchmark,
)


@pytest.fixture
def tree_map(tmp_path):
    folder, _ = generate_benchmark_map(2, 4, tmp_path)
    map_data = Map([], {})
    map_data.load_map(folder / "cities.txt", folder / "streets.json")
    return map_data


def test_pairs_have_exact_depth_and_are_distinct(tree_map):
    distances = {tree_map.cities[0]: 0}
    frontier = deque([tree_map.cities[0]])
    while frontier:
        city = frontier.popleft()
        for neighbor in tree_map.streets.get(city, {}):
            if neighbor not in distances:
                distances[neighbor] = distances[city] + 1
                frontier.append(neighbor)
    for depth in (1, 2, 4):
        pairs = build_tree_test_set(tree_map, 2, 4, depth, 30, random.Random(42))
        assert len(pairs) == min(30, 2 ** depth)
        assert len(set(pairs)) == len(pairs)
        assert all(start == tree_map.cities[0] for start, _ in pairs)
        assert all(distances[goal] == depth for _, goal in pairs)
        assert pairs == build_tree_test_set(tree_map, 2, 4, depth, 30, random.Random(42))


@pytest.mark.parametrize(
    ("branching_factor", "tree_depth", "target_depth", "num_tests"),
    [(0, 4, 1, 1), (2, -1, 1, 1), (2, 4, 0, 1), (2, 4, 5, 1), (2, 4, 2, 0)],
)
def test_invalid_arguments(tree_map, branching_factor, tree_depth, target_depth, num_tests):
    with pytest.raises(ValueError):
        build_tree_test_set(
            tree_map, branching_factor, tree_depth, target_depth, num_tests, random.Random(42)
        )


def test_benchmark_collects_and_prints_all_algorithms(tree_map, capsys):
    results = run_tree_benchmark(tree_map, 2, 4, [1, 3], 3, random.Random(42))
    for depth, count in ((1, 2), (3, 3)):
        assert len(results[depth]["pairs"]) == count
        for key in ("a_star", "id_dfs", "bi_bfs"):
            assert len(results[depth][key]) == count
            assert all(m["generated"] > 0 and m["max_stored"] > 0 for m in results[depth][key])
    print_tree_benchmark(results)
    output = capsys.readouterr().out
    assert "aggregated metrics" in output
    assert "test cases by depth" in output
    assert all(name in output for name in ("A*", "ID-DFS", "Bi-BFS", "City_0"))


def test_benchmark_rejects_failed_search(tree_map, monkeypatch):
    monkeypatch.setattr("src.statistic_calculations.tree_benchmark.AStarSearch.solve", lambda *args: None)
    with pytest.raises(RuntimeError, match="invalid path"):
        run_tree_benchmark(tree_map, 2, 4, [1], 1, random.Random(42))


def test_depth_eleven_benchmark(tmp_path):
    folder, _ = generate_benchmark_map(2, 11, tmp_path)
    map_data = Map([], {})
    map_data.load_map(folder / "cities.txt", folder / "streets.json")
    results = run_tree_benchmark(map_data, 2, 11, [11], 1, random.Random(42))
    assert len(results[11]["pairs"]) == 1
    assert all(len(results[11][key]) == 1 for key in ("a_star", "id_dfs", "bi_bfs"))
