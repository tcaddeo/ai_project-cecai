import pytest
from src.map_generation.models import City, Map
from src.map_generation.data_generation import _create_city, generate_cities, generate_streets, generate_map
from src.map_generation.data_generation import _connect_cities, _calculate_road_distance
from src.map_generation.data_generation import save_map_to_file, save_cities_to_file, save_streets_to_file
from src.utils.haversine_distance import haversine_distance
from random import uniform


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
        number_of_cities = 50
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
        streets = {self.city_a:{}, self.city_b:{}}
        _connect_cities(streets, self.city_a, self.city_b)
        assert self.city_b in streets[self.city_a]
        assert self.city_a in streets[self.city_b]

    def test_connect_cities_invalid_parameters(self):
        """
        Test connect_cities with invalid parameters.
        """
        streets = {self.city_a:{}}

        with pytest.raises(KeyError):
            _connect_cities(streets, self.city_a, self.city_b)

    def test_generate_streets(self):
        """
        Test generate_streets function to ensure it generates a valid street map consistent with given parameters.
        """
        average_connection_per_city = 3
        maximum_deviation = 1
        
        streets = generate_streets(
            cities=self.cities,
            average_connection_per_city=average_connection_per_city,
            maximum_deviation=maximum_deviation
        )
        
        # Verify that streets is a dictionary
        assert isinstance(streets, dict)
        
        # Verify all cities are in the streets dictionary
        assert len(streets) == len(self.cities)
        for city in self.cities:
            assert city in streets
        
        # Verify that streets are bidirectional (if A->B exists, B->A should exist)
        for city, connections in streets.items():
            for target_city, distance in connections.items():
                assert city in streets[target_city]
                assert streets[target_city][city] == distance
        
        # Verify that distances are positive
        for city, connections in streets.items():
            for distance in connections.values():
                assert distance > 0

        # Verify that connection count respects average_connection_per_city with deviation
        # Note: min_connections has +1/-1 tolerance due to adaptive distance mechanism
        min_connections = average_connection_per_city - maximum_deviation
        max_connections = average_connection_per_city + maximum_deviation
        for city, connections in streets.items():
            assert min_connections - 1 <= len(connections) <= max_connections, \
                f"City {city.name} has {len(connections)} connections, expected between {min_connections - 1} and {max_connections}"

        # Verify that no city is connected to itself
        for city, connections in streets.items():
            assert city not in connections, f"City {city.name} is connected to itself"

        # Verify that the total number of street connections is consistent
        # Each street is bidirectional, so total edges should be even
        total_connections = sum(len(connections) for connections in streets.values())
        assert total_connections % 2 == 0, "Total connections should be even (bidirectional streets)"

    def test_generate_streets_with_custom_parameters(self):
        """
        Test generate_streets with custom parameters to ensure they are respected.
        """
        average_connection_per_city = 5
        maximum_deviation = 2

        streets = generate_streets(
            cities=self.cities,
            average_connection_per_city=average_connection_per_city,
            maximum_deviation=maximum_deviation
        )

        # Verify that connection count respects custom parameters
        # Note: min_connections has +1/-1 tolerance due to adaptive distance mechanism
        min_connections = average_connection_per_city - maximum_deviation
        max_connections = average_connection_per_city + maximum_deviation
        for city, connections in streets.items():
            assert min_connections - 1 <= len(connections) <= max_connections, \
                f"City {city.name} has {len(connections)} connections, expected between {min_connections - 1} and {max_connections}"

    def test_generate_streets_invalid_parameters(self):
        """
        Test generate_streets with invalid parameters.
        """
        # Test with None cities
        with pytest.raises(ValueError):
            generate_streets(
                cities=None,
                average_connection_per_city=3
            )
        
        # Test with less than 2 cities
        with pytest.raises(ValueError):
            generate_streets(
                cities=[self.cities[0]],
                average_connection_per_city=3
            )
        
        # Test with empty list
        with pytest.raises(ValueError):
            generate_streets(
                cities=[],
                average_connection_per_city=3
            )

