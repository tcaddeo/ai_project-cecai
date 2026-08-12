from src.map_generation.models import City, Map
from src.search_algorithms.base import Node, SearchAlgorithm
from src.search_algorithms.bidirectional_bfs import BidirectionalBFS


class TestBidirectionalBFSInitialization:
    """Test cases for BidirectionalBFS initialization and inheritance."""

    def test_init(self):
        """Test that BidirectionalBFS implements SearchAlgorithm."""
        algorithm = BidirectionalBFS()

        assert isinstance(algorithm, SearchAlgorithm)


class TestBidirectionalBFSEnqueue:
    """Test cases for the BFS frontier ordering policy."""

    def test_enqueue_fifo_behavior(self):
        """Test that nodes are appended to the end of the frontier."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        node_a = Node(city_a)
        node_b = Node(city_b)
        algorithm = BidirectionalBFS()
        algorithm.frontier = []

        algorithm._enqueue(node_a)
        algorithm._enqueue(node_b)

        assert algorithm.frontier == [node_a, node_b]


class TestReverseStreets:
    """Test cases for construction of the reverse adjacency dictionary."""

    def test_reverse_streets_reverses_directed_edges(self):
        """Test that every A -> B street becomes B -> A."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 4.0},
                city_b: {city_c: 7.0},
            },
        )
        algorithm = BidirectionalBFS()

        reversed_streets = algorithm._reverse_streets(map_data)

        assert reversed_streets == {
            city_a: {},
            city_b: {city_a: 4.0},
            city_c: {city_b: 7.0},
        }


class TestJoinPaths:
    """Test cases for joining the two partial search paths."""

    def test_join_paths_removes_duplicate_meeting_city(self):
        """Test that the meeting city appears once in the final path."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        forward_node = Node(city_b, parent=Node(city_a), depth=1)
        backward_node = Node(city_b, parent=Node(city_c), depth=1)
        algorithm = BidirectionalBFS()

        path = algorithm._join_paths(forward_node, backward_node)

        assert [node.city for node in path] == [city_a, city_b, city_c]


class TestExpandLevel:
    """Test cases for expansion of one bidirectional BFS level."""

    def test_expand_level_skips_already_visited_city(self):
        """Test that an already visited neighbor is not enqueued again."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        node_a = Node(city_a)
        node_b = Node(city_b)
        frontier = [node_a]
        visited = {city_a: node_a, city_b: node_b}
        algorithm = BidirectionalBFS()

        meeting = algorithm._expand_level(
            streets={city_a: {city_b: 1.0}},
            frontier=frontier,
            visited=visited,
            opposite_visited={},
        )

        assert meeting is None
        assert frontier == []
        assert visited == {city_a: node_a, city_b: node_b}


class TestBidirectionalBFSSolve:
    """Test cases for the BidirectionalBFS solve method."""

    def test_solve_goal_is_start(self):
        """Test finding a path when the starting city is the goal."""
        start = City("A", 0.0, 0.0, 0)
        map_data = Map([start], {})
        algorithm = BidirectionalBFS()

        path = algorithm.solve(map_data, start, start)

        assert [node.city for node in path] == [start]

    def test_solve_direct_path(self):
        """Test finding a direct path between two cities."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        map_data = Map(
            [city_a, city_b],
            {city_a: {city_b: 1.0}},
        )
        algorithm = BidirectionalBFS()

        path = algorithm.solve(map_data, city_a, city_b)

        assert [node.city for node in path] == [city_a, city_b]

    def test_solve_multi_hop_path(self):
        """Test joining searches across a path containing several streets."""
        cities = [City(f"City{i}", 0.0, float(i), i) for i in range(5)]
        streets = {
            cities[index]: {cities[index + 1]: 1.0}
            for index in range(len(cities) - 1)
        }
        map_data = Map(cities, streets)
        algorithm = BidirectionalBFS()

        path = algorithm.solve(map_data, cities[0], cities[4])

        assert [node.city for node in path] == cities

    def test_solve_returns_none_when_no_path_exists(self):
        """Test returning None when start and goal are disconnected."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {city_a: {city_b: 1.0}},
        )
        algorithm = BidirectionalBFS()

        path = algorithm.solve(map_data, city_a, city_c)

        assert path is None

    def test_solve_returns_none_for_city_outside_map(self):
        """Test returning None when start or goal is outside the map."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        outside_city = City("Outside", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b],
            {city_a: {city_b: 1.0}},
        )
        algorithm = BidirectionalBFS()

        assert algorithm.solve(map_data, outside_city, city_b) is None
        assert algorithm.solve(map_data, city_a, outside_city) is None

    def test_solve_with_cycle_prevents_infinite_loop(self):
        """Test that visited cities prevent repeated traversal of a cycle."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 1.0},
                city_b: {city_a: 1.0, city_c: 1.0},
                city_c: {city_b: 1.0},
            },
        )
        algorithm = BidirectionalBFS()

        path = algorithm.solve(map_data, city_a, city_c)

        assert [node.city for node in path] == [city_a, city_b, city_c]

    def test_solve_directed_path_uses_incoming_edges_from_goal(self):
        """Test bidirectional search on a graph with directed streets."""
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

        path = algorithm.solve(map_data, city_a, city_d)

        assert [node.city for node in path] == [city_a, city_b, city_c, city_d]

    def test_solve_multiple_calls_reset_frontier(self):
        """Test that consecutive searches do not share frontier state."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 1.0},
                city_b: {city_c: 1.0},
            },
        )
        algorithm = BidirectionalBFS()

        first_path = algorithm.solve(map_data, city_a, city_b)
        second_path = algorithm.solve(map_data, city_a, city_c)

        assert [node.city for node in first_path] == [city_a, city_b]
        assert [node.city for node in second_path] == [city_a, city_b, city_c]


class TestBidirectionalBFSOptimality:
    """Test cases verifying the minimum-depth property of BFS."""

    def test_solve_finds_shallower_path_first(self):
        """Test choosing a direct path over a cheaper multi-hop path."""
        city_a = City("A", 0.0, 0.0, 0)
        city_b = City("B", 0.0, 1.0, 1)
        city_c = City("C", 0.0, 2.0, 2)
        map_data = Map(
            [city_a, city_b, city_c],
            {
                city_a: {city_b: 1.0, city_c: 100.0},
                city_b: {city_c: 1.0},
            },
        )
        algorithm = BidirectionalBFS()

        path = algorithm.solve(map_data, city_a, city_c)

        assert [node.city for node in path] == [city_a, city_c]
        assert len(path) == 2
