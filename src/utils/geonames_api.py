import requests
from ..map_generation.data_generation import save_cities_to_file
from ..map_generation.models import City, Map
from .type_checks import validate_file_path, validate_numeric_parameters, validate_strings
from pathlib import Path

_BOUNDING_BOXES = {
    "FR": {
        "north": 51.1,
        "south": 41.3,
        "west": -5.1,
        "east": 9.6
    }
}

_ALLOWED_COUNTRIES = ["FR"]

def _download_city_list(username:str, country:str, destination_folder:Path, number_of_cities:int = 1000):
    """
    Download a list of cities from GeoNames API for a given country.
    :param username: GeoNames API username
    :param country: Country code (e.g. "FR" for France)
    :param destination_folder: Folder where the city list will be saved
    :param number_of_cities: Maximum number of cities to retrieve
    :return: List of City objects
    :raises ValueError: If country is not in allowed countries
    :raises TypeError: If parameters have invalid types
    :raises Exception: If GeoNames API returns an error
    """

    # Validate parameters
    validate_strings({"username": username, "country": country})
    validate_file_path(destination_folder)
    validate_numeric_parameters({"number_of_cities": number_of_cities})

    destination_filename = destination_folder / f"cities_{country}.txt"

    if country not in _ALLOWED_COUNTRIES:
        raise ValueError(f"Invalid country {country}. Please choose from {_ALLOWED_COUNTRIES}")

    url = "http://api.geonames.org/searchJSON"

    params = {
        "country": country,
        "featureClass": "P",
        "maxRows": number_of_cities,
        "orderby": "population",
        "username": username
    }
    res = requests.get(url, params=params).json()

    if "geonames" not in res:
        raise Exception(f"GeoNames API Error: {res}")

    all_cities = []
    index = 0
    for city in res["geonames"]:
        all_cities.append(City(
            name=city["name"],
            latitude=city["lat"],
            longitude=city["lng"],
            index=index
        ))
        index += 1
    return all_cities

def retrieve_city_list(username:str, country:str, cities_path:Path, max_rows:int = 1000):
    """
    Function that retrieves the list of cities for a given country and saves it to a file.
    If cache exists, validates that it has the correct number of rows. If not, deletes and redownloads.
    :param username: GeoNames API username
    :param country: Country code (e.g. "FR" for France)
    :param cities_path: Path to the file where the city list will be saved/loaded
    :param max_rows: Maximum number of cities to retrieve
    :return: Map object containing the cities
    :raises TypeError: If parameters have invalid types
    :raises ValueError: If country is not valid or no cities are retrieved
    """

    # Validate parameters
    validate_strings({"username": username, "country": country})
    validate_file_path(cities_path)
    validate_numeric_parameters({"max_rows": max_rows})

    map_obj = Map([], {})

    # Check if cache exists and is valid
    cache_valid = False
    if cities_path.exists():
        map_obj.load_map(city_data=cities_path)
        # Validate cache has correct number of rows
        if len(map_obj.cities) == max_rows:
            cache_valid = True
            print(f"City list for {country} found in cache (valid).")
        else:
            print(f"Warning: Cache has {len(map_obj.cities)} cities, but {max_rows} were expected. Invalidating cache...")
            cities_path.unlink()  # Delete invalid cache

    # If no valid cache, download and save
    if not cache_valid:
        print(f"City list for {country} not found or invalid. Downloading from GeoNames API...")
        cities = _download_city_list(username, country, cities_path.parent, max_rows)

        # Validate that we got cities
        if len(cities) == 0:
            raise ValueError(f"No cities retrieved from GeoNames API for country {country}")
        if len(cities) < max_rows:
            print(f"Warning: Retrieved {len(cities)} cities, but {max_rows} were requested.")

        save_cities_to_file(cities, cities_path)
        print(f"City list saved to {cities_path}.")
        map_obj.cities = cities

    return map_obj

def scatter_cities(grid_size:int, country:str, cities_path:Path):
    """
    Get scattered cities from a grid by applying cell-based filtering to a city file.
    Cities are loaded from the pre-downloaded cities file and filtered by grid cell.
    For each cell, the highest population city is selected if available.
    If a cell has no cities, the closest city to the cell center is selected instead.
    :param grid_size: Number of rows and columns in the grid
    :type grid_size: int
    :param country: Country code (e.g. "FR" for France)
    :type country: str
    :param cities_path: Path to the file where the city list is saved
    :type cities_path: Path
    :return: Map object containing scattered cities across the grid
    :raises ValueError: If country is not valid, grid_size is invalid, or cities file doesn't exist
    :raises TypeError: If parameters have invalid types
    """

    # Validate parameters
    validate_numeric_parameters({"grid_size": grid_size})
    validate_strings({"country": country})
    validate_file_path(cities_path)

    if country not in _BOUNDING_BOXES:
        raise ValueError(f"Invalid country {country}. Please choose from {list(_BOUNDING_BOXES.keys())}")

    if not cities_path.exists():
        raise ValueError(f"Cities file not found at {cities_path}. Please run retrieve_city_list first.")

    # Load cities from file
    map_obj = Map([], {})
    map_obj.load_map(city_data=cities_path)
    all_cities = map_obj.cities

    north = _BOUNDING_BOXES[country]["north"]
    west = _BOUNDING_BOXES[country]["west"]
    east = _BOUNDING_BOXES[country]["east"]
    south = _BOUNDING_BOXES[country]["south"]

    # Calculate the step size for each grid cell
    lat_step = (north - south) / grid_size
    lon_step = (east - west) / grid_size

    scattered_cities = []
    used_indices = set()

    def _distance_to_point(city, lat, lon):
        """Calculate Euclidean distance between city and a point"""
        return ((city.latitude - lat) ** 2 + (city.longitude - lon) ** 2) ** 0.5

    for i in range(grid_size):
        for j in range(grid_size):
            # Define the bounds of the current cell
            cell_north = north - (i * lat_step)
            cell_south = cell_north - lat_step
            cell_west = west + (j * lon_step)
            cell_east = cell_west + lon_step

            # Calculate cell center
            cell_center_lat = (cell_north + cell_south) / 2
            cell_center_lon = (cell_west + cell_east) / 2

            # Find first city in this cell (they're sorted by population)
            city_found = None
            for city in all_cities:
                if (cell_south <= city.latitude <= cell_north and
                    cell_west <= city.longitude <= cell_east and
                    city.index not in used_indices):
                    city_found = city
                    break

            # If no city found in cell, find the closest city to cell center
            if city_found is None:
                min_distance = float('inf')
                for city in all_cities:
                    if city.index not in used_indices:
                        distance = _distance_to_point(city, cell_center_lat, cell_center_lon)
                        if distance < min_distance:
                            min_distance = distance
                            city_found = city

            # Add the found city (if any)
            if city_found is not None:
                scattered_cities.append(city_found)
                used_indices.add(city_found.index)

    # Re-index scattered cities from 0 to n-1
    for new_index, city in enumerate(scattered_cities):
        city.index = new_index

    return Map(scattered_cities, {})
