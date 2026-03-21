from math import radians, sin, cos, sqrt, atan2

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the Haversine distance between two points on the Earth specified in decimal degrees.

    Parameters:
    lat1, lon1: Latitude and Longitude of point 1
    lat2, lon2: Latitude and Longitude of point 2

    Returns:
    Distance in kilometers between the two points.
    """

    # Convert latitude and longitude from degrees to radians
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