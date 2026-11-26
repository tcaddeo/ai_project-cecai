# CECAI MsD - Artificial Intelligence Course Project
***Authors: Giulia Casu, Tommaso Caddeo***

## Introduction
This project is part of the Artificial Intelligence course at University of Cagliari.
It consists in the implementation of search tree algorithms, in order to find paths
between two cities in the France map. 
### Algorithms implemented
Informed search algorithms:
- A* Search (Straight line distance heuristic)

Uninformed search algorithms:
- Iterative-Deepening DFS
- Bidirectional BFS

## Usage

### Setup (Conda forge)
1. Clone the repository
2. Create the conda environment and install the dependencies:
```bash 
conda env create -f environment.yml
conda activate ai-project
```

### Setup (pip)
1. Clone the repository
2. Create a virtual environment and install the dependencies:
```bash
conda env create -n ai-project python=3.11
conda activate ai-project
pip install -r requirements.txt
```

### Run the project
The repository already contains the generated France map under `data/FR/map`, so the project can be executed directly:
```bash
python -m scripts.main
```

The program runs A*, Iterative-Deepening DFS and Bidirectional BFS, generates the search visualisations and compares their time and space metrics.
It also runs a separate synthetic-tree benchmark, generating or reusing the
configured tree automatically.

Each completed benchmark writes matching timestamped JSON and readable text reports to
`data/benchmark_reports/`, including the map hashes and settings, sampled pairs,
individual measurements, and mean, median, minimum and maximum by depth and
algorithm. Previous reports are not overwritten. The France report is saved
before the tree benchmark starts. These measurements are node counts, not
elapsed time or memory in bytes.

To make a text report from an existing JSON report without rerunning searches,
run this from the repository root, replacing the path with your report:

```bash
python -c "from src.statistic_calculations.benchmark_report import save_text_report; from pathlib import Path; print(save_text_report(Path(r'data\benchmark_reports\your_report.json')))"
```

The text report is written next to the JSON file and will not overwrite an
existing text report.

### Generate a benchmark tree

Set `BRANCHING_FACTOR` and `DEPTH` (in edges) at the top of
`scripts/generate_benchmark_map.py`, then run:

```bash
python -m scripts.generate_benchmark_map
```

The script writes `cities.txt` and `streets.json` in the same format as the
France map, under `data/benchmark/b<b>_d<d>_tree/` (for example,
`data/benchmark/b2_d15_tree/`). Pass those paths to `Map.load_map`
to use it independently; the France map is not modified. Each city
is named `City_<index>` and indexed in breadth-first order, with `City_0` as
the root. The root is exactly `d` edges from every leaf.

The tree benchmark in `scripts.main` samples distinct goals at each of its
configured `testing_depths`, all starting at the root. It uses up to
`number_of_tests` goals per depth (fewer when that level has fewer nodes),
with a fixed seed. The configured tree `DEPTH` must be at least the largest
testing depth. The depth-`d` goals are leaves only when `d` equals the tree
depth; otherwise they are internal nodes.

Cities are laid out in a synthetic geographic region, with coordinates rounded
to five decimal places. Each undirected street
has a cost in kilometres: its Haversine distance increased by a reproducible
random 10–40%, rounded upward to the nearest 0.01 km. This keeps A*'s
straight-line heuristic admissible and consistent. A* minimises total cost,
whereas BFS minimises hops; on this tree both find the same unique path
between any two cities.

The layout and roads are artificial, not a realistic road network: deep
levels can contain closely spaced cities, and some roads may cross. A leaf
has only one route back toward the root, so the tree does not demonstrate
ideal bidirectional branching.

Maps are cached by `b` and `d` and verified before reuse. Older cached maps
are left untouched in their original directories. An incomplete or
modified cache is reported as an error; remove its specific directory to
regenerate it. Change `DEFAULT_OUTPUT_DIR` to choose another cache directory.
Generation is streamed, but loading and searching a tree still requires memory.
The default limit is 300,000 nodes; `DEFAULT_MAX_NODES` can raise it explicitly.
For example, `b=3`, `d=11` has 265,720 nodes, and searches at that size can
still be slow or memory-intensive.
The benchmark uses the existing search implementations and their metrics
instrumentation, which can make 30 searches at large depths particularly slow.

The generated HTML visualisations are saved under:

```text
scripts/visualisations/
```

### View the generated visualisations

The generated HTML files should be opened through a local web server.

From the project root, run:

```bash
python -m http.server 8000 --directory scripts/visualisations
```

Then open one of the following URLs in a browser:

```text
http://localhost:8000/france_map.html
http://localhost:8000/a_star.html
http://localhost:8000/id_dfs.html
http://localhost:8000/bidirectional_bfs.html
```


### Run the tests

Execute the complete test suite with:

```bash
pytest
```

### Regenerate the France map (optional)

This step is not required because the repository already includes the generated map.

To generate a new map, create a `.env` file in the project root containing a valid GeoNames username:

```text
GEONAMES_USERNAME=your_geonames_username
```

Then run:

```bash
python -m scripts.generate_map_france
```

This command requires an Internet connection and access to the GeoNames API. It downloads the city data and overwrites the generated map files under `data/FR/map`.

Since street generation is random, the newly generated map may differ from the map included in the repository.
