from src.map_generation.models import City, Map
from src.map_visualisation import visualize_map_graph


class TestMapVisualisation:
    """
    Class for testing the map visualisation functions.
    """

    def setup_method(self):
        """
        Generate mock data for testing map graph visualisation with edges and weights.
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

        assert "120.0 km" in content
        assert "85.5 km" in content
