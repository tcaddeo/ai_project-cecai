from .models import Map, City
from ..utils.haversine_distance import haversine_distance
from ..utils.graph import generate_node_degrees, is_close, is_connected
from random import randint, uniform


def generate_cities(num_cities: int) -> list[City]:
    """
    Generate a list of City objects with random coordinates.
    :param num_cities: The number of cities to generate.
    :type num_cities: int
    :return: A list of City objects with random coordinates.
    :rtype: list[City]
    :raises ValueError: If num_cities is less than 1, as at least one city must be generated.
    """
    cities = []
    if num_cities < 1:
        raise ValueError("Number of cities must be at least 1.")

    for i in range(num_cities):
        name = f"City_{i+1}"
        latitude = uniform(-90, 90)
        longitude = uniform(-180, 180)
        cities.append(City(name, latitude, longitude, i))
    return cities



def generate_streets(
        map_data: Map,
        average_connection_per_city: int,
        maximum_deviation:int = 2,
        starting_minimum_distance: int = 100,
        minimum_distance_threshold: int = 10,
        maximum_number_of_retries: int = 10,
        reducing_distance_step: int = 10
) -> dict[City, dict[City, float]]:
    """
    Generate the streets of the map based on the cities and their coordinates.
    The distance between two cities is calculated using the Haversine formula, plus a random 10-40% of the distance.
    :param map_data: Map object containing the cities and streets data.
    :type map_data: Map
    :param average_connection_per_city: The average number of connections (streets) per city.
    :type average_connection_per_city: int
    :param maximum_deviation: The maximum deviation from the average number of connections per city.
    :type maximum_deviation: int
    :param starting_minimum_distance: The initial minimum distance threshold to avoid creating streets that are too short.
    :type starting_minimum_distance: int
    :param minimum_distance_threshold: The minimum allowed distance threshold before stopping the connection search.
    :type minimum_distance_threshold: int
    :param maximum_number_of_retries: The maximum number of retry attempts before reducing the minimum distance threshold.
    :type maximum_number_of_retries: int
    :param reducing_distance_step: The amount to reduce the minimum distance threshold on each adaptation step.
    :type reducing_distance_step: int
    :return: A dictionary representing the streets of the map, where each key is a City object and its value is another dictionary mapping neighboring City objects to their distances.
    :rtype: dict[City, dict[City, float]]
    :raises ValueError: If the cities in the map data are not loaded, as cities must be loaded before generating streets.
    :raises ValueError: If there are less than 2 cities in the map data, as at least two cities are required to generate streets between them.
    """
    if map_data.cities is None:
        raise ValueError("Cities must be loaded before generating streets.")
    if len(map_data.cities) < 2:
        raise ValueError("At least two cities are required to generate streets.")

    # Pre-initialize all cities in streets dict (fixes KeyError)
    streets = {city: {} for city in map_data.cities}

    # Get target degrees for each city (fixes parameter incoherence)
    degrees = generate_node_degrees(len(map_data.cities), average_connection_per_city,
                                    maximum_deviation)

    for city in streets:
        minimum_distance = starting_minimum_distance
        retries = 0

        while len(streets[city]) < degrees[city.index]:
            other_city = map_data.cities[randint(0, len(map_data.cities) - 1)]
            if other_city != city and not is_connected(streets, city, other_city):
                if len(streets[other_city]) >= degrees[other_city.index]:
                    continue  # Skip, target city full
                if is_close(streets, city, other_city, minimum_distance):  # If the cities are too close, skip to avoid creating a street that is too short
                    retries +=1
                    if minimum_distance <= minimum_distance_threshold:
                        break # If there is no match, break to avoid infinite loop (fixes infinite loop when cities are too close)
                    if retries>= maximum_number_of_retries:
                        minimum_distance-=reducing_distance_step # Adapt the minimum distance if no valid cities are found
                        retries = 0
                    continue

                _connect_cities(streets, city, other_city)
                retries = 0

    return streets

def generate_map(cities:list[City], streets: dict[City, dict[City, float]]) -> Map:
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
    straightline_distance = haversine_distance(city.latitude, city.longitude, target_city.latitude, target_city.longitude)
    random_percentage_increase = uniform(minimum_percentage_increase, maximum_percentage_increase)
    road_distance = straightline_distance * (1 + random_percentage_increase)
    return road_distance


