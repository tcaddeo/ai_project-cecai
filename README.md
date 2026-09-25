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

