from src.map_generation.models import City, Map
from pathlib import Path

def validate_cities_list(cities: list[City]) -> None:
    """
    Validate that cities is a non-empty list of City objects.
    :param cities: The cities to validate.
    :type cities: list[City]
    :raises TypeError: If cities is not a list or if any element is not a City object.
    :raises ValueError: If cities list is empty.
    """
    if not isinstance(cities, list):
        raise TypeError("Cities must be a list of City objects.")
    if len(cities) == 0:
        raise ValueError("Cities list cannot be empty.")
    if not all(isinstance(city, City) for city in cities):
        raise TypeError("All elements in cities must be City objects.")

def validate_street_data(streets: dict[City, dict[City, float]]) -> None:
    """
    Validate the structure and content of the streets data.
    :param streets: The streets data to validate.
    :type streets: dict[City, dict[City, float]]
    :raises TypeError: If streets is not a dictionary or if any key is not a City object or if any value is not a dictionary.
    :raises ValueError: If any distance value is not a positive number.
    """
    if not isinstance(streets, dict):
        raise TypeError("Streets must be a dictionary with City keys and dict values.")
    if not all(isinstance(city, City) for city in streets.keys()):
        raise TypeError("All keys in streets must be City objects.")
    if not all(isinstance(neighbors, dict) for neighbors in streets.values()):
        raise TypeError("All values in streets must be dictionaries.")
    if not all(isinstance(neighbor, City) and isinstance(distance, (int, float))
               for neighbors in streets.values()
               for neighbor, distance in neighbors.items()):
        raise TypeError("Streets values must map City objects to numeric distances.")

def validate_file_path(file_path:Path) -> None:
    """
    Validate that file_path is a Path object.
    :param file_path: The file path to validate.
    :type file_path: Any
    :raises TypeError: If file_path is not a Path object.
    """
    if not isinstance(file_path, Path):
        raise TypeError("Invalid path: must be a Path object.")

def validate_map_object(map:Map) -> None:
    """
    Validate that map is a valid Map object.
    :param map: Map to validate.
    :type map: Map
    :return: None
    :raises TypeError: If map is not a valid Map object.
    :raises TypeError: If streets is not a dictionary or if any key is not a City object or if any value is not a dictionary.
    :raises TypeError: If file_path is not a Path object.
    :raises TypeError: If cities is not a list or if any element is not a City object.
    :raises ValueError: If any distance value is not a positive number.
    :raises ValueError: If cities list is empty.

    """
    if not isinstance(map, Map):
        raise TypeError("Invalid map: must be a Map object.")
    validate_cities_list(map.cities)
    validate_street_data(map.streets)

def validate_numeric_parameters(params: dict[str, float]) -> None:
    """
    Validate that all parameters in the dictionary are floats or ints and positive.
    :param params: Dictionary of parameter names and values.
    :type params: dict[str, float]
    :raises TypeError: If any parameter is not a number.
    :raises ValueError: If any parameter is not positive.
    """
    for param_name, param_value in params.items():
        if not isinstance(param_value, (int, float)):
            raise TypeError(f"{param_name} must be a number.")
        if param_value <= 0:
            raise ValueError(f"{param_name} must be greater than zero.")

def validate_strings(params: dict[str, str]) -> None:
    """
    Validate that all parameters in the dictionary are non-empty strings.
    :param params: Dictionary of parameter names and values.
    :type params: dict[str, str]
    :raises TypeError: If any parameter is not a string.
    :raises ValueError: If any parameter is an empty string.
    """
    for param_name, param_value in params.items():
        if not isinstance(param_value, str):
            raise TypeError(f"{param_name} must be a string.")
        if not param_value:
            raise ValueError(f"{param_name} cannot be empty.")
