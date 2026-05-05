import pytest
import json
import tempfile
from pathlib import Path
from src.map_generation.models import Map, City

class TestDataClasses:
    def setup_method(self) -> None:
        """
        Setup method that creates mock data before each test.
        """
        self.city1 = City(name="Test City 1", latitude=0.0, longitude=0.0, index = 0)
        self.city2 = City(name="Test City 2", latitude=0.0, longitude=0.0, index = 1)
        self.city3 = City(name="Test City 3", latitude=1.0, longitude=1.0, index = 2)
        self.streets = {
            self.city1: {self.city2:30.0},
            self.city2: {self.city1:30.0},
        }

    def test_map_creation(self):
        """
        Test that the Map class can be instantiated correctly.
        """
        cities = [self.city1, self.city2]
        object_map = Map(cities, self.streets)
        assert isinstance(object_map, Map)

    def test_city_creation(self):
        """
        Test that the City class can be instantiated correctly.
        """
        city = City(name="Test City", latitude=0.0, longitude=0.0, index = 1)
        assert city.name == "Test City"
        assert city.latitude == 0.0
        assert city.longitude == 0.0
        assert city.index == 1

    def test_city_equality(self):
        """
        Test that two cities having same fields are considered equal.
        """
        city1 = City(name="Test City", latitude=0.0, longitude=0.0, index = 1)
        city2 = City(name="Test City", latitude=0.0, longitude=0.0, index = 1)
        assert city1 == city2

    def test_city_hashing(self):
        """
        Test that cities can be accessed in dictionaries (and therefore are hashed correctly).
        """
        assert self.city1 in self.streets
        assert self.city2 in self.streets
        assert hash(self.city1) == hash(self.city1.index)
        assert hash(self.city2) == hash(self.city2.index)

