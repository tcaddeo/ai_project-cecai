from .models import Map, City
from ..utils.haversine_distance import haversine_distance
from ..utils.graph import generate_node_degrees
from ..utils.type_checks import validate_cities_list, validate_street_data, validate_file_path, validate_numeric_parameters
from random import uniform, gauss
from pathlib import Path

def generate_cities(num_cities: int) -> list[City]:
    """
    Generate a list of City objects with random coordinates.
    :param num_cities: The number of cities to generate.
    :type num_cities: int
    :return: A list of City objects with random coordinates.
    :rtype: list[City]
    :raises TypeError: If the number of cities is not an integer.
    :raises ValueError: If num_cities is less than 1, as at least one city must be generated.
    """
    cities = []
    if not isinstance(num_cities, int):
        raise TypeError("Number of cities must be an integer.")
    if num_cities < 1:
        raise ValueError("Number of cities must be at least 1.")

    for i in range(num_cities):
        name = f"City_{i+1}"
        latitude = uniform(-90, 90)
        longitude = uniform(-180, 180)
        city = _create_city(name, latitude, longitude, i)
        cities.append(city)
    return cities

def _create_city(name:str, latitude:float, longitude:float, index:int) -> City:
    """
    Create a City object with random coordinates.
    :return: A City object with random coordinates.
    :rtype: City
    """
    return City(name, latitude, longitude, index)

def generate_streets(
        cities: list[City],
        average_connection_per_city: int,
        maximum_deviation: int = 2,
) -> dict[City, dict[City, float]]:
    """
    Generate the streets of the map based on the cities and their coordinates.
    The distance between two cities is calculated using the Haversine formula, plus a random 10-40% of the distance.
    :param cities: List of City objects representing nodes in the network.
    :type cities: list[City]
    :param average_connection_per_city: The average number of connections (streets) per city.
    :type average_connection_per_city: int
    :param maximum_deviation: The maximum deviation from the average number of connections per city.
    :type maximum_deviation: int
    :return: A dictionary representing the streets of the map, where each key is a City object and its value is another dictionary mapping neighboring City objects to their distances.
    :rtype: dict[City, dict[City, float]]
    :raises ValueError: If cities is None or contains fewer than 2 cities.
    :raises ValueError: If the degree sequence cannot support a connected graph.
    """
    if cities is None:
        raise ValueError("Cities must be loaded before generating streets.")
    if len(cities) < 2:
        raise ValueError("At least two cities are required to generate streets.")

    streets = {city: {} for city in cities}
    degrees = generate_node_degrees(len(cities), average_connection_per_city, maximum_deviation)

    if any(degree < 1 for degree in degrees):
        raise ValueError("Each city must have at least one connection to build a connected graph.")
    if int(sum(degrees)) < 2 * (len(cities) - 1):
        raise ValueError("The generated degree budget is too small to build a connected graph.")

    def straightline(a: City, b: City) -> float:
        return haversine_distance(a.latitude, a.longitude, b.latitude, b.longitude)

    candidate_cities = {
        city: sorted(
            [other_city for other_city in cities if other_city != city],
            key=lambda other_city: straightline(city, other_city)
        )
        for city in cities
    }

    remaining = {city: int(degrees[city.index]) for city in cities}

    # 1. Force connectivity first with a spanning tree.
    connected = {cities[0]}
    disconnected = set(cities[1:])

    while disconnected:
        best_edge = None
        best_distance = None

        for city in connected:
            if remaining[city] == 0:
                continue

            for other_city in candidate_cities[city]:
                if other_city not in disconnected:
                    continue

                distance = straightline(city, other_city)
                if best_distance is None or distance < best_distance:
                    best_edge = (city, other_city)
                    best_distance = distance
                break

        if best_edge is None:
            raise ValueError("Could not build a connected graph with the generated degree sequence.")

        city, other_city = best_edge
        _connect_cities(streets, city, other_city)
        remaining[city] -= 1
        remaining[other_city] -= 1
        connected.add(other_city)
        disconnected.remove(other_city)

    # 2. Fill remaining degree budget while preserving spatial locality.
    for city in cities:
        while remaining[city] > 0:
            valid_candidates = [
                other_city
                for other_city in candidate_cities[city]
                if remaining[other_city] > 0 and other_city not in streets[city]
            ]

            if not valid_candidates:
                break

            idx = min(int(abs(gauss(1, 1.5))), len(valid_candidates) - 1)
            other_city = valid_candidates[idx]

            _connect_cities(streets, city, other_city)
            remaining[city] -= 1
            remaining[other_city] -= 1

    return streets

def generate_map(cities:list[City], streets: dict[City, dict[City, float]]) -> Map:
    """
    Generate a Map object from cities and streets.
    :param cities: A list of City objects.
    :type cities: list[City]
    :param streets: A dictionary mapping City objects to dictionaries of neighboring cities and distances.
    :type streets: dict[City, dict[City, float]]
    :return: A Map object containing the cities and streets.
    :rtype: Map
    :raises TypeError: If cities is not a list of City objects, or streets is not a valid streets dictionary.
    :raises ValueError: If cities is empty.
    """
    validate_cities_list(cities)
    validate_street_data(streets)

    return Map(cities=cities, streets=streets)

