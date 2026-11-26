"""Persist benchmark results and their individual measurements."""

import json
import statistics
import uuid
from datetime import datetime, timezone
from pathlib import Path


ALGORITHMS = ("a_star", "id_dfs", "bi_bfs")
METRICS = ("generated", "expanded", "max_stored")
ALGORITHM_NAMES = {"a_star": "A*", "id_dfs": "ID-DFS", "bi_bfs": "Bi-BFS"}


def save_text_report(json_path: Path) -> Path:
    """Create a human-readable report from a saved JSON report."""
    json_path = Path(json_path)
    with json_path.open(encoding="utf-8") as file:
        report = json.load(file)

    lines = [
        "BENCHMARK REPORT",
        f"Created (UTC): {report['created_at_utc']}",
        "",
        "SETTINGS",
    ]
    for key, value in report["metadata"].items():
        lines.append(f"{key}: {value}")

    lines.extend(["", "Measurements are node counts, not time or bytes."])
    for depth, data in report["depths"].items():
        lines.extend([
            "",
            f"DEPTH {depth} - {data['sample_count']} cases",
            "",
            f"{'Algorithm':<10} {'Metric':<12} {'Mean':>12} {'Median':>12} {'Min':>10} {'Max':>10}",
            "-" * 70,
        ])
        for algorithm in ALGORITHMS:
            for metric in METRICS:
                stats = data["summary"][algorithm][metric]
                lines.append(
                    f"{ALGORITHM_NAMES[algorithm]:<10} {metric:<12} "
                    f"{stats['mean']:>12.2f} {stats['median']:>12.2f} "
                    f"{stats['min']:>10} {stats['max']:>10}"
                )
        lines.extend(["", "INDIVIDUAL CASES"])
        for index, case in enumerate(data["cases"], 1):
            start, goal = case["start"], case["goal"]
            lines.append(
                f"\n{index}. {start['name']} (index {start['index']}) -> "
                f"{goal['name']} (index {goal['index']})"
            )
            for algorithm in ALGORITHMS:
                measurements = case["measurements"][algorithm]
                lines.append(
                    f"  {ALGORITHM_NAMES[algorithm]:<8} "
                    f"generated={measurements['generated']}, "
                    f"expanded={measurements['expanded']}, "
                    f"max_stored={measurements['max_stored']}"
                )

    path = json_path.with_suffix(".txt")
    with path.open("x", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    return path


def save_benchmark_report(
    results: dict,
    metadata: dict,
    output_dir: Path,
) -> Path:
    """Save a JSON report without overwriting reports from previous runs."""
    depths = {}
    for depth, data in results.items():
        pairs = data["pairs"]
        if not pairs or any(len(data[algorithm]) != len(pairs) for algorithm in ALGORITHMS):
            raise ValueError(f"Incomplete benchmark results at depth {depth}.")

        cases = []
        for index, pair in enumerate(pairs):
            if isinstance(pair, dict):
                start = {"name": pair["start"], "index": pair["start_index"]}
                goal = {"name": pair["goal"], "index": pair["goal_index"]}
            else:
                start_city, goal_city = pair
                start = {"name": start_city.name, "index": start_city.index}
                goal = {"name": goal_city.name, "index": goal_city.index}
            cases.append({
                "start": start,
                "goal": goal,
                "measurements": {
                    algorithm: data[algorithm][index] for algorithm in ALGORITHMS
                },
            })

        summary = {}
        for algorithm in ALGORITHMS:
            summary[algorithm] = {}
            for metric in METRICS:
                values = [measurement[metric] for measurement in data[algorithm]]
                summary[algorithm][metric] = {
                    "mean": statistics.mean(values),
                    "median": statistics.median(values),
                    "min": min(values),
                    "max": max(values),
                }
        depths[str(depth)] = {"sample_count": len(pairs), "summary": summary, "cases": cases}

    now = datetime.now(timezone.utc)
    report = {"created_at_utc": now.isoformat(), "metadata": metadata, "depths": depths}
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"benchmark_{now.strftime('%Y%m%dT%H%M%SZ')}_{uuid.uuid4().hex}.json"
    path = output_dir / filename
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
        file.write("\n")
    save_text_report(path)
    return path