class TestLoadStreets:
    """Test suite for _load_streets method and its helper methods."""

    def setup_method(self) -> None:
        """Setup method that creates mock data before each test."""
        self.city1 = City(name="Test City 1", latitude=0.0, longitude=0.0, index=0)
        self.city2 = City(name="Test City 2", latitude=0.0, longitude=0.0, index=1)
        self.city3 = City(name="Test City 3", latitude=1.0, longitude=1.0, index=2)
        self.cities = [self.city1, self.city2, self.city3]
        self.test_map = Map(self.cities, {})

    def test_parse_city_index_valid(self):
        """Test parsing a valid city index string."""
        result = self.test_map._parse_city_index("5")
        assert result == 5
        assert isinstance(result, int)

    def test_parse_city_index_invalid(self):
        """Test parsing an invalid city index string raises ValueError."""
        with pytest.raises(ValueError, match="Invalid city index"):
            self.test_map._parse_city_index("not_a_number")

    def test_parse_city_index_with_context(self):
        """Test parsing city index with context information in error message."""
        with pytest.raises(ValueError, match="Invalid city index \\(destination\\)"):
            self.test_map._parse_city_index("invalid", context=" (destination)")

    def test_validate_distance_valid_int(self):
        """Test validating a valid integer distance."""
        result = self.test_map._validate_distance(10)
        assert result == 10.0
        assert isinstance(result, float)

    def test_validate_distance_valid_float(self):
        """Test validating a valid float distance."""
        result = self.test_map._validate_distance(15.5)
        assert result == 15.5
        assert isinstance(result, float)

    def test_validate_distance_invalid_type(self):
        """Test validating an invalid distance type raises TypeError."""
        with pytest.raises(TypeError, match="Distance must be a valid float"):
            self.test_map._validate_distance("not_a_number")  # type: ignore

    def test_validate_distance_invalid_list(self):
        """Test validating a list as distance raises TypeError."""
        with pytest.raises(TypeError, match="Distance must be a valid float"):
            self.test_map._validate_distance([10])  # type: ignore

    def test_validate_distance_zero(self):
        """Test validating zero distance raises ValueError."""
        with pytest.raises(ValueError, match="Distance must be a positive number"):
            self.test_map._validate_distance(0)

    def test_validate_distance_negative(self):
        """Test validating negative distance raises ValueError."""
        with pytest.raises(ValueError, match="Distance must be a positive number"):
            self.test_map._validate_distance(-5.5)

    def test_add_street_new_root(self):
        """Test adding a street when root city has no streets yet."""
        self.test_map._add_street(self.city1, self.city2, 25.0)
        assert self.city1 in self.test_map.streets
        assert self.city2 in self.test_map.streets[self.city1]
        assert self.test_map.streets[self.city1][self.city2] == 25.0

    def test_add_street_existing_root(self):
        """Test adding a street when root city already has streets."""
        self.test_map._add_street(self.city1, self.city2, 25.0)
        self.test_map._add_street(self.city1, self.city3, 35.0)
        assert len(self.test_map.streets[self.city1]) == 2
        assert self.test_map.streets[self.city1][self.city2] == 25.0
        assert self.test_map.streets[self.city1][self.city3] == 35.0

    def test_add_street_overwrites_existing(self):
        """Test that adding a street overwrites existing street."""
        self.test_map._add_street(self.city1, self.city2, 25.0)
        self.test_map._add_street(self.city1, self.city2, 30.0)
        assert self.test_map.streets[self.city1][self.city2] == 30.0

    def test_process_destinations_valid(self):
        """Test processing valid destinations."""
        city_lookup = {0: self.city1, 1: self.city2, 2: self.city3}
        destinations = {"1": 25.0, "2": 35.0}
        self.test_map._process_destinations(self.city1, destinations, city_lookup)
        assert self.city2 in self.test_map.streets[self.city1]
        assert self.city3 in self.test_map.streets[self.city1]
        assert self.test_map.streets[self.city1][self.city2] == 25.0
        assert self.test_map.streets[self.city1][self.city3] == 35.0

    def test_process_destinations_invalid_structure(self):
        """Test processing destinations with invalid structure raises ValueError."""
        city_lookup = {0: self.city1, 1: self.city2}
        invalid_destinations = [1, 2]  # Should be dict
        with pytest.raises(ValueError, match="Invalid structure for city"):
            self.test_map._process_destinations(self.city1, invalid_destinations, city_lookup)  # type: ignore

    def test_process_destinations_invalid_destination_index(self):
        """Test processing destinations with invalid destination index."""
        city_lookup = {0: self.city1, 1: self.city2}
        destinations = {"invalid_index": 25.0}
        with pytest.raises(ValueError, match="Invalid city index \\(destination\\)"):
            self.test_map._process_destinations(self.city1, destinations, city_lookup)

    def test_process_destinations_destination_not_found(self):
        """Test processing destinations where destination city doesn't exist."""
        city_lookup = {0: self.city1, 1: self.city2}
        destinations = {"99": 25.0}
        with pytest.raises(ValueError, match="Destination city index 99 not found"):
            self.test_map._process_destinations(self.city1, destinations, city_lookup)

    def test_process_destinations_invalid_distance_type(self):
        """Test processing destinations with invalid distance type."""
        city_lookup = {0: self.city1, 1: self.city2}
        destinations = {"1": "not_a_number"}
        with pytest.raises(TypeError, match="Distance must be a valid float"):
            self.test_map._process_destinations(self.city1, destinations, city_lookup)

    def test_process_destinations_invalid_distance_value(self):
        """Test processing destinations with non-positive distance."""
        city_lookup = {0: self.city1, 1: self.city2}
        destinations = {"1": -5.0}
        with pytest.raises(ValueError, match="Distance must be a positive number"):
            self.test_map._process_destinations(self.city1, destinations, city_lookup)

    def test_load_streets_file_not_found(self):
        """Test loading streets when file doesn't exist raises FileNotFoundError."""
        non_existent_path = Path("/non/existent/file.json")
        with pytest.raises(FileNotFoundError, match="Map data file not found"):
            self.test_map._load_streets(non_existent_path)

    def test_load_streets_cities_not_loaded(self):
        """Test loading streets when cities haven't been loaded yet."""
        empty_map = Map([], {})
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({}, f)
            temp_file = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Cities must be loaded before loading streets"):
                empty_map._load_streets(temp_file)
        finally:
            temp_file.unlink()

    def test_load_streets_invalid_json(self):
        """Test loading streets with invalid JSON raises ValueError."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{ invalid json")
            temp_file = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Invalid JSON format"):
                self.test_map._load_streets(temp_file)
        finally:
            temp_file.unlink()

    def test_load_streets_root_index_invalid(self):
        """Test loading streets with invalid root index."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"not_a_number": {"1": 25.0}}, f)
            temp_file = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Invalid city index"):
                self.test_map._load_streets(temp_file)
        finally:
            temp_file.unlink()

    def test_load_streets_root_city_not_found(self):
        """Test loading streets with root city not in cities list."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"99": {"1": 25.0}}, f)
            temp_file = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Root city index 99 not found"):
                self.test_map._load_streets(temp_file)
        finally:
            temp_file.unlink()

    def test_load_streets_valid_single_street(self):
        """Test loading streets with valid single street."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"0": {"1": 25.0}}, f)
            temp_file = Path(f.name)

        try:
            self.test_map._load_streets(temp_file)
            assert self.city1 in self.test_map.streets
            assert self.city2 in self.test_map.streets[self.city1]
            assert self.test_map.streets[self.city1][self.city2] == 25.0
        finally:
            temp_file.unlink()

    def test_load_streets_valid_multiple_streets(self):
        """Test loading streets with multiple streets from one city."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"0": {"1": 25.0, "2": 35.0}}, f)
            temp_file = Path(f.name)

        try:
            self.test_map._load_streets(temp_file)
            assert len(self.test_map.streets[self.city1]) == 2
            assert self.test_map.streets[self.city1][self.city2] == 25.0
            assert self.test_map.streets[self.city1][self.city3] == 35.0
        finally:
            temp_file.unlink()

    def test_load_streets_valid_multiple_cities(self):
        """Test loading streets from multiple cities."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({
                "0": {"1": 25.0, "2": 35.0},
                "1": {"0": 25.0, "2": 20.0}
            }, f)
            temp_file = Path(f.name)

        try:
            self.test_map._load_streets(temp_file)
            assert len(self.test_map.streets[self.city1]) == 2
            assert len(self.test_map.streets[self.city2]) == 2
            assert self.test_map.streets[self.city1][self.city2] == 25.0
            assert self.test_map.streets[self.city2][self.city1] == 25.0
        finally:
            temp_file.unlink()

    def test_load_streets_float_distance(self):
        """Test loading streets with float distances."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"0": {"1": 25.5}}, f)
            temp_file = Path(f.name)

        try:
            self.test_map._load_streets(temp_file)
            assert self.test_map.streets[self.city1][self.city2] == 25.5
        finally:
            temp_file.unlink()

    def test_load_streets_destination_not_found(self):
        """Test loading streets with destination city not in cities list."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"0": {"99": 25.0}}, f)
            temp_file = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Destination city index 99 not found"):
                self.test_map._load_streets(temp_file)
        finally:
            temp_file.unlink()

    def test_load_streets_invalid_destinations_structure(self):
        """Test loading streets with invalid destinations structure."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"0": [1, 2, 3]}, f)
            temp_file = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Invalid structure for city"):
                self.test_map._load_streets(temp_file)
        finally:
            temp_file.unlink()

class TestLoadCities:
    """Test suite for _load_cities method."""
    def setup_method(self):
        """
        Set up mock data for testing load cities methods.
        """
        self.cities = [City("City_1", 0.0, 0.0, 1), City("City_2", 0.0, 0.0, 2)]
        self.test_map = Map(self.cities, {})

    def test_parse_city_line_valid_data(self):
        """Test parsing a valid city line."""
        city = self.test_map.cities[0]
        city_line = f"{city.name},{city.latitude},{city.longitude}"
        assert city == self.test_map._parse_city_line(city_line, city.index)

    def test_parse_city_line_missing_data(self):
        """Test parsing an invalid city line (missing coordinates)."""
        city_line = "City" # Missing latitude and longitude
        with pytest.raises(ValueError, match="Invalid city format "):
            self.test_map._parse_city_line(city_line, 0)

    def test_parse_city_line_invalid_coords(self):
        """Test parsing an invalid city line (invalid coordinates)."""
        city_line = "City, not_a_number, not_a_number"
        with pytest.raises(ValueError, match="Invalid city format "):
            self.test_map._parse_city_line(city_line, 0)

    def test_load_cities_file_not_found(self):
        """Test loading cities when file doesn't exist raises FileNotFoundError."""
        non_existent_path = Path("/non/existent/file.txt")
        with pytest.raises(FileNotFoundError, match="Map data file not found"):
            self.test_map._load_cities(non_existent_path)


    def test_load_cities_valid_cities(self):
        """Test loading cities with valid cities structure."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            for city in self.cities:
                f.write(f"{city.name},{city.latitude},{city.longitude}\n")
            temp_file = Path(f.name)

        try:
            self.test_map._load_cities(temp_file)
            assert len(self.test_map.cities) == len(self.cities)
            for i, city in enumerate(self.test_map.cities):
                assert city == self.cities[i]
        finally:
            temp_file.unlink()

    def test_load_valid_cities_invalid_cities(self):
        """Test loading valid cities with also invalid cities."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("Invalid City Line, not_a_number")  # Invalid line
            for city in self.cities:
                f.write(f"{city.name},{city.latitude},{city.longitude}\n")
            temp_file = Path(f.name)
        try:
            skipped_lines = self.test_map._load_cities(temp_file)
            assert len(self.test_map.cities) == len(self.cities)
            for i, city in enumerate(self.test_map.cities):
                assert city == self.cities[i]
            assert skipped_lines == [0]
        finally:
            temp_file.unlink()

