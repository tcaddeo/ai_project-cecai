import pytest

class TestDataClasses:
    def test_map_creation(self):
        """
        Test that the Map class can be instantiated correctly.
        """
        from src.map_generation.models import Map
        object_map = Map()
        assert object_map is not None

    def test_city_creation(self):
        """
        Test that the City class can be instantiated correctly.
        """
        from src.map_generation.models import City
        city = City(name="Test City", latitude=0.0, longitude=0.0)
        assert city.name == "Test City"
        assert city.latitude == 0.0
        assert city.longitude == 0.0