import pytest

from src.map_generation.models import City, Map
from src.map_visualisation import visualize_map_graph, visualize_search_process


class TestMapVisualisation:
    """
    Class for testing the map visualisation functions.
    """

    def setup_method(self):
        """
        Generate mock data for testing map graph and search process visualisation.
        """
        self.city_a = City("City_A", 45.0, 7.0, 0)
        self.city_b = City("City_B", 46.0, 8.0, 1)
        self.city_c = City("City_C", 47.0, 9.0, 2)

        self.cities = [
            self.city_a,
            self.city_b,
            self.city_c,
        ]

        self.streets = {
            self.city_a: {
                self.city_b: 120.0,
            },
            self.city_b: {
                self.city_a: 120.0,
                self.city_c: 85.5,
            },
            self.city_c: {
                self.city_b: 85.5,
            },
        }

        self.map_data = Map(
            cities=self.cities,
            streets=self.streets,
        )

    def test_visualize_map_graph_creates_html_file(self, tmp_path):
        """
        Test visualize_map_graph function to ensure it creates an HTML file.
        """
        output_path = tmp_path / "map_graph.html"

        visualize_map_graph(
            map_data=self.map_data,
            output_path=output_path,
        )

        assert output_path.exists()
        assert output_path.suffix == ".html"

    def test_visualize_map_graph_contains_city_names(self, tmp_path):
        """
        Test visualize_map_graph function to ensure city labels are included in the generated HTML file.
        """
        output_path = tmp_path / "map_graph.html"

        visualize_map_graph(
            map_data=self.map_data,
            output_path=output_path,
        )

        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert self.city_a.name in content
        assert self.city_b.name in content
        assert self.city_c.name in content

    def test_visualize_map_graph_contains_edge_weights(self, tmp_path):
        """
        Test visualize_map_graph function to ensure edge weights are included in the generated HTML file.
        """
        output_path = tmp_path / "map_graph_with_edges.html"

        visualize_map_graph(
            map_data=self.map_data,
            output_path=output_path,
        )

        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert content.count("120.0 km") == 1
        assert content.count("85.5 km") == 1

    def test_visualize_map_graph_highlights_start_and_goal(self, tmp_path):
        """Test displaying the optional start and goal cities."""
        output_path = tmp_path / "map_graph_with_start_and_goal.html"

        visualize_map_graph(
            map_data=self.map_data,
            output_path=output_path,
            start_city=self.city_a,
            goal_city=self.city_c,
        )

        content = output_path.read_text(encoding="utf-8")

        assert "Start: City_A" in content
        assert "Goal: City_C" in content

    def test_visualize_search_process_creates_html_file(self, tmp_path):
        """
        Test visualize_search_process function to ensure it creates an HTML file.
        """
        output_path = tmp_path / "search_process.html"

        visualize_search_process(
            map_data=self.map_data,
            output_path=output_path,
            path=[self.city_a, self.city_b, self.city_c],
            generated_order=[self.city_a, self.city_b, self.city_c],
            expanded_order=[self.city_a, self.city_b],
            start_city=self.city_a,
            goal_city=self.city_c,
        )

        assert output_path.exists()
        assert output_path.suffix == ".html"

    def test_visualize_search_process_contains_search_information(self, tmp_path):
        """
        Test visualize_search_process function to ensure search process information is included in the generated HTML file.
        """
        output_path = tmp_path / "search_process.html"

        visualize_search_process(
            map_data=self.map_data,
            output_path=output_path,
            path=[self.city_a, self.city_b, self.city_c],
            generated_order=[self.city_a, self.city_b, self.city_c],
            expanded_order=[self.city_a, self.city_b],
            start_city=self.city_a,
            goal_city=self.city_c,
        )

        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "Search process legend" in content
        assert "Generated / discovered nodes" in content
        assert "Expanded nodes" in content
        assert "Final path" in content

    def test_visualize_search_process_handles_single_city_path(self, tmp_path):
        """Test visualizing a path whose start and goal coincide."""
        output_path = tmp_path / "single_city_path.html"

        visualize_search_process(
            map_data=self.map_data,
            output_path=output_path,
            path=[self.city_a],
            start_city=self.city_a,
            goal_city=self.city_a,
        )

        content = output_path.read_text(encoding="utf-8")

        assert "Path step 1: City_A" in content

    def test_visualize_empty_map(self, tmp_path):
        """
        Tests that the visualize_map_graph function raises a ValueError if there are no cities in the map.
        """
        output_path = tmp_path / "map_graph.html"

        with pytest.raises(ValueError):
            map_data = Map(
                cities=[],
                streets={}
            )
            visualize_map_graph(map_data=map_data, output_path=output_path)

    def test_visualize_search_process_falls_back_to_explored_order(self, tmp_path):
        """
        Test visualize_search_process function falls back to explored_order when expanded_order is None.
        """
        output_path = tmp_path / "search_process_explored.html"

        visualize_search_process(
            map_data=self.map_data,
            output_path=output_path,
            explored_order=[self.city_a, self.city_b],
            expanded_order=None,
        )

        assert output_path.exists()

        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Confirms the map generated properly using the explored_order cities
        assert self.city_a.name in content
        assert self.city_b.name in content