class TestLoadMap:
    """Test suite for _load_map method."""
    def setup_method(self):
        """
        Set up mock data for testing load map methods.
        """
        self.cities = [City("City_1", 0.0, 0.0, 0), City("City_2", 0.0, 0.0, 1)]
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as city_file:
            for city in self.cities:
                city_file.write(f"{city.name},{city.latitude},{city.longitude}\n")
            self.city_temp_file = Path(city_file.name)

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as street_file:
            obj = {"0":{"1":25.0},
                   "1":{"0":25.0}}
            json.dump(obj, street_file)
            self.street_temp_file = Path(street_file.name)
        self.test_map = Map([],{})

    def teardown_method(self):
        """
        Teardown method that is called after each test.
        """
        self.city_temp_file.unlink()
        self.street_temp_file.unlink()

    def test_load_map_valid_map(self):
        """Test loading a valid map with both cities and streets."""
        self.test_map.load_map(self.city_temp_file, self.street_temp_file)
        assert len(self.test_map.cities) == len(self.cities)
        for i, city in enumerate(self.test_map.cities):
            assert city == self.cities[i]
        assert self.test_map.streets[self.cities[0]][self.cities[1]] == 25.0

    def test_load_map_cities_only(self):
        """Test loading map with only cities (street_data is None)."""
        self.test_map.load_map(self.city_temp_file, None)
        assert len(self.test_map.cities) == len(self.cities)
        assert self.test_map.streets == {}


    def test_load_map_invalid_cities(self, capsys):
        """
        Test loading valid map with some invalid cities.
        """
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("Invalid City Line, not_a_number\n")  # Invalid line
            for city in self.cities:
                f.write(f"{city.name},{city.latitude},{city.longitude}\n")
            city_temp_file = Path(f.name)

        try:
            self.test_map.load_map(city_temp_file, self.street_temp_file)
            captured = capsys.readouterr()

            assert "Warning" in captured.out
            assert "Skipped city indexes" in captured.out
            assert len(self.test_map.cities) == len(self.cities)
            for i, city in enumerate(self.test_map.cities):
                assert city == self.cities[i]

        finally:
            city_temp_file.unlink()
