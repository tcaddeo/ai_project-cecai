import pytest
from src.map_generation.models import Map, City

class TestDataClasses:
    def test_map_creation(self):
        """
        Test that the Map class can be instantiated correctly.
        """
        cities = [City(name="Test City", latitude=0.0, longitude=0.0, index = 0),
                  City(name="Test City", latitude=0.0, longitude=0.0, index = 1)]
        streets = {
            cities[0]: {
                cities[1]:30.0
                   },
            cities[1]: {
                cities[0]:30.0
            },
        }

        object_map = Map(cities, streets)
        assert object_map is not None

    def test_city_creation(self):
        """
        Test that the City class can be instantiated correctly.
        """
        city = City(name="Test City", latitude=0.0, longitude=0.0, index = 1)
        assert city.name == "Test City"
        assert city.latitude == 0.0
        assert city.longitude == 0.0
        assert city.index == 1