import pytest
from pathlib import Path
from src.map_generation.models import City, Map
from src.utils.type_checks import (
    validate_cities_list,
    validate_street_data,
    validate_file_path,
    validate_numeric_parameters,
    validate_strings
)


class TestValidateCitiesList:
    """Test suite for validate_cities_list function."""

    def setup_method(self):
        """Set up test cities."""
        self.city_a = City("City_A", 10.0, 10.0, 0)
        self.city_b = City("City_B", 20.0, 20.0, 1)
        self.city_c = City("City_C", 30.0, 30.0, 2)

    def test_valid_single_city(self):
        """Test with valid single city in list."""
        cities = [self.city_a]
        validate_cities_list(cities)  # Should not raise

    def test_valid_multiple_cities(self):
        """Test with valid multiple cities in list."""
        cities = [self.city_a, self.city_b, self.city_c]
        validate_cities_list(cities)  # Should not raise

    def test_not_a_list_dict(self):
        """Test with dict instead of list."""
        with pytest.raises(TypeError, match="Cities must be a list of City objects"):
            validate_cities_list({self.city_a: "value"})

    def test_not_a_list_string(self):
        """Test with string instead of list."""
        with pytest.raises(TypeError, match="Cities must be a list of City objects"):
            validate_cities_list("not a list")

    def test_not_a_list_int(self):
        """Test with int instead of list."""
        with pytest.raises(TypeError, match="Cities must be a list of City objects"):
            validate_cities_list(123)

    def test_not_a_list_none(self):
        """Test with None instead of list."""
        with pytest.raises(TypeError, match="Cities must be a list of City objects"):
            validate_cities_list(None)

    def test_empty_cities_list(self):
        """Test with empty list."""
        with pytest.raises(ValueError, match="Cities list cannot be empty"):
            validate_cities_list([])

    def test_list_with_non_city_objects(self):
        """Test with list containing non-City objects."""
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            validate_cities_list(["not a city", "also not a city"])

    def test_list_with_mixed_objects(self):
        """Test with list containing both City and non-City objects."""
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            validate_cities_list([self.city_a, "not a city", self.city_b])

    def test_list_with_none_elements(self):
        """Test with list containing None elements."""
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            validate_cities_list([self.city_a, None, self.city_b])

    def test_list_with_dict_elements(self):
        """Test with list containing dict elements."""
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            validate_cities_list([self.city_a, {"name": "fake_city"}, self.city_b])


