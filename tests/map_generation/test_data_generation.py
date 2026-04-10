import pytest
from src.map_generation.models import City
from src.map_generation.data_generation import _create_city, generate_cities, _calculate_road_distance
from random import uniform

from src.utils.haversine_distance import haversine_distance


class TestCitiesGeneration:
    """
    Class for testing the city generation functions.
    """

    def test_create_city(self):
        city = City(name="Test City", latitude=10.0, longitude=20.0, index=1)
        assert city == _create_city(name="Test City", latitude=10.0, longitude=20.0, index=1)

    def test_valid_city_generation(self):
        """
        Test generate_cities function to ensure it generates the correct number of cities and that they are within the specified coordinate bounds.
        """
        number_of_cities = 10
        cities = generate_cities(number_of_cities)
        assert len(cities) == number_of_cities
        for city in cities:
            assert -90 <= city.latitude <= 90
            assert -180 <= city.longitude <= 180

    def test_city_generation_invalid_parameters(self):
        """
        Test generate_cities with invalid parameters.
        """
        with pytest.raises(TypeError):
            generate_cities("invalid_argument")

        with pytest.raises(ValueError):
            generate_cities(-20)

class TestStreetsGeneration:
    """
    Class for testing the street generation functions.
    """

    def setup_method(self):
        """
        Generate mock data for testing streets functions.
        """
        self.city_a = City("City_A", 10.0, 10.0, 0)
        self.city_b = City("City_B", 25.0, 25.0, 0)
        number_of_cities = 100
        self.cities = []
        for i in range(number_of_cities):
            name = f"Test-City_{i}"
            latitude = uniform(-90, 90)
            longitude = uniform(-180, 180)
            city = City(name=name, latitude=latitude, longitude=longitude, index=i)
            self.cities.append(city)

    def test_calculate_road_distance(self):
        """
        Test calculate_road_distance function.
        """
        minimum_increment = uniform(0.1,0.4)
        maximum_increment = uniform(0.5,0.9)
        distance = _calculate_road_distance(self.city_a, self.city_b, minimum_increment, maximum_increment)
        coords_a = (self.city_a.longitude, self.city_a.latitude)
        coords_b = (self.city_b.longitude, self.city_b.latitude)
        straight_line_distance = haversine_distance(*coords_a, *coords_b)
        road_distance_interval = ((1+minimum_increment)* straight_line_distance, (1+maximum_increment)* straight_line_distance)
        assert road_distance_interval[0] <= distance <= road_distance_interval[1]

    def test_calculate_road_distance_invalid_parameters(self):
        """
        Test calculate_road_distance with invalid parameters.
        """
        with pytest.raises(TypeError):
            _calculate_road_distance("invalid_city_a", self.city_b, 0.1, 0.4)

        with pytest.raises(ValueError):
            _calculate_road_distance(self.city_a, self.city_b, -0.1, 0.4)

    def test_connect_cities(self):
        """
        Test the connect_cities function to ensure it creates a street between two cities with a valid distance.
        """
        pass

    def test_connect_cities_invalid_parameters(self):
        """
        Test connect_cities with invalid parameters.
        """
        pass

    def test_generate_streets(self):
        """
        Test generate_streets function to ensure it generates a valid street map consistent with given parameters.
        """
        pass

    def test_generate_streets_invalid_parameters(self):
        """
        Test generate_streets with invalid parameters.
        """

    def test_generate_map(self):
        """
        Test generate_map function to ensure it generates a valid map with the correct number of cities and streets.
        """
        pass

    def test_generate_map_invalid_parameters(self):
        """
        Test generate_map with invalid parameters.
        """
        pass

