import pytest
from pathlib import Path
from unittest.mock import patch
import tempfile
import shutil

from src.utils.geonames_api import (
    _download_city_list,
    retrieve_city_list,
    get_scattered_cities,
    _ALLOWED_COUNTRIES,
    _BOUNDING_BOXES
)
from src.map_generation.data_generation import save_cities_to_file
from src.map_generation.models import City, Map


class TestDownloadCityList:
    """Tests for _download_city_list function"""

    def setup_method(self):
        """Create a temporary directory for test files"""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)

    def teardown_method(self):
        """Clean up temporary directory"""
        shutil.rmtree(self.temp_dir)

    @patch('src.utils.geonames_api.requests.get')
    def test_download_city_list_success(self, mock_get):
        """Test successful city list download"""
        mock_response = {
            "geonames": [
                {"name": "Paris", "lat": 48.8566, "lng": 2.3522},
                {"name": "Lyon", "lat": 45.7640, "lng": 4.8357},
            ]
        }
        mock_get.return_value.json.return_value = mock_response

        cities = _download_city_list("demo", "FR", self.temp_path, 2)

        assert len(cities) == 2
        assert cities[0].name == "Paris"
        assert cities[0].latitude == 48.8566
        assert cities[0].longitude == 2.3522
        assert cities[0].index == 0
        assert cities[1].name == "Lyon"
        assert cities[1].index == 1

    @patch('src.utils.geonames_api.requests.get')
    def test_download_city_list_empty_response(self, mock_get):
        """Test handling of empty API response"""
        mock_get.return_value.json.return_value = {"geonames": []}

        cities = _download_city_list("demo", "FR", self.temp_path, 10)

        assert len(cities) == 0

    @patch('src.utils.geonames_api.requests.get')
    def test_download_city_list_api_error(self, mock_get):
        """Test handling of API error response"""
        mock_get.return_value.json.return_value = {"status": 400, "message": "Error"}

        with pytest.raises(Exception, match="GeoNames API Error"):
            _download_city_list("demo", "FR", self.temp_path, 10)

    def test_download_city_list_invalid_country(self):
        """Test with invalid country code"""
        with pytest.raises(ValueError, match="Invalid country"):
            _download_city_list("demo", "XX", self.temp_path, 10)

    def test_download_city_list_invalid_username(self):
        """Test with empty username"""
        with pytest.raises(ValueError, match="cannot be empty"):
            _download_city_list("", "FR", self.temp_path, 10)

    def test_download_city_list_invalid_path(self):
        """Test with invalid path"""
        with pytest.raises(TypeError, match="must be a Path object"):
            _download_city_list("demo", "FR", "/invalid/path", 10)

    def test_download_city_list_invalid_number_of_cities(self):
        """Test with invalid number of cities"""
        with pytest.raises(ValueError, match="must be greater than zero"):
            _download_city_list("demo", "FR", self.temp_path, -5)


class TestRetrieveCityList:
    """Tests for retrieve_city_list function"""

    def setup_method(self):
        """Create a temporary directory for test files"""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        self.cities_file = self.temp_path / "cities_FR.txt"

    def teardown_method(self):
        """Clean up temporary directory"""
        shutil.rmtree(self.temp_dir)

    @patch('src.utils.geonames_api._download_city_list')
    def test_retrieve_city_list_no_cache(self, mock_download):
        """Test retrieve when no cache exists"""
        mock_cities = [
            City("Paris", 48.8566, 2.3522, 0),
            City("Lyon", 45.7640, 4.8357, 1),
        ]
        mock_download.return_value = mock_cities

        result = retrieve_city_list("demo", "FR", self.cities_file, 2)

        assert isinstance(result, Map)
        assert len(result.cities) == 2
        assert result.cities[0].name == "Paris"
        assert self.cities_file.exists()
        mock_download.assert_called_once()

    @patch('src.utils.geonames_api._download_city_list')
    def test_retrieve_city_list_valid_cache(self, mock_download):
        """Test retrieve with valid cache"""
        # Create a valid cache file
        cities = [
            City("Paris", 48.8566, 2.3522, 0),
            City("Lyon", 45.7640, 4.8357, 1),
        ]
        save_cities_to_file(cities, self.cities_file)

        result = retrieve_city_list("demo", "FR", self.cities_file, 2)

        assert isinstance(result, Map)
        assert len(result.cities) == 2
        mock_download.assert_not_called()  # Should use cache

    @patch('src.utils.geonames_api._download_city_list')
    def test_retrieve_city_list_invalid_cache_wrong_count(self, mock_download):
        """Test retrieve when cache has wrong number of cities"""
        # Create invalid cache file with 1 city instead of 2
        cities = [City("Paris", 48.8566, 2.3522, 0)]
        save_cities_to_file(cities, self.cities_file)

        # Mock new download
        new_cities = [
            City("Paris", 48.8566, 2.3522, 0),
            City("Lyon", 45.7640, 4.8357, 1),
        ]
        mock_download.return_value = new_cities

        result = retrieve_city_list("demo", "FR", self.cities_file, 2)

        assert len(result.cities) == 2
        mock_download.assert_called_once()  # Should redownload

    @patch('src.utils.geonames_api._download_city_list')
    def test_retrieve_city_list_fewer_cities_than_requested(self, mock_download, capsys):
        """Test retrieve when fewer cities are retrieved than requested"""
        # Mock download returning fewer cities than max_rows
        mock_cities = [
            City("Paris", 48.8566, 2.3522, 0),
            City("Lyon", 45.7640, 4.8357, 1),
        ]
        mock_download.return_value = mock_cities

        result = retrieve_city_list("demo", "FR", self.cities_file, 5)  # Request 5, get 2

        assert len(result.cities) == 2
        assert self.cities_file.exists()

        # Check that warning was printed
        captured = capsys.readouterr()
        assert "Warning: Retrieved 2 cities, but 5 were requested" in captured.out
        assert len(result.cities) == 2
        mock_download.assert_called_once()  # Should redownload


    @patch('src.utils.geonames_api._download_city_list')
    def test_retrieve_city_list_no_cities_retrieved(self, mock_download):
        """Test error when no cities are retrieved"""
        mock_download.return_value = []

        with pytest.raises(ValueError, match="No cities retrieved"):
            retrieve_city_list("demo", "FR", self.cities_file, 10)

    def test_retrieve_city_list_invalid_country(self):
        """Test with invalid country code"""
        with pytest.raises(ValueError, match="cannot be empty"):
            retrieve_city_list("demo", "", self.cities_file, 10)

    def test_retrieve_city_list_invalid_path(self):
        """Test with invalid path"""
        with pytest.raises(TypeError, match="must be a Path object"):
            retrieve_city_list("demo", "FR", "/invalid/path", 10)


