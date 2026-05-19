from __future__ import annotations

from pathlib import Path
from collections.abc import Iterator

import folium

from src.map_generation.models import City, Map


def _map_center(cities: list[City]) -> tuple[float, float]:
    """Return the geographic center of a list of cities."""
    if not cities:
        raise ValueError("Cannot visualize an empty city list.")

    avg_latitude = sum(city.latitude for city in cities) / len(cities)
    avg_longitude = sum(city.longitude for city in cities) / len(cities)
    return avg_latitude, avg_longitude


def _iter_undirected_streets(map_data: Map) -> Iterator[tuple[City, City, float]]:
    """
    Iterate over each undirected street only once.

    Streets are stored in both directions, so this avoids drawing duplicates.
    """
    seen_edges: set[tuple[int, int]] = set()

    for city, neighbors in map_data.streets.items():
        for neighbor, distance in neighbors.items():
            edge_key = tuple(sorted((city.index, neighbor.index)))
            if edge_key in seen_edges:
                continue

            seen_edges.add(edge_key)
            yield city, neighbor, distance


def _add_streets(folium_map: folium.Map, map_data: Map) -> None:
    """Draw all generated streets and fixed edge-cost labels."""
    streets_layer = folium.FeatureGroup(name="Generated streets", show=True)

    for city, neighbor, distance in _iter_undirected_streets(map_data):
        folium.PolyLine(
            locations=[
                [city.latitude, city.longitude],
                [neighbor.latitude, neighbor.longitude],
            ],
            weight=2,
            opacity=0.5,
            color="gray",
        ).add_to(streets_layer)

        mid_latitude = (city.latitude + neighbor.latitude) / 2
        mid_longitude = (city.longitude + neighbor.longitude) / 2

        folium.Marker(
            location=[mid_latitude, mid_longitude],
            icon=folium.DivIcon(
                html=f"""
                <div style="
                    font-size: 10px;
                    font-weight: bold;
                    color: black;
                    text-shadow: 1px 1px 2px white;
                    white-space: nowrap;
                    transform: translate(-50%, -50%);
                ">
                    {distance:.1f} km
                </div>
                """,
            ),
        ).add_to(streets_layer)

    streets_layer.add_to(folium_map)


def _add_city_markers(
    folium_map: folium.Map,
    cities: list[City],
) -> None:
    """Draw all map nodes and fixed city labels."""
    base_layer = folium.FeatureGroup(name="All map nodes", show=True)
    labels_layer = folium.FeatureGroup(name="City labels", show=True)

    for city in cities:
        folium.CircleMarker(
            location=[city.latitude, city.longitude],
            radius=4,
            color="#1f77b4",
            fill=True,
            fill_opacity=0.75,
        ).add_to(base_layer)

        folium.Marker(
            location=[city.latitude, city.longitude],
            icon=folium.DivIcon(
                icon_size=(120, 20),
                icon_anchor=(-8, 8),
                html=f"""
                <div style="
                    font-size: 10px;
                    font-weight: bold;
                    color: black;
                    text-shadow: 1px 1px 2px white;
                    white-space: nowrap;
                ">
                    {city.name}
                </div>
                """,
            ),
        ).add_to(labels_layer)

    base_layer.add_to(folium_map)
    labels_layer.add_to(folium_map)


def visualize_map_graph(
    map_data: Map,
    output_path: Path,
    zoom_start: int = 6,
) -> Path:
    """
    Create an interactive HTML map showing map nodes, streets and edge costs.

    This second version extends the base map with generated streets and fixed
    labels for their weights.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    center_latitude, center_longitude = _map_center(map_data.cities)

    folium_map = folium.Map(
        location=[center_latitude, center_longitude],
        zoom_start=zoom_start,
        tiles="OpenStreetMap",
    )

    _add_streets(folium_map, map_data)
    _add_city_markers(folium_map, map_data.cities)

    folium.LayerControl(collapsed=False).add_to(folium_map)
    folium_map.save(str(output_path))

    return output_path
