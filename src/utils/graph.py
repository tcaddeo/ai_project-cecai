import numpy as np
from ..map_generation.models import City

def generate_number_connection_per_node(number_of_nodes: int, target_avg: int, allowed_deviation: int) -> np.ndarray:
    """
    Generate a list of integers representing the number of connections for each node in a graph,
    based on a Gaussian distribution with a specified target average and allowed deviation.
    :param number_of_nodes: The number of nodes in the graph.
    :param target_avg: The target average number of connections per node.
    :param allowed_deviation: The allowed deviation from the target average, which determines the spread of the Gaussian distribution.
    :return: A numpy array of integers representing the number of connections for each node, where each value is within the allowed deviation from the target average.
    :raises ValueError: If the number of nodes is less than 1.
    :raises ValueError: If the allowed deviation is less than 1.
    :raises ValueError: If the target average is less than 2, as at least two connections are needed to ensure that the graph can be connected.
    :raises ValueError: If the target average minus the allowed deviation is less than 2, as this would allow for values that are less than 2, which would not be sufficient to ensure that the graph can be connected.
    :raises ValueError: If the target average plus the allowed deviation is greater than the number of nodes minus 1, as this would allow for values that are greater than the maximum possible number of connections for a node in a graph with the given number of nodes (since a node cannot have more connections than the total number of other nodes in the graph).
    """

    if number_of_nodes < 1:
        raise ValueError("Number of nodes must be at least 1.")
    if allowed_deviation < 1:
        raise ValueError("Allowed deviation must be at least 1.")
    if target_avg < 2:
        raise ValueError("Target average must be at least 2.")
    if target_avg - allowed_deviation < 2:
        raise ValueError("Target average minus allowed deviation must be at least 2.")
    if target_avg + allowed_deviation > number_of_nodes - 1:
        raise ValueError("Target average plus allowed deviation must be less than the number of nodes minus 1, as a node cannot have more connections than the total number of other nodes in the graph.")

    # Generate Gaussian and shift the distribution to have the exact target average
    degrees = np.random.normal(target_avg, allowed_deviation, number_of_nodes)
    degrees = degrees - degrees.mean() + target_avg

    # Convert to integers and round to the nearest integer
    degrees = np.round(degrees).astype(int)

    # Clip the values to ensure they are within the allowed deviation from the target average
    lower_limit = target_avg - allowed_deviation
    upper_limit = target_avg + allowed_deviation
    degrees[degrees < lower_limit] = lower_limit
    degrees[degrees > upper_limit] = upper_limit
    return degrees

def is_connected(streets:dict[City, dict[City, float]], a:City, b:City) -> bool:
    """
    Check if two cities are connected by a street in the graph.
    :param streets: A dictionary representing the streets of the map, where each key is a City object and its value is another dictionary mapping neighboring City objects to their distances.
    :type streets: dict[City, dict[City, float]]
    :param a: The first city to check for connection.
    :type a: City
    :param b: The second city to check for connection.
    :type b: City
    :return: True if the two cities are connected by a street, False otherwise.
    :rtype: bool
    """
    return b in streets[a]


def is_close(streets:dict[City, dict[City, float]], a:City, b:City, min_distance:float) -> bool:
    """
    Check if the distance between two cities is below a specified minimum distance.
    :param streets: A dictionary representing the streets of the map, where each key is a City object and its value is another dictionary mapping neighboring City objects to their distances.
    :type streets: dict[City, dict[City, float]]
    :param a: The first city to check for distance.
    :type a: City
    :param b: The second city to check for distance.
    :type b: City
    :param min_distance: The minimum allowed distance between the two cities.
    :type min_distance: float
    :return: True if the distance between the two cities exceeds the specified minimum distance, False otherwise.
    :rtype: bool
    :raises ValueError: If the distance is not a positive number.
    """
    if min_distance <= 0:
        raise ValueError("Minimum distance must be a positive number.")

    return streets[a][b] < min_distance
