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
To run the project, execute the following command in the terminal:
```bash
python main.py
```

