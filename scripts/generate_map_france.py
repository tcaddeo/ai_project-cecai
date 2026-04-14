from src.utils.geonames_api import retrieve_city_list, get_scattered_cities
import os
from pathlib import Path
from dotenv import load_dotenv

"""
This script allows to generate a map of France with the locations of the cities in the dataset.
Streets connections are synthetic, due to rate-limit issues with the OpenStreetMap API.
The connections are generated randomly between the cities, and each weight includes 10% - 40% addition to the
haversine distance between the cities.

To use this script:
1. Create a .env file in the project root with: GEONAMES_USERNAME=your_username
   OR set the environment variable: set GEONAMES_USERNAME=your_username
"""

# Load environment variables from .env file
load_dotenv()

GEONAMES_USERNAME = os.getenv("GEONAMES_USERNAME")
DATA_DIR = Path(__file__).parent.parent / "data"


if __name__ == "__main__":
    # Validate that GeoNames username is set
    if not GEONAMES_USERNAME:
        raise ValueError(
            "GEONAMES_USERNAME environment variable is not set. "
            "Create a .env file in the project root with: GEONAMES_USERNAME=your_username"
        )

    # Create data directory if it doesn't exist
    country = "FR"
    folder_path = DATA_DIR / country
    folder_path.mkdir(parents=True, exist_ok=True)
    cities_file = folder_path / "cities.txt"
    max_rows = 1000

    # Retrieve city list
    map_obj = retrieve_city_list(
        username=GEONAMES_USERNAME,
        country=country,
        max_rows=max_rows,
        cities_path=cities_file
    )

    print(f"\nSuccessfully created {len(map_obj.cities)} cities for {country}")