class TestMapGeneration:
    """
    Class to test the map generation functions.
    """
    def setup_method(self):
        """
        Generate mock data for testing map functions.
        """
        self.city_a = City("City_A", 10.0, 10.0, 0)
        self.city_b = City("City_B", 25.0, 25.0, 0)
        number_of_cities = 50
        self.cities = []
        for i in range(number_of_cities):
            name = f"Test-City_{i}"
            latitude = uniform(-90, 90)
            longitude = uniform(-180, 180)
            city = City(name=name, latitude=latitude, longitude=longitude, index=i)
            self.cities.append(city)

    def test_generate_map(self):
        """
        Test generate_map function to ensure it generates a valid map with the correct number of cities and streets.
        """
        streets = generate_streets(
            cities=self.cities,
            average_connection_per_city=3
        )
        
        map_data = generate_map(self.cities, streets)
        
        # Verify map is a Map object
        assert isinstance(map_data, Map)
        
        # Verify the cities and streets are correctly assigned
        assert map_data.cities == self.cities
        assert map_data.streets == streets

    def test_generate_map_invalid_parameters(self):
        """
        Test generate_map with invalid parameters to ensure proper validation.
        """
        # Valid test data
        valid_streets = {city: {} for city in self.cities}
        
        # Test 1: Cities is not a list
        with pytest.raises(TypeError):
            generate_map("not_a_list", valid_streets)
        
        # Test 2: Cities is an empty list
        with pytest.raises(ValueError):
            generate_map([], valid_streets)
        
        # Test 3: Cities list contains non-City objects
        with pytest.raises(TypeError):
            generate_map([self.cities[0], "not_a_city", self.cities[1]], valid_streets)
        
        # Test 4: Streets is not a dictionary
        with pytest.raises(TypeError):
            generate_map(self.cities, "not_a_dict")
        
        # Test 5: Streets has non-City keys
        invalid_streets_keys = {"not_a_city": {}}
        with pytest.raises(TypeError):
            generate_map(self.cities, invalid_streets_keys)
        
        # Test 6: Streets has non-dict values
        invalid_streets_values = {self.cities[0]: "not_a_dict"}
        with pytest.raises(TypeError):
            generate_map([self.cities[0]], invalid_streets_values)
        
        # Test 7: Streets contains invalid neighbor (not a City)
        invalid_streets_neighbor_key = {
            self.cities[0]: {"not_a_city": 100.0}
        }
        with pytest.raises(TypeError):
            generate_map([self.cities[0]], invalid_streets_neighbor_key)
        
        # Test 8: Streets contains invalid distance (not numeric)
        invalid_streets_distance = {
            self.cities[0]: {self.cities[1]: "not_numeric"},
            self.cities[1]: {}
        }
        with pytest.raises(TypeError):
            generate_map([self.cities[0], self.cities[1]], invalid_streets_distance)

class TestMapFileSaving:
    """
    Class to test file saving functions for maps, cities, and streets.
    """

    def setup_method(self):
        """
        Generate mock data for testing file saving functions.
        """
        from pathlib import Path
        import tempfile

        self.temp_dir = Path(tempfile.mkdtemp())

        self.city_a = City("City_A", 10.0, 10.0, 0)
        self.city_b = City("City_B", 25.0, 25.0, 1)
        self.cities = [self.city_a, self.city_b]

        self.streets = {
            self.city_a: {self.city_b: 100.5},
            self.city_b: {self.city_a: 100.5}
        }

        self.map_data = Map(cities=self.cities, streets=self.streets)

    def teardown_method(self):
        """
        Clean up temporary files after each test.
        """
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_save_cities_to_file(self):
        """
        Test save_cities_to_file function to ensure cities are correctly saved to a file.
        """
        file_path = self.temp_dir / "cities.txt"
        save_cities_to_file(self.cities, file_path)

        # Verify file was created
        assert file_path.exists()

        # Verify file contains city data
        with open(file_path, 'r') as f:
            content = f.read()
            assert len(content) > 0
        expected_content = (f"{self.city_a.name},{self.city_a.latitude},{self.city_a.longitude}\n"
                            f"{self.city_b.name},{self.city_b.latitude},{self.city_b.longitude}\n")
        assert content == expected_content

    def test_save_streets_to_file(self):
        """
        Test save_streets_to_file function to ensure streets are correctly saved to a file.
        """
        file_path = self.temp_dir / "streets.json"
        save_streets_to_file(self.streets, file_path)

        # Verify file was created
        assert file_path.exists()

        # Verify file contains street data
        with open(file_path, 'r') as f:
            content = f.read()
            assert len(content) > 0

    def test_save_map_to_file(self):
        """
        Test save_map_to_file function to ensure the map is correctly saved to files.
        """

        save_map_to_file(self.map_data, self.temp_dir)

        # Verify files were created (should create both cities and streets files)
        expected_files = [self.temp_dir / "cities.txt", self.temp_dir / "streets.json"]
        for file_path in expected_files:
            assert file_path.exists(), f"Expected file {file_path} was not created"

