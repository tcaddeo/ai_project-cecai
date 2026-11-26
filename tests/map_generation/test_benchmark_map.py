import json
import pytest

import scripts.generate_benchmark_map as benchmark
from scripts.generate_benchmark_map import generate_benchmark_map, tree_size
from src.map_generation.models import Map
from src.search_algorithms.a_star import AStarSearch, geographic_heuristic
from src.search_algorithms.bidirectional_bfs import BidirectionalBFS
from src.search_algorithms.id_dfs import IterativeDeepeningDFS


@pytest.mark.parametrize(
    ("branching_factor", "depth", "expected"),
    [(1, 0, 1), (1, 4, 5), (2, 3, 15), (3, 8, 9841), (3, 11, 265720)],
)
def test_tree_size(branching_factor, depth, expected):
    assert tree_size(branching_factor, depth, 300_000) == expected


@pytest.mark.parametrize(
    ("branching_factor", "depth", "limit"),
    [(0, 2, 100), (-1, 2, 100), (2, -1, 100), (2, 2, 0), (3, 11, 1000)],
)
def test_invalid_tree_size(branching_factor, depth, limit):
    with pytest.raises(ValueError):
        tree_size(branching_factor, depth, limit)


@pytest.mark.parametrize(("branching_factor", "depth"), [(1, 0), (1, 3), (2, 4), (3, 3)])
def test_tree_round_trips_and_searches(tmp_path, branching_factor, depth):
    folder, reused = generate_benchmark_map(branching_factor, depth, tmp_path)
    assert not reused
    map_data = Map([], {})
    map_data.load_map(folder / "cities.txt", folder / "streets.json")

    cities, streets = map_data.cities, map_data.streets
    size = tree_size(branching_factor, depth, 300_000)
    assert len(cities) == size
    assert [city.name for city in cities] == [f"City_{i}" for i in range(size)]
    with (folder / "cities.txt").open(encoding="utf-8") as file:
        for line in file:
            _, latitude, longitude = line.strip().split(",")
            assert len(latitude.partition(".")[2]) <= 5
            assert len(longitude.partition(".")[2]) <= 5
    for index, city in enumerate(cities):
        expected_neighbors = set(range(
            branching_factor * index + 1,
            min(branching_factor * index + branching_factor + 1, size),
        ))
        if index:
            expected_neighbors.add((index - 1) // branching_factor)
        assert {neighbor.index for neighbor in streets.get(city, {})} == expected_neighbors
        for neighbor, cost in streets.get(city, {}).items():
            distance = geographic_heuristic(city, neighbor)
            assert 1.1 * distance <= cost <= 1.4 * distance + 0.0100001
            assert streets[neighbor][city] == cost
            assert geographic_heuristic(city, neighbor) <= cost

    start, goal = cities[0], cities[-1]
    for algorithm in (AStarSearch(), IterativeDeepeningDFS(depth), BidirectionalBFS()):
        solution = algorithm.solve(map_data, start, goal)
        assert solution is not None
        assert solution[0].city == start and solution[-1].city == goal
        assert len(solution) - 1 == depth
    solution = AStarSearch().solve(map_data, start, goal)
    expected_cost = sum(streets[a.city][b.city] for a, b in zip(solution, solution[1:]))
    assert solution[-1].path_cost == pytest.approx(expected_cost)


def test_costs_vary_and_are_reproducible(tmp_path):
    folder, _ = generate_benchmark_map(3, 3, tmp_path / "first")
    other, _ = generate_benchmark_map(3, 3, tmp_path / "second")
    assert (folder / "streets.json").read_bytes() == (other / "streets.json").read_bytes()
    streets = json.loads((folder / "streets.json").read_text(encoding="utf-8"))
    costs = {cost for neighbors in streets.values() for cost in neighbors.values()}
    assert len(costs) > 1


def test_cache_reuse_and_modified_files(tmp_path):
    folder, _ = generate_benchmark_map(2, 3, tmp_path)
    paths = [folder / "cities.txt", folder / "streets.json", folder / "manifest.json"]
    before = [path.stat().st_mtime_ns for path in paths]
    assert generate_benchmark_map(2, 3, tmp_path) == (folder, True)
    assert [path.stat().st_mtime_ns for path in paths] == before

    paths[0].write_text("modified", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid or has been modified"):
        generate_benchmark_map(2, 3, tmp_path)
    assert paths[0].read_text(encoding="utf-8") == "modified"


def test_incomplete_cache_is_not_overwritten(tmp_path):
    folder = tmp_path / "b2_d3_tree"
    folder.mkdir()
    (folder / "cities.txt").write_text("incomplete", encoding="utf-8")
    with pytest.raises(ValueError, match="Cannot read benchmark map cache"):
        generate_benchmark_map(2, 3, tmp_path)
    assert (folder / "cities.txt").read_text(encoding="utf-8") == "incomplete"


def test_depth_eleven_tree_is_streamed_and_cached(tmp_path):
    folder, reused = generate_benchmark_map(3, 11, tmp_path)
    assert not reused
    with (folder / "cities.txt").open(encoding="utf-8") as cities:
        assert sum(1 for _ in cities) == 265_720
    with (folder / "streets.json").open(encoding="utf-8") as streets:
        assert sum(1 for _ in streets) == 265_722
    assert generate_benchmark_map(3, 11, tmp_path) == (folder, True)


def test_main_creates_and_reuses_map(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(benchmark, "BRANCHING_FACTOR", 3)
    monkeypatch.setattr(benchmark, "DEPTH", 2)
    monkeypatch.setattr(benchmark, "DEFAULT_OUTPUT_DIR", tmp_path)
    benchmark.main()
    assert "Generated benchmark map" in capsys.readouterr().out
    benchmark.main()
    assert "Reused cached benchmark map" in capsys.readouterr().out
    manifest = json.loads((tmp_path / "b3_d2_tree" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["nodes"] == 13


def test_main_reports_oversized_tree(tmp_path, monkeypatch):
    monkeypatch.setattr(benchmark, "BRANCHING_FACTOR", 3)
    monkeypatch.setattr(benchmark, "DEPTH", 11)
    monkeypatch.setattr(benchmark, "DEFAULT_OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(benchmark, "DEFAULT_MAX_NODES", 100)
    with pytest.raises(ValueError, match="exceeds the limit"):
        benchmark.main()
    assert not list(tmp_path.iterdir())
