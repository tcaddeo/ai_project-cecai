import json
import random

import pytest

from scripts.generate_benchmark_map import generate_benchmark_map
from src.map_generation.models import Map
from src.statistic_calculations.benchmark_report import save_benchmark_report, save_text_report
from src.statistic_calculations.tree_benchmark import run_tree_benchmark


def test_report_preserves_real_tree_results(tmp_path):
    folder, _ = generate_benchmark_map(2, 3, tmp_path / "maps")
    map_data = Map([], {})
    map_data.load_map(folder / "cities.txt", folder / "streets.json")
    results = run_tree_benchmark(map_data, 2, 3, [2, 3], 3, random.Random(42))
    metadata = {"map": "tree", "random_seed": 42}
    path = save_benchmark_report(results, metadata, tmp_path / "reports")
    report = json.loads(path.read_text(encoding="utf-8"))
    text = path.with_suffix(".txt").read_text(encoding="utf-8")
    assert report["metadata"] == metadata
    assert "DEPTH 2 - 3 cases" in text
    assert "DEPTH 3 - 3 cases" in text
    assert all(algorithm in text for algorithm in ("A*", "ID-DFS", "Bi-BFS"))
    for depth, data in results.items():
        saved = report["depths"][str(depth)]
        assert saved["sample_count"] == len(data["pairs"])
        for i, (start, goal) in enumerate(data["pairs"]):
            assert f"{start.name} (index {start.index}) -> {goal.name} (index {goal.index})" in text
            assert saved["cases"][i]["start"] == {"name": start.name, "index": start.index}
            assert saved["cases"][i]["goal"] == {"name": goal.name, "index": goal.index}
            for algorithm in ("a_star", "id_dfs", "bi_bfs"):
                assert saved["cases"][i]["measurements"][algorithm] == data[algorithm][i]
        for algorithm in ("a_star", "id_dfs", "bi_bfs"):
            values = [entry["generated"] for entry in data[algorithm]]
            summary = saved["summary"][algorithm]["generated"]
            assert summary["mean"] == pytest.approx(sum(values) / len(values))
            assert summary["min"] == min(values)
            assert summary["max"] == max(values)

    second_path = save_benchmark_report(results, metadata, tmp_path / "reports")
    assert second_path != path
    assert json.loads(path.read_text(encoding="utf-8")) == report
    assert second_path.with_suffix(".txt").exists()


def test_report_supports_france_pairs_and_unicode(tmp_path):
    metrics = [
        {"generated": 2, "expanded": 1, "max_stored": 2},
        {"generated": 8, "expanded": 3, "max_stored": 5},
    ]
    results = {3: {
        "pairs": [
            {"start": "Paris", "start_index": 0, "goal": "Évreux", "goal_index": 1},
            {"start": "Paris", "start_index": 0, "goal": "Lyon", "goal_index": 2},
        ],
        "a_star": metrics, "id_dfs": metrics, "bi_bfs": metrics,
    }}
    path = save_benchmark_report(results, {"map": "france"}, tmp_path)
    report = json.loads(path.read_text(encoding="utf-8"))
    text = path.with_suffix(".txt").read_text(encoding="utf-8")
    assert "Évreux (index 1)" in text
    assert "generated=8, expanded=3, max_stored=5" in text
    assert "5.00" in text
    assert report["depths"]["3"]["cases"][0]["goal"] == {"name": "Évreux", "index": 1}
    assert report["depths"]["3"]["summary"]["a_star"]["generated"] == {
        "mean": 5, "median": 5, "min": 2, "max": 8,
    }


def test_convert_existing_json_and_prevent_overwrite(tmp_path):
    results = {1: {
        "pairs": [{"start": "A", "start_index": 0, "goal": "B", "goal_index": 1}],
        **{name: [{"generated": 2, "expanded": 1, "max_stored": 2}]
           for name in ("a_star", "id_dfs", "bi_bfs")},
    }}
    path = save_benchmark_report(results, {"map": "france"}, tmp_path)
    text_path = path.with_suffix(".txt")
    original = text_path.read_text(encoding="utf-8")
    with pytest.raises(FileExistsError):
        save_text_report(path)
    assert text_path.read_text(encoding="utf-8") == original
    text_path.unlink()
    assert save_text_report(path) == text_path
    assert text_path.read_text(encoding="utf-8") == original


def test_report_rejects_incomplete_results(tmp_path):
    data = {"pairs": [("start", "goal")], "a_star": [], "id_dfs": [], "bi_bfs": []}
    with pytest.raises(ValueError, match="Incomplete benchmark results"):
        save_benchmark_report({3: data}, {}, tmp_path)
    assert not list(tmp_path.iterdir())
