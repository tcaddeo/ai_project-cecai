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
        return isinstance(other, City) and (
            self.name == other.name
            and self.latitude == other.latitude
            and self.longitude == other.longitude
            and self.index == other.index
        )

    def __hash__(self):
        return hash(self.index)


@dataclass
class Map:
    """
    Class representing the map, containing cities and streets.
    """
    cities: list[City]
    streets: dict[City, dict[City, float]]

    def _parse_city_line(self, line: str, index: int) -> City:
        """Parse a single city line into a City object."""
        try:
            name, lat, lon = line.split(",")
            return City(name.strip(), float(lat.strip()), float(lon.strip()), index)
        except ValueError as e:
            raise ValueError(f"Invalid city format at line {index}: {line.strip()}") from e

    def _load_cities(self, city_data: Path) -> list[int]:
        """
        Load the cities of the map from a file.
        The file should contain lines in the format: CityName, Latitude, Longitude
        :param city_data: Path to the file containing city data.
        :type city_data: Path
        :return: Returns a list of indexes of the cities not loaded correctly.
        :rtype list[int]:
        :raises FileNotFoundError: If the file does not exist.
        """
        if not city_data.exists():
            raise FileNotFoundError(f"Map data file not found: {city_data}")

        skipped_lines = []

        with open(city_data, "r", encoding="utf-8") as f:
            index = 0
            for line in f:
                try:
                    self.cities.append(self._parse_city_line(line, index))
                    index+=1
                except ValueError:
                    skipped_lines.append(index)
                    continue
        return skipped_lines

    def _parse_city_index(self, index_str: str, context: str = "") -> int:
        """
        Parse a city index from a string.
        :param index_str: String representation of the index
        :param context: Additional context for error messages
        :return: Parsed integer index
        :raises ValueError: If the index cannot be parsed
        """
        try:
            return int(index_str)
        except ValueError:
            raise ValueError(f"Invalid city index{context}: {index_str}")

    def _validate_distance(self, distance: float | int) -> float:
        """
        Validate and convert distance to float.
        :param distance: Distance value
        :return: Distance as float
        :raises TypeError: If distance is not a valid float or integer
        :raises ValueError: If distance is not positive
        """
        if not isinstance(distance, (int, float)):
            raise TypeError(f"Distance must be a valid float: {distance}")
        if distance <= 0:
            raise ValueError(f"Distance must be a positive number: {distance}")
        return float(distance)

    def _add_street(self, root_city: City, destination_city: City, distance: float) -> None:
        """
        Add a street between two cities.
        :param root_city: Origin city
        :param destination_city: Destination city
        :param distance: Distance between cities
        """
        if root_city not in self.streets:
            self.streets[root_city] = {}
        self.streets[root_city][destination_city] = distance

    def _process_destinations(self, root_city: City, destinations: dict, city_lookup: dict[int, City]) -> None:
        """
        Process all destinations for a root city.
        :param root_city: Root city object
        :param destinations: Dictionary of destinations
        :param city_lookup: Mapping of city indices to city objects
        :raises ValueError: If destination structure is invalid
        """
        if not isinstance(destinations, dict):
            raise ValueError(f"Invalid structure for city {root_city.index}")

        for dest_index_str, distance in destinations.items():
            destination_index = self._parse_city_index(dest_index_str, " (destination)")
            if destination_index not in city_lookup:
                raise ValueError(f"Destination city index {destination_index} not found.")

            validated_distance = self._validate_distance(distance)
            destination_city = city_lookup[destination_index]
            self._add_street(root_city, destination_city, validated_distance)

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

        city_lookup = {city.index: city for city in self.cities}

        with open(city_data, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                raise ValueError("Invalid JSON format") from e

        for root_index_str, destinations in data.items():
            root_index = self._parse_city_index(root_index_str)
            if root_index not in city_lookup:
                raise ValueError(f"Root city index {root_index} not found.")

            root_city = city_lookup[root_index]
            self._process_destinations(root_city, destinations, city_lookup)



    def load_map(self, city_data: Path, street_data:Path = None) -> None:
        """
        Load the map data from a file.
        :param city_data: Path to the file containing city data.
        :type city_data: Path
        :param street_data: Path to the file containing street data (optional).
        :type street_data: Path
        :return None
        """

        self.cities = []
        self.streets = {}

        skipped_lines = self._load_cities(city_data)
        if skipped_lines:
            print(
                "Warning: Some cities were skipped due to formatting errors. Please check the city data file for details.")
            print(f"Skipped city indexes: {skipped_lines}")

        if street_data is not None:
            self._load_streets(street_data)
        else:
            self.streets = {}