def _connect_cities(streets: dict[City, dict[City, float]], city: City, target_city: City) -> None:
    """
    Connect two cities by adding a street between them with a specified distance.
    :param streets: A dictionary representing the streets of the map, where each key is a City object and its value is another dictionary mapping neighboring City objects to their distances.
    :type streets: dict[City, dict[City, float]]
    :param city: The first city to connect.
    :type city: City
    :param target_city: The second city to connect.
    :type target_city: City
    :return: None
    """
    if city not in streets or target_city not in streets:
        raise KeyError("Both cities must be present in the streets dictionary before connecting them.")

    distance = _calculate_road_distance(city, target_city)
    streets[city][target_city] = distance
    streets[target_city][city] = distance  # Ensure the distance is the same in both directions

def _calculate_road_distance(
        city: City,
        target_city: City,
        minimum_percentage_increase: float = 0.1,
        maximum_percentage_increase: float = 0.4
    ) -> float:
    """
    Calculate the distance of a road between two cities based on the Haversine distance plus a random 10-40% of the distance.
    :param city: The first city.
    :type city: City
    :param target_city: The second city.
    :type target_city: City
    :param minimum_percentage_increase: The minimum percentage increase to add to the straight line distance (default 0.1 for 10%).
    :type minimum_percentage_increase: float
    :param maximum_percentage_increase: The maximum percentage increase to add to the straight line distance (default 0.4 for 40%).
    :type maximum_percentage_increase: float
    :return: The calculated distance of the road between the two cities.
    :rtype: float
    """
    # Validate parameter types
    if not isinstance(city, City) or not isinstance(target_city, City):
        raise TypeError("city and target_city must be City objects.")

    # Validate numeric parameters
    validate_numeric_parameters({
        "minimum_percentage_increase": minimum_percentage_increase,
        "maximum_percentage_increase": maximum_percentage_increase
    })

    straightline_distance = haversine_distance(city.latitude, city.longitude, target_city.latitude, target_city.longitude)
    random_percentage_increase = uniform(minimum_percentage_increase, maximum_percentage_increase)
    road_distance = straightline_distance * (1 + random_percentage_increase)
    return round(road_distance, 2)

def save_cities_to_file(cities: list[City], file_path: Path) -> None:
    """
    Save the list of cities to a txt file.
    :param cities: The list of City objects to save.
    :type cities: list[City]
    :param file_path: The path to the txt file where the cities will be saved.
    :type file_path: Path
    :return: None
    :raises TypeError: If cities is not a list or if any element is not a City object.
    :raises TypeError: If file_path is not a Path object.
    :raises ValueError: If cities list is empty.
    """
    validate_cities_list(cities)
    validate_file_path(file_path)

    with open(file_path, "w", encoding="utf-8") as file:
        for city in cities:
            file.write(f"{city.name},{city.latitude},{city.longitude}\n")

def save_streets_to_file(streets:dict[City, dict[City, float]], file_path: Path) -> None:
    """
    Save the list of streets to a json file.
    :param streets: The list of Streets objects to save.
    :type streets: dict[City, dict[City, float]]
    :param file_path: The path to the JSON file where the streets will be saved.
    :type file_path: Path
    :return: None
    :raises TypeError: If streets is not a dictionary or if any key is not a City object or if any value is not a dictionary.
    :raises TypeError: If file_path is not a Path object.
    :raises ValueError: If any distance value is not a positive number.

    """
    import json
    validate_street_data(streets)
    validate_file_path(file_path)

    streets_data = {}
    for city, neighbors in streets.items():
        streets_data[str(city.index)] = {str(neighbor.index): distance for neighbor, distance in neighbors.items()}

    with open(file_path, "w") as file:
        json.dump(streets_data, file, indent=2)


def save_map_to_file(map:Map, folder_path: Path) -> None:
    """
    Save the map to a txt and json file.
    :param map: The map to save.
    :type map: Map
    :param file_path: The path to the folder where the map files will be saved.
    :type file_path: Path
    :return: None
    :raises TypeError: If map is not a valid Map object.
    :raises TypeError: If streets is not a dictionary or if any key is not a City object or if any value is not a dictionary.
    :raises TypeError: If file_path is not a Path object.
    :raises TypeError: If cities is not a list or if any element is not a City object.
    :raises ValueError: If any distance value is not a positive number.
    :raises ValueError: If cities list is empty.
    """
    validate_cities_list(map.cities)
    validate_street_data(map.streets)
    validate_file_path(folder_path)

    cities_path = Path(folder_path) / "cities.txt"
    streets_path = Path(folder_path) / "streets.json"

    save_cities_to_file(map.cities, cities_path)
    save_streets_to_file(map.streets, streets_path)