class TestGetScatteredCities:
    """Tests for get_scattered_cities function"""

    def setup_method(self):
        """Create a temporary directory and mock data"""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        self.cities_file = self.temp_path / "cities_FR.txt"

    def teardown_method(self):
        """Clean up temporary directory"""
        shutil.rmtree(self.temp_dir)

    @patch('src.utils.geonames_api.retrieve_city_list')
    def test_get_scattered_cities_basic(self, mock_retrieve):
        """Test basic grid filtering"""
        # Create cities across different locations
        cities = [
            City("Paris", 48.0, 2.0, 0),      # North-West area
            City("Marseille", 43.0, 5.0, 1),  # South area
            City("Strasbourg", 48.0, 7.0, 2), # North-East area
        ]
        map_obj = Map(cities, {})
        mock_retrieve.return_value = map_obj

        result = get_scattered_cities(2, "demo", "FR", self.cities_file)

        assert isinstance(result, Map)
        assert len(result.cities) > 0

    @patch('src.utils.geonames_api.retrieve_city_list')
    def test_get_scattered_cities_no_duplicates(self, mock_retrieve):
        """Test that no city appears twice in scattered cities"""
        cities = [
            City("Paris", 48.0, 2.0, 0),
            City("Lyon", 45.5, 4.5, 1),
            City("Marseille", 43.0, 5.0, 2),
            City("Toulouse", 43.5, 1.0, 3),
        ]
        map_obj = Map(cities, {})
        mock_retrieve.return_value = map_obj

        result = get_scattered_cities(2, "demo", "FR", self.cities_file)

        scattered_indices = [city.index for city in result.cities]
        assert len(scattered_indices) == len(set(scattered_indices))

    @patch('src.utils.geonames_api.retrieve_city_list')
    def test_get_scattered_cities_respects_grid_size(self, mock_retrieve):
        """Test that scattered cities count matches grid size"""
        cities = [
            City(f"City_{i}", 41.3 + (i * 0.5), -5.1 + (i * 0.5), i)
            for i in range(20)
        ]
        map_obj = Map(cities, {})
        mock_retrieve.return_value = map_obj

        grid_size = 3
        result = get_scattered_cities(grid_size, "demo", "FR", self.cities_file)

        # Max cities should be grid_size * grid_size (one per cell)
        assert len(result.cities) <= grid_size * grid_size

    def test_get_scattered_cities_invalid_grid_size(self):
        """Test with invalid grid size"""
        with pytest.raises(ValueError, match="must be greater than zero"):
            get_scattered_cities(0, "demo", "FR", self.cities_file)

    def test_get_scattered_cities_invalid_country(self):
        """Test with invalid country"""
        with pytest.raises(ValueError, match="Invalid country"):
            get_scattered_cities(3, "demo", "XX", self.cities_file)

    def test_get_scattered_cities_invalid_username(self):
        """Test with empty username"""
        with pytest.raises(ValueError, match="cannot be empty"):
            get_scattered_cities(3, "", "FR", self.cities_file)

    @patch('src.utils.geonames_api.retrieve_city_list')
    def test_get_scattered_cities_returns_map_object(self, mock_retrieve):
        """Test that result is a Map object"""
        cities = [City("Paris", 48.0, 2.0, 0)]
        map_obj = Map(cities, {})
        mock_retrieve.return_value = map_obj

        result = get_scattered_cities(2, "demo", "FR", self.cities_file)

        assert isinstance(result, Map)
        assert isinstance(result.streets, dict)
        assert result.streets == {}

