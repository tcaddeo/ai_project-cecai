"""Generate and cache a full b-ary tree in the project's map format."""

import hashlib
import json
import math
import random
import tempfile
from bisect import bisect_right
from pathlib import Path

from src.utils.haversine_distance import haversine_distance


# Edit these values before running the script.
BRANCHING_FACTOR = 2
DEPTH = 15
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "benchmark"
DEFAULT_MAX_NODES = 300_000
COST_SEED = 42


def tree_size(branching_factor: int, depth: int, max_nodes: int) -> int:
    """Count nodes, rejecting trees larger than the configured safety limit."""
    if branching_factor < 1:
        raise ValueError("The branching factor must be at least 1.")
    if depth < 0:
        raise ValueError("The depth must be non-negative.")
    if max_nodes < 1:
        raise ValueError("The maximum node count must be at least 1.")

    total = level_size = 1
    for _ in range(depth):
        level_size *= branching_factor
        total += level_size
        if total > max_nodes:
            raise ValueError(
                f"The tree exceeds the limit of {max_nodes:,} nodes. "
                "Increase DEFAULT_MAX_NODES only if you have enough memory and disk space."
            )
    return total


def file_hash(path: Path) -> str:
    """Return a SHA-256 digest without loading the file into memory."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_cache(folder: Path, branching_factor: int, depth: int, size: int) -> None:
    """Reject incomplete, modified, or incompatible cached maps."""
    try:
        with (folder / "manifest.json").open(encoding="utf-8") as file:
            manifest = json.load(file)
        expected = {
            "cost_seed": COST_SEED,
            "branching_factor": branching_factor,
            "depth": depth,
            "nodes": size,
            "cities_sha256": file_hash(folder / "cities.txt"),
            "streets_sha256": file_hash(folder / "streets.json"),
        }
    except (OSError, ValueError) as exc:
        raise ValueError(f"Cannot read benchmark map cache at {folder}: {exc}") from exc
    if manifest != expected:
        raise ValueError(f"Benchmark map cache at {folder} is invalid or has been modified.")


def write_tree(folder: Path, branching_factor: int, depth: int, size: int) -> None:
    """Stream breadth-first indexed cities and their weighted undirected streets."""
    level_starts = []
    start, width = 0, 1
    for _ in range(depth + 1):
        level_starts.append(start)
        start += width
        width *= branching_factor

    def coordinates(index: int) -> tuple[float, float]:
        level = bisect_right(level_starts, index) - 1
        start = level_starts[level]
        width = (level_starts[level + 1] if level < depth else size) - start
        latitude = 44.0 + 4.0 * level / max(depth, 1)
        longitude = -5.0 + 10.0 * (index - start + 0.5) / width
        return round(latitude, 5), round(longitude, 5)

    def road_cost(parent: int, child: int, rng: random.Random) -> float:
        parent_lat, parent_lon = coordinates(parent)
        child_lat, child_lon = coordinates(child)
        distance = haversine_distance(parent_lat, parent_lon, child_lat, child_lon)
        # Round upwards so the edge always costs at least its geographic distance.
        return math.ceil(distance * rng.uniform(1.1, 1.4) * 100) / 100

    with (folder / "cities.txt").open("w", encoding="utf-8", newline="\n") as cities:
        for index in range(size):
            latitude, longitude = coordinates(index)
            cities.write(f"City_{index},{latitude},{longitude}\n")

    # Children are visited in index order in both streams, so both directions
    # of each edge receive the same cost without retaining all weights in memory.
    parent_costs = random.Random(COST_SEED)
    child_costs = random.Random(COST_SEED)
    with (folder / "streets.json").open("w", encoding="utf-8", newline="\n") as streets:
        streets.write("{\n")
        for index in range(size):
            neighbors = {}
            if index:
                parent = (index - 1) // branching_factor
                neighbors[str(parent)] = road_cost(parent, index, parent_costs)
            first_child = branching_factor * index + 1
            for child in range(first_child, min(first_child + branching_factor, size)):
                neighbors[str(child)] = road_cost(index, child, child_costs)
            separator = "," if index + 1 < size else ""
            streets.write(f'  "{index}": {json.dumps(neighbors)}{separator}\n')
        streets.write("}\n")


def generate_benchmark_map(
    branching_factor: int,
    depth: int,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    max_nodes: int = DEFAULT_MAX_NODES,
) -> tuple[Path, bool]:
    """Return the map folder and whether a validated cached map was reused."""
    size = tree_size(branching_factor, depth, max_nodes)
    output_dir = Path(output_dir)
    folder = output_dir / f"b{branching_factor}_d{depth}_tree"
    if folder.exists():
        validate_cache(folder, branching_factor, depth, size)
        return folder, True

    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".benchmark-", dir=output_dir) as temporary:
        staging = Path(temporary)
        write_tree(staging, branching_factor, depth, size)
        manifest = {
            "cost_seed": COST_SEED,
            "branching_factor": branching_factor,
            "depth": depth,
            "nodes": size,
            "cities_sha256": file_hash(staging / "cities.txt"),
            "streets_sha256": file_hash(staging / "streets.json"),
        }
        with (staging / "manifest.json").open("w", encoding="utf-8") as file:
            json.dump(manifest, file, indent=2)
            file.write("\n")
        staging.rename(folder)
    return folder, False


def main() -> None:
    folder, reused = generate_benchmark_map(
        BRANCHING_FACTOR, DEPTH, DEFAULT_OUTPUT_DIR, DEFAULT_MAX_NODES
    )
    print(f"{'Reused cached' if reused else 'Generated'} benchmark map: {folder}")
    print(f"Cities: {folder / 'cities.txt'}")
    print(f"Streets: {folder / 'streets.json'}")


if __name__ == "__main__":
    main()
