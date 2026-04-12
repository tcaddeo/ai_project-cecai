import pytest
from src.utils.haversine_distance import haversine_distance

class TestHaversineDistance:
    def test_haversine_distance(self):
        """
        Test that the haversine distance function calculates the correct distance between two points on the Earth's surface.
        """

        # Test case: Distance between New York City and Los Angeles
        nyc_coords = (40.7128, -74.0060)  # New York City
        la_coords = (34.0522, -118.2437)   # Los Angeles

        expected_distance_km = 3936  # Approximate distance in kilometers
        calculated_distance_km = haversine_distance(*nyc_coords, *la_coords)

        assert abs(calculated_distance_km - expected_distance_km) < 100, "Haversine distance calculation is incorrect."

    def test_haversine_distance_invalid_param(self):
        """
        Test that the haversine distance function raises an error if the latitude and longitude arguments are invalid.
        """

        with pytest.raises(TypeError):
            lat1 = "test"
            lon1 = "test"
            la_coords = (40.7128, -74.0060)
            result = haversine_distance(lat1, lon1, *la_coords)