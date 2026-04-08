from dataclasses import dataclass
from pathlib import Path
import json

@dataclass
class City:
    """
    Class representing a city on the map.
    """
    name : str
    latitude: float
    longitude: float
    index: int

    def __eq__(self, other):
        return isinstance(other, City) and self.index == other.index

    def __hash__(self):
        return hash(self.index)


@dataclass
class Map:
    """
    Class representing the map, containing cities and streets.
    """
    cities: list[City]
    streets: dict[City, dict[City, float]]

    def _load_cities(self, city_data: Path) -> None:
        """
        Load the cities of the map from a file.
        The file should contain lines in the format: CityName, Latitude, Longitude
        :param city_data: Path to the file containing city data.
        :type city_data: Path
        :return None
        :raises FileNotFoundError: If the file does not exist.
        """

        if not city_data.exists():
            raise FileNotFoundError(f"Map data file not found: {city_data}")


        with open(city_data, "r") as f:
            data = f.read()
            for line in data.splitlines():
                name, lat, lon = line.split(",")
                self.cities.append(City(name.strip(), float(lat.strip()), float(lon.strip())))


    def _load_streets(self, city_data: Path) -> None:
        """
        Load the streets of the map from a JSON file.
        :param city_data:
        :type city_data: Path
        :return: None
        :raises FileNotFoundError: If the file does not exist.
        :raises ValueError: If the root city in the JSON file is not found in the cities list.
        :raises ValueError: If the destination city in the JSON file is not found in the cities list.
        :raises TypeError: If the distance in the JSON file is not a float or integer.
        :raises ValueError: If the distance is a non-positive number, as distances must be positive (and non-zero).
        :raises ValueError: If the JSON file is not properly formatted.
        :raises ValueError: If self.cities is empty, meaning that the cities must be loaded before loading streets.
        """
        if not city_data.exists():
            raise FileNotFoundError(f"Map data file not found: {city_data}")

        if not self.cities:
            raise ValueError("Cities must be loaded before loading streets.")

        with open(city_data, "r") as f:
            data = json.load(f)
            for root_city in data.items():
                if root_city not in self.cities:
                    raise ValueError(f"Root city {root_city} not found in cities list.")

                self.cities[root_city] = {}
                for destination_city, distance in root_city.items():
                    if destination_city not in self.cities:
                        raise ValueError(f"Destination city {destination_city} not found in cities list.")
                    if not isinstance(distance, (int, float)):
                        raise TypeError(f"Distance must be a valid float: {distance}")
                    if distance <= 0:
                        raise ValueError(f"Distance must be a positive number: {distance}")
                    self.streets[root_city][destination_city] = distance




    def load_map(self, city_data: Path, street_data:Path) -> None:
        """
        Load the map data from a file.
        :param city_data: Path to the file containing city data.
        :type city_data: Path
        :param street_data: Path to the file containing street data.
        :type street_data: Path
        :return None
        """
        self._load_cities(city_data)
        self._load_streets(street_data)