from src.utils.geonames_api import retrieve_city_list, scatter_cities
from src.map_generation.data_generation import save_cities_to_file, save_streets_to_file, generate_streets
import os
from pathlib import Path
from dotenv import load_dotenv

"""
This script generates city and street data for France:
1. cities.txt - Full list of all cities downloaded from GeoNames API
2. cities_scattered.txt - Subset of cities filtered by grid-based scattering
3. streets_scattered.json - Synthetic street connections between scattered cities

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

# Parameters
max_rows = 1000
grid_size = 10  # 10x10 = 100 total scattered cities
average_connections = 4  # Average number of streets per city
maximum_deviation = 2  # Ensures minimum degree of 2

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
    
    # Create map subdirectory
    map_folder = folder_path / "map"
    map_folder.mkdir(parents=True, exist_ok=True)
    
    source_cities_file = folder_path / "source_cities.txt"
    cities_file = map_folder / "cities.txt"
    streets_file = map_folder / "streets.json"

    # Step 1: Retrieve full city list from GeoNames API
    print(f"Step 1: Retrieving full city list for {country}...")
    map_obj = retrieve_city_list(
        username=GEONAMES_USERNAME,
        country=country,
        cities_path=source_cities_file,
        max_rows=max_rows
    )
    print(f"Successfully retrieved {len(map_obj.cities)} cities for {country}")

    # Step 2: Create scattered cities using grid filtering
    print(f"\nStep 2: Creating scattered cities with {grid_size}x{grid_size} grid...")
    scattered_map_obj = scatter_cities(
        grid_size=grid_size,
        country=country,
        cities_path=source_cities_file
    )
    
    # Step 3: Save scattered cities to separate file
    save_cities_to_file(scattered_map_obj.cities, cities_file)
    print(f"Successfully created {len(scattered_map_obj.cities)} scattered cities for {country}")

    # Step 4: Generate streets for scattered cities
    print(f"\nStep 4: Generating streets for scattered cities...")
    streets = generate_streets(
        cities=scattered_map_obj.cities,
        average_connection_per_city=average_connections,
        maximum_deviation=maximum_deviation
    )

    # Step 5: Save streets to file
    save_streets_to_file(streets, streets_file)
    print(f"Successfully generated streets connecting scattered cities")

    print(f"\nGenerated files:")
    print(f"  - {source_cities_file}")
    print(f"  - {cities_file}")
    print(f"  - {streets_file}")
