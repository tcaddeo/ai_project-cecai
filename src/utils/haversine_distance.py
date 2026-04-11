from math import radians, sin, cos, sqrt, atan2

def haversine_distance(lat1:float, lon1:float, lat2:float, lon2:float):
    """
    Calculate the Haversine distance between two points on the Earth specified in decimal degrees.

    :param lat1: Latitude of first point
    :type lat1: float or int
    :param lon1: Longitude of first point
    :type lon1: float or int
    :param lat2: Latitude of second point
    :type lat2: float or int
    :param lon2: Longitude of second point
    :type lon2: float or int
    :return: Haversine distance between two points
    :rtype: float
    :raises: TypeError if lat1, lat2, lon1, lon2 are not of type float or int.
    """

    # Convert latitude and longitude from degrees to radians
    # Accept both int and float, convert to float if needed
    if not isinstance(lat1, (int, float)) or not isinstance(lon1, (int, float)) or not isinstance(lat2, (int, float)) or not isinstance(lon2, (int, float)):
        raise TypeError("Latitude and Longitude must be of type int or float.")

    lat1 = float(lat1)
    lon1 = float(lon1)
    lat2 = float(lat2)
    lon2 = float(lon2)

    lat1 = radians(lat1)
    lon1 = radians(lon1)
    lat2 = radians(lat2)
    lon2 = radians(lon2)

    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    # Radius of Earth in kilometers. Use 3956 for miles
    earth_radius = 6371.0

    # Calculate the distance
    distance = earth_radius * c

    return distance