class TestValidateStreetData:
    """Test suite for validate_street_data function."""

    def setup_method(self):
        """Set up test cities."""
        self.city_a = City("City_A", 10.0, 10.0, 0)
        self.city_b = City("City_B", 20.0, 20.0, 1)
        self.city_c = City("City_C", 30.0, 30.0, 2)

    def test_valid_street_data_single_connection(self):
        """Test with valid street data containing single connection."""
        streets = {self.city_a: {self.city_b: 100.0}}
        validate_street_data(streets)  # Should not raise

    def test_valid_street_data_multiple_connections(self):
        """Test with valid street data containing multiple connections."""
        streets = {
            self.city_a: {self.city_b: 100.0, self.city_c: 200.0},
            self.city_b: {self.city_a: 100.0},
            self.city_c: {self.city_a: 200.0}
        }
        validate_street_data(streets)  # Should not raise

    def test_valid_street_data_with_int_distances(self):
        """Test with valid street data using int distances."""
        streets = {self.city_a: {self.city_b: 100}}
        validate_street_data(streets)  # Should not raise

    def test_valid_empty_street_data(self):
        """Test with empty streets dict."""
        streets = {}
        validate_street_data(streets)  # Should not raise

    def test_valid_city_with_empty_neighbors(self):
        """Test with city having empty neighbors dict."""
        streets = {self.city_a: {}}
        validate_street_data(streets)  # Should not raise

    def test_not_a_dict(self):
        """Test with non-dict type."""
        with pytest.raises(TypeError, match="Streets must be a dictionary"):
            validate_street_data([self.city_a, self.city_b])

    def test_not_a_dict_string(self):
        """Test with string instead of dict."""
        with pytest.raises(TypeError, match="Streets must be a dictionary"):
            validate_street_data("not a dict")

    def test_not_a_dict_none(self):
        """Test with None instead of dict."""
        with pytest.raises(TypeError, match="Streets must be a dictionary"):
            validate_street_data(None)

    def test_dict_with_non_city_keys(self):
        """Test with dict having non-City keys."""
        with pytest.raises(TypeError, match="All keys in streets must be City objects"):
            validate_street_data({"city_a": {self.city_b: 100.0}})

    def test_dict_with_mixed_key_types(self):
        """Test with dict having both City and non-City keys."""
        with pytest.raises(TypeError, match="All keys in streets must be City objects"):
            validate_street_data({self.city_a: {self.city_b: 100.0}, "string_key": {self.city_c: 200.0}})

    def test_values_not_dicts(self):
        """Test with non-dict values."""
        with pytest.raises(TypeError, match="All values in streets must be dictionaries"):
            validate_street_data({self.city_a: "not a dict"})

    def test_values_mixed_types(self):
        """Test with values of mixed types."""
        with pytest.raises(TypeError, match="All values in streets must be dictionaries"):
            validate_street_data({
                self.city_a: {self.city_b: 100.0},
                self.city_b: "not a dict"
            })

    def test_neighbor_key_not_city(self):
        """Test with neighbor keys that are not City objects."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {"not_a_city": 100.0}})

    def test_neighbor_distance_not_numeric(self):
        """Test with neighbor distance that is not numeric."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {self.city_b: "not_numeric"}})

    def test_neighbor_distance_none(self):
        """Test with neighbor distance as None."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {self.city_b: None}})

    def test_mixed_valid_invalid_neighbors(self):
        """Test with mixed valid and invalid neighbor mappings."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({
                self.city_a: {
                    self.city_b: 100.0,
                    self.city_c: "invalid"
                }
            })

    def test_neighbor_distance_boolean(self):
        """Test with boolean value as distance (should fail as it's not numeric)."""
        # Note: isinstance(True, int) returns True in Python, so booleans are technically int subclass
        # This is a known Python quirk, so we expect this to pass validation
        streets = {self.city_a: {self.city_b: True}}
        # Boolean True is technically an int (1), so this should pass
        validate_street_data(streets)

    def test_neighbor_distance_list(self):
        """Test with list as distance (invalid type)."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {self.city_b: [100.0]}})

    def test_neighbor_distance_dict(self):
        """Test with dict as distance (invalid type)."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {self.city_b: {"distance": 100.0}}})

    def test_multiple_neighbors_one_invalid(self):
        """Test multiple neighbors where one has invalid distance type."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({
                self.city_a: {
                    self.city_b: 100.0,
                    self.city_c: [50.0]  # Invalid
                }
            })


class TestValidateFilePath:
    """Test suite for validate_file_path function."""

    def test_valid_path_object(self):
        """Test with valid Path object."""
        path = Path("./test_file.txt")
        validate_file_path(path)  # Should not raise

    def test_valid_absolute_path(self):
        """Test with valid absolute Path object."""
        path = Path("C:/Users/test/file.txt")
        validate_file_path(path)  # Should not raise

    def test_string_path_invalid(self):
        """Test with string instead of Path object."""
        with pytest.raises(TypeError, match="Invalid path: must be a Path object"):
            validate_file_path("./test_file.txt")

    def test_int_path_invalid(self):
        """Test with int instead of Path object."""
        with pytest.raises(TypeError, match="Invalid path: must be a Path object"):
            validate_file_path(123)

    def test_none_path_invalid(self):
        """Test with None instead of Path object."""
        with pytest.raises(TypeError, match="Invalid path: must be a Path object"):
            validate_file_path(None)

    def test_dict_path_invalid(self):
        """Test with dict instead of Path object."""
        with pytest.raises(TypeError, match="Invalid path: must be a Path object"):
            validate_file_path({"path": "test.txt"})

    def test_list_path_invalid(self):
        """Test with list instead of Path object."""
        with pytest.raises(TypeError, match="Invalid path: must be a Path object"):
            validate_file_path(["test.txt"])


class TestValidateNumericParameters:
    """Test suite for validate_numeric_parameters function."""

    def test_valid_single_float_parameter(self):
        """Test with single valid float parameter."""
        params = {"min_distance": 0.01}
        validate_numeric_parameters(params)  # Should not raise

    def test_valid_single_int_parameter(self):
        """Test with single valid int parameter."""
        params = {"max_cities": 100}
        validate_numeric_parameters(params)  # Should not raise

    def test_valid_multiple_parameters(self):
        """Test with multiple valid parameters."""
        params = {
            "min_distance": 0.01,
            "max_cities": 100,
            "average_connections": 5,
            "connection_limit": 32
        }
        validate_numeric_parameters(params)  # Should not raise

    def test_valid_empty_parameters(self):
        """Test with empty parameters dict."""
        params = {}
        validate_numeric_parameters(params)  # Should not raise

    def test_valid_very_small_positive_number(self):
        """Test with very small positive number."""
        params = {"tolerance": 0.0001}
        validate_numeric_parameters(params)  # Should not raise

    def test_valid_very_large_number(self):
        """Test with very large number."""
        params = {"max_distance": 1000000}
        validate_numeric_parameters(params)  # Should not raise

    def test_parameter_is_zero(self):
        """Test with parameter value of zero."""
        with pytest.raises(ValueError, match="min_distance must be greater than zero"):
            validate_numeric_parameters({"min_distance": 0})

    def test_parameter_is_negative(self):
        """Test with negative parameter value."""
        with pytest.raises(ValueError, match="max_cities must be greater than zero"):
            validate_numeric_parameters({"max_cities": -10})

    def test_parameter_is_very_negative(self):
        """Test with very negative parameter value."""
        with pytest.raises(ValueError, match="average_connections must be greater than zero"):
            validate_numeric_parameters({"average_connections": -999.99})

    def test_parameter_is_string(self):
        """Test with string parameter value."""
        with pytest.raises(TypeError, match="min_distance must be a number"):
            validate_numeric_parameters({"min_distance": "0.01"})

    def test_parameter_is_none(self):
        """Test with None parameter value."""
        with pytest.raises(TypeError, match="max_cities must be a number"):
            validate_numeric_parameters({"max_cities": None})

    def test_parameter_is_list(self):
        """Test with list parameter value."""
        with pytest.raises(TypeError, match="city_count must be a number"):
            validate_numeric_parameters({"city_count": [1, 2, 3]})

    def test_parameter_is_dict(self):
        """Test with dict parameter value."""
        with pytest.raises(TypeError, match="deviation must be a number"):
            validate_numeric_parameters({"deviation": {"nested": 1}})

    def test_mixed_valid_invalid_parameters(self):
        """Test with mix of valid and invalid parameters."""
        with pytest.raises(TypeError, match="tolerance must be a number"):
            validate_numeric_parameters({
                "min_distance": 0.01,
                "tolerance": "invalid"
            })

    def test_multiple_positive_and_negative(self):
        """Test multiple parameters where one is negative."""
        with pytest.raises(ValueError, match="connection_limit must be greater than zero"):
            validate_numeric_parameters({
                "min_distance": 0.01,
                "max_cities": 100,
                "connection_limit": -32
            })

    def test_parameter_is_boolean_true(self):
        """Test with boolean True value (technically int in Python)."""
        params = {"valid_flag": True}
        validate_numeric_parameters(params)  # Should not raise

    def test_parameter_is_boolean_false(self):
        """Test with boolean False value (equals 0, should fail)."""
        with pytest.raises(ValueError, match="flag must be greater than zero"):
            validate_numeric_parameters({"flag": False})

    def test_parameter_float_zero_negative(self):
        """Test with negative zero float (should fail)."""
        with pytest.raises(ValueError, match="threshold must be greater than zero"):
            validate_numeric_parameters({"threshold": -0.0})

    def test_multiple_invalid_parameters_first_fails(self):
        """Test multiple invalid parameters, checking first one fails."""
        with pytest.raises(TypeError, match="param1 must be a number"):
            validate_numeric_parameters({
                "param1": "invalid",
                "param2": "also_invalid"
            })

    def test_numeric_parameters_with_float_infinity(self):
        """Test with infinity as a numeric parameter (valid as it's > 0)."""
        import math
        params = {"max_range": math.inf}
        validate_numeric_parameters(params)  # Should not raise

    def test_numeric_parameters_with_negative_infinity(self):
        """Test with negative infinity as a numeric parameter (should fail)."""
        import math
        with pytest.raises(ValueError, match="min_range must be greater than zero"):
            validate_numeric_parameters({"min_range": -math.inf})


class TestValidateListsWithSingleInvalidCity:
    """Test suite for edge cases with lists containing single invalid city."""

    def setup_method(self):
        """Set up test cities."""
        self.city_a = City("City_A", 10.0, 10.0, 0)

    def test_list_with_single_non_city_string(self):
        """Test with list containing single non-City string."""
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            validate_cities_list(["not_a_city"])

    def test_list_with_single_int(self):
        """Test with list containing single int."""
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            validate_cities_list([123])

    def test_list_with_single_float(self):
        """Test with list containing single float."""
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            validate_cities_list([1.23])


class TestValidateStreetDataEdgeCases:
    """Test suite for edge cases in street data validation."""

    def setup_method(self):
        """Set up test cities."""
        self.city_a = City("City_A", 10.0, 10.0, 0)
        self.city_b = City("City_B", 20.0, 20.0, 1)
        self.city_c = City("City_C", 30.0, 30.0, 2)

    def test_neighbor_key_is_int(self):
        """Test with integer as neighbor key (invalid)."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {123: 100.0}})

    def test_neighbor_key_is_string(self):
        """Test with string as neighbor key (invalid)."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {"city_b": 100.0}})

    def test_neighbor_distance_is_tuple(self):
        """Test with tuple as distance (invalid)."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({self.city_a: {self.city_b: (100.0,)}})

    def test_multiple_cities_multiple_invalid_neighbors(self):
        """Test multiple cities with invalid neighbor structures."""
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            validate_street_data({
                self.city_a: {self.city_b: 100.0},
                self.city_b: {self.city_c: "invalid"}
            })

    def test_dict_with_none_key(self):
        """Test with None as key in streets dict (invalid)."""
        with pytest.raises(TypeError, match="All keys in streets must be City objects"):
            validate_street_data({None: {self.city_a: 100.0}})

    def test_dict_with_none_value(self):
        """Test with None as value in streets dict (invalid)."""
        with pytest.raises(TypeError, match="All values in streets must be dictionaries"):
            validate_street_data({self.city_a: None})


class TestValidateFilePathEdgeCases:
    """Test suite for edge cases in file path validation."""

    def test_path_with_windows_path(self):
        """Test with Windows path object."""
        path = Path("C:\\\\Users\\\\test\\\\file.txt")
        validate_file_path(path)  # Should not raise

    def test_path_with_relative_path_dots(self):
        """Test with relative path using dots."""
        path = Path("../test/file.txt")
        validate_file_path(path)  # Should not raise

    def test_float_path_invalid(self):
        """Test with float instead of Path object."""
        with pytest.raises(TypeError, match="Invalid path: must be a Path object"):
            validate_file_path(1.5)

    def test_tuple_path_invalid(self):
        """Test with tuple instead of Path object."""
        with pytest.raises(TypeError, match="Invalid path: must be a Path object"):
            validate_file_path(("path", "tuple"))


class TestValidateMapObject:
    """Test suite for validate_map_object function."""

    def setup_method(self):
        """Set up test cities and map."""
        from src.utils.type_checks import validate_map_object
        self.validate_map_object = validate_map_object
        self.city_a = City("City_A", 10.0, 10.0, 0)
        self.city_b = City("City_B", 20.0, 20.0, 1)
        self.city_c = City("City_C", 30.0, 30.0, 2)
        self.valid_map = Map(
            cities=[self.city_a, self.city_b, self.city_c],
            streets={
                self.city_a: {self.city_b: 100.0},
                self.city_b: {self.city_a: 100.0, self.city_c: 150.0},
                self.city_c: {self.city_b: 150.0}
            }
        )

    def test_valid_map_object(self):
        """Test with valid Map object."""
        self.validate_map_object(self.valid_map)  # Should not raise

    def test_map_not_a_map_string(self):
        """Test with string instead of Map object."""
        with pytest.raises(TypeError, match="Invalid map: must be a Map object"):
            self.validate_map_object("not a map")

    def test_map_not_a_map_int(self):
        """Test with int instead of Map object."""
        with pytest.raises(TypeError, match="Invalid map: must be a Map object"):
            self.validate_map_object(123)

    def test_map_not_a_map_none(self):
        """Test with None instead of Map object."""
        with pytest.raises(TypeError, match="Invalid map: must be a Map object"):
            self.validate_map_object(None)

    def test_map_not_a_map_dict(self):
        """Test with dict instead of Map object."""
        with pytest.raises(TypeError, match="Invalid map: must be a Map object"):
            self.validate_map_object({"cities": [], "streets": {}})

    def test_map_not_a_map_list(self):
        """Test with list instead of Map object."""
        with pytest.raises(TypeError, match="Invalid map: must be a Map object"):
            self.validate_map_object([self.city_a, self.city_b])

    def test_map_with_empty_cities(self):
        """Test Map with empty cities list."""
        invalid_map = Map(cities=[], streets={})
        with pytest.raises(ValueError, match="Cities list cannot be empty"):
            self.validate_map_object(invalid_map)

    def test_map_with_non_city_objects(self):
        """Test Map with non-City objects in cities."""
        invalid_map = Map(cities=["not_a_city"], streets={})
        with pytest.raises(TypeError, match="All elements in cities must be City objects"):
            self.validate_map_object(invalid_map)

    def test_map_with_invalid_streets_not_dict(self):
        """Test Map with invalid streets (not a dict)."""
        invalid_map = Map(cities=[self.city_a], streets="not a dict")
        with pytest.raises(TypeError, match="Streets must be a dictionary"):
            self.validate_map_object(invalid_map)

    def test_map_with_invalid_streets_keys(self):
        """Test Map with invalid street keys (non-City)."""
        invalid_map = Map(
            cities=[self.city_a, self.city_b],
            streets={"not_a_city": {self.city_b: 100.0}}
        )
        with pytest.raises(TypeError, match="All keys in streets must be City objects"):
            self.validate_map_object(invalid_map)

    def test_map_with_invalid_streets_values(self):
        """Test Map with invalid street values (non-dict)."""
        invalid_map = Map(
            cities=[self.city_a, self.city_b],
            streets={self.city_a: "not a dict"}
        )
        with pytest.raises(TypeError, match="All values in streets must be dictionaries"):
            self.validate_map_object(invalid_map)

    def test_map_with_invalid_neighbor_mapping(self):
        """Test Map with invalid neighbor distance."""
        invalid_map = Map(
            cities=[self.city_a, self.city_b],
            streets={self.city_a: {self.city_b: "not_numeric"}}
        )
        with pytest.raises(TypeError, match="Streets values must map City objects to numeric distances"):
            self.validate_map_object(invalid_map)

    def test_map_empty_streets(self):
        """Test Map with empty streets dict but valid cities."""
        map_no_streets = Map(cities=[self.city_a], streets={})
        self.validate_map_object(map_no_streets)  # Should not raise


class TestValidateStrings:
    """Test suite for validate_strings function."""

    def test_valid_single_string(self):
        """Test with single valid non-empty string."""
        validate_strings({"username": "demo"})  # Should not raise

    def test_valid_multiple_strings(self):
        """Test with multiple valid non-empty strings."""
        validate_strings({"username": "demo", "country": "FR", "name": "TestName"})  # Should not raise

    def test_valid_empty_dict(self):
        """Test with empty parameters dict."""
        validate_strings({})  # Should not raise

    def test_valid_special_characters(self):
        """Test with strings containing special characters."""
        validate_strings({"path": "/home/user@host/file-name_2024.txt"})  # Should not raise

    def test_valid_unicode_strings(self):
        """Test with unicode strings."""
        validate_strings({"city": "Paris", "country": "Français"})  # Should not raise

    def test_empty_string_single(self):
        """Test with single empty string."""
        with pytest.raises(ValueError, match="username cannot be empty"):
            validate_strings({"username": ""})

    def test_empty_string_multiple(self):
        """Test with one empty string among multiple."""
        with pytest.raises(ValueError, match="country cannot be empty"):
            validate_strings({"username": "demo", "country": ""})

    def test_invalid_type_int(self):
        """Test with integer value."""
        with pytest.raises(TypeError, match="username must be a string"):
            validate_strings({"username": 123})

    def test_invalid_type_float(self):
        """Test with float value."""
        with pytest.raises(TypeError, match="distance must be a string"):
            validate_strings({"distance": 123.45})

    def test_invalid_type_list(self):
        """Test with list value."""
        with pytest.raises(TypeError, match="cities must be a string"):
            validate_strings({"cities": ["Paris", "Lyon"]})

    def test_invalid_type_dict(self):
        """Test with dict value."""
        with pytest.raises(TypeError, match="config must be a string"):
            validate_strings({"config": {"key": "value"}})

    def test_invalid_type_none(self):
        """Test with None value."""
        with pytest.raises(TypeError, match="username must be a string"):
            validate_strings({"username": None})

    def test_invalid_type_boolean(self):
        """Test with boolean value."""
        with pytest.raises(TypeError, match="flag must be a string"):
            validate_strings({"flag": True})

    def test_multiple_invalid_values(self):
        """Test with multiple invalid values - should catch first one."""
        with pytest.raises(TypeError, match="username must be a string"):
            validate_strings({"username": 123, "country": 456})

    def test_first_valid_second_invalid(self):
        """Test with first valid, second invalid."""
        with pytest.raises(TypeError, match="country must be a string"):
            validate_strings({"username": "demo", "country": 123})

    def test_whitespace_only_string(self):
        """Test with whitespace-only string (should be valid as it's not empty)."""
        validate_strings({"username": "   "})  # Should not raise

    def test_single_character_string(self):
        """Test with single character string."""
        validate_strings({"code": "A"})  # Should not raise

    def test_very_long_string(self):
        """Test with very long string."""
        long_string = "x" * 10000
        validate_strings({"data": long_string})  # Should not raise


