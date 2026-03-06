from dataclasses import dataclass

@dataclass
class City:
    """
    Class representing a city on the map.
    """
    name : str
    latitude: float
    longitude: float

class Map:
    """
    Class representing the map, containing cities and streets.
    """
    cities: list[City]
    streets: dict[City, dict[City, float]]
