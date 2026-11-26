"""Benchmark searches from the root of a generated full tree."""

import random

from src.map_generation.models import City, Map
from src.search_algorithms.a_star import AStarSearch
from src.search_algorithms.bidirectional_bfs import BidirectionalBFS
from src.search_algorithms.id_dfs import IterativeDeepeningDFS


def build_tree_test_set(
    map_data: Map,
    branching_factor: int,
    tree_depth: int,
    target_depth: int,
    num_tests: int,
    rng: random.Random,
) -> list[tuple[City, City]]:
    """Sample distinct nodes at an exact depth using breadth-first city indices."""
    if branching_factor < 1 or tree_depth < 0:
        raise ValueError("The branching factor must be positive and tree depth non-negative.")
    if not 1 <= target_depth <= tree_depth:
        raise ValueError("The target depth must be between 1 and the tree depth.")
    if num_tests < 1:
        raise ValueError("The number of tests must be at least 1.")

    start = sum(branching_factor ** level for level in range(target_depth))
    count = branching_factor ** target_depth
    if len(map_data.cities) < start + count:
        raise ValueError("The map does not contain all cities at the requested depth.")
    indexes = rng.sample(range(start, start + count), min(num_tests, count))
    return [(map_data.cities[0], map_data.cities[index]) for index in indexes]


def run_tree_benchmark(
    map_data: Map,
    branching_factor: int,
    tree_depth: int,
    testing_depths: list[int],
    num_tests: int,
    rng: random.Random,
) -> dict[int, dict]:
    """Run all three searches on the same sampled root-to-node pairs."""
    results = {}
    for depth in testing_depths:
        pairs = build_tree_test_set(
            map_data, branching_factor, tree_depth, depth, num_tests, rng
        )
        print(f"[+] Tree benchmark: depth {depth}, {len(pairs)} cases", flush=True)
        data = {"pairs": pairs, "a_star": [], "id_dfs": [], "bi_bfs": []}
        for start, goal in pairs:
            algorithms = (
                ("a_star", AStarSearch()),
                ("id_dfs", IterativeDeepeningDFS(max_depth=depth)),
                ("bi_bfs", BidirectionalBFS()),
            )
            for name, algorithm in algorithms:
                solution = algorithm.solve(map_data, start, goal)
                if (
                    solution is None
                    or solution[0].city != start
                    or solution[-1].city != goal
                    or len(solution) - 1 != depth
                ):
                    raise RuntimeError(
                        f"{name} returned an invalid path for {start.name} -> {goal.name}."
                    )
                metrics = algorithm.metrics
                data[name].append({
                    "generated": metrics.generated_nodes,
                    "expanded": metrics.expanded_nodes,
                    "max_stored": metrics.max_stored_nodes,
                })
        results[depth] = data
    return results


def print_tree_benchmark(results: dict[int, dict]) -> None:
    """Print averages and the sampled pairs for the tree benchmark."""
    print("\n[+] Tree benchmark: aggregated metrics by depth\n")
    print(f"{'Depth':<8} {'Seq':<6} {'Algorithm':<10} {'Avg Generated':<18} {'Avg Expanded':<18} {'Avg Max Stored':<18}")
    print("-" * 100)
    for depth, data in results.items():
        for index, (key, name) in enumerate(
            (("a_star", "A*"), ("id_dfs", "ID-DFS"), ("bi_bfs", "Bi-BFS"))
        ):
            measurements = data[key]
            avg_generated = sum(m["generated"] for m in measurements) / len(measurements)
            avg_expanded = sum(m["expanded"] for m in measurements) / len(measurements)
            avg_stored = sum(m["max_stored"] for m in measurements) / len(measurements)
            print(
                f"{str(depth) if index == 0 else '':<8} "
                f"{str(len(data['pairs'])) if index == 0 else '':<6} "
                f"{name:<10} {avg_generated:<18.2f} {avg_expanded:<18.2f} {avg_stored:<18.2f}"
            )
        print()
    print("[+] Tree benchmark: test cases by depth\n")
    for depth, data in results.items():
        print(f"======= Depth {depth} =======")
        for index, (start, goal) in enumerate(data["pairs"], start=1):
            print(f"{index:<6} {start.name:<24} {goal.name:<28} {depth}")
        print()
