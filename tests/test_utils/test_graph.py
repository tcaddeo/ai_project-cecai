import pytest
from random import randint
import numpy as np

from src.utils.graph import generate_node_degrees, is_connected, is_close
from src.map_generation.models import City
from src.utils.haversine_distance import haversine_distance


class TestGraphUtils:
    """
    Class to test the functionalities of the graph module.
    """
    def setup_method(self):
        self.city_a = City(name="A", latitude=0, longitude=0, index=0)
        self.city_b = City(name="B", latitude=15, longitude=20, index=1)
        self.city_c = City(name="C", latitude=30, longitude=40, index=2)
        self.streets = {self.city_a: {self.city_b: 10}, self.city_b: {self.city_a: 10}}

    def teardown_method(self):
        # Explicitly delete objects (not really necessary for simple tests)
        del self.city_a
        del self.city_b
        del self.city_c
        del self.streets

    def test_generate_node_degrees(self):
        """
        Test that the degree generation function correctly generates degrees consistent with the given parameters.
        Most degrees should be within bounds; one may be off by 1 if needed to ensure even sum.
        """
        allowed_average_variation = 0.75

        target_average = randint(5, 10)
        allowed_deviation = max(0, target_average - randint(2, 10))
        number_of_nodes = target_average + allowed_deviation + randint(10, 50)
        degrees = generate_node_degrees(number_of_nodes, target_average, allowed_deviation)
        assert np.shape(degrees) == (number_of_nodes, ) # Flat array
        assert abs(np.mean(degrees) - target_average) < allowed_average_variation, "The mean of the generated degrees should be close to the target average."
        # Allow at most one value to be off by 1 (for even sum parity)
        out_of_bounds = np.sum((degrees < target_average - allowed_deviation) | (degrees > target_average + allowed_deviation))
        assert out_of_bounds <= 1, f"At most 1 degree should be outside bounds, got {out_of_bounds}"
        assert np.sum(degrees) % 2 == 0, "The sum of the generated degrees should be even, as it represents the total number of connections in the graph and each connection contributes to the degree of two nodes."

    def test_generate_node_degrees_increment_branch(self, monkeypatch):
        """
        All values < upper_limit → must trigger +=1 branch.
        """

        target_avg = 3
        allowed_deviation = 1

        # All values below upper_limit and odd sum
        monkeypatch.setattr(
            np.random,
            "normal",
            lambda m, s, n: np.array([3, 3, 3, 3, 3])  # sum = 15 (odd)
        )

        degrees = generate_node_degrees(5, target_avg, allowed_deviation)
        print(degrees)
        # One value must have been incremented to 4
        assert 4 in degrees
        assert np.sum(degrees) % 2 == 0

    def test_decrement_branch_with_randint(self, monkeypatch):
        target_avg = 3
        allowed_deviation = 1 # upper_limit = 4
        # Mean = 3 → survives normalization
        # Index 0 will be at upper_limit
        monkeypatch.setattr(
            np.random,
            "normal",
            lambda m, s, n: np.array([4, 3, 3, 3, 2])  # sum = 15 (odd)
        )

        # Force index 0 → value = 4 (== upper_limit)
        monkeypatch.setattr(np.random, "randint", lambda low, high: 0)

        degrees = generate_node_degrees(5, target_avg, allowed_deviation)

        assert degrees[0] == 3  # decrement happened
        assert np.sum(degrees) % 2 == 0

    def test_generate_node_degrees_invalid_parameters(self):
        """
        Test that the degree generation function raises ValueError when given invalid parameters.
        """
        with pytest.raises(TypeError):
            generate_node_degrees("invalid", "arg", 3)

        with pytest.raises(ValueError, match="Number of nodes must be at least 2."):
            generate_node_degrees(1,5,2)

        with pytest.raises(ValueError, match="Allowed deviation must be non-negative."):
            generate_node_degrees(5,5, -2)

        with pytest.raises(ValueError, match="Target average must be at least 1."):
            generate_node_degrees(5, 0, 1)

        with pytest.raises(ValueError, match="Target average minus allowed deviation must be at least 1."):
            generate_node_degrees(5, 1, 1)

        with pytest.raises(ValueError, match="Target average plus allowed deviation must be less than the number of nodes minus 1, as a node cannot have more connections than the total number of other nodes in the graph."):
            generate_node_degrees(5, 4, 2)

    def test_is_connected(self):
        """
        Test that the is_connected function correctly identifies whether two cities are connected by a street in the graph.
        """
        assert is_connected(self.streets, self.city_a, self.city_b) == True, "City A and city B are connected by a street."
        assert is_connected(self.streets, self.city_a, self.city_c) == False, "City A and city C are not connected by a street."


    def test_is_close(self):
        """
        Test that the is_close function correctly identifies whether the distance between two cities is below a specified minimum distance.
        """
        with pytest.raises(ValueError, match="Minimum distance must be a positive number."):
            is_close(self.streets, self.city_a, self.city_b, -20)
        print(self.city_a.longitude, self.city_a.latitude)
        print(self.city_b.longitude, self.city_b.latitude)
        distance = haversine_distance(self.city_a.longitude, self.city_a.latitude, self.city_b.longitude, self.city_b.latitude)
        print(distance)
        assert is_close(self.streets, self.city_a, self.city_b, distance+1) == True, "The distance between city A and city B is greater than the minimum distance threshold."
        assert is_close(self.streets, self.city_a, self.city_b, distance-1) == False, "The distance between city A and city B is less than the minimum distance threshold."