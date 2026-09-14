from __future__ import annotations

from pathlib import Path
from collections.abc import Iterator

import folium
from branca.element import MacroElement, Template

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


def _add_legend(folium_map: folium.Map) -> None:
    """Add a fixed legend explaining generated, expanded and path nodes."""
    template = """
    {% macro html(this, kwargs) %}
    <div style="
        position: fixed;
        bottom: 40px;
        left: 40px;
        z-index: 9999;
        background-color: white;
        padding: 12px 14px;
        border: 2px solid #555;
        border-radius: 8px;
        font-size: 14px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.25);
    ">
        <b>Search process legend</b><br>
        <span style="color: #1f77b4;">●</span> Map node<br>
        <span style="color: orange;">●</span> Generated / discovered node<br>
        <span style="color: purple;">●</span> Expanded node<br>
        <span style="color: red;">●</span> Final path node<br>
        <span style="color: green;">●</span> Start<br>
        <span style="color: darkred;">●</span> Goal<br>
        <span style="color: gray;">━</span> Generated street<br>
        <span style="color: red;">━</span> Final path
    </div>
    {% endmacro %}
    """
    legend = MacroElement()
    legend._template = Template(template)
    folium_map.get_root().add_child(legend)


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


def _add_path(folium_map: folium.Map, path: list[City]) -> None:
    """Highlight the final path found by the search algorithm."""
    if not path:
        return

    path_layer = folium.FeatureGroup(name="Final path", show=True)

    if len(path) >= 2:
        path_coordinates = [[city.latitude, city.longitude] for city in path]

        folium.PolyLine(
            locations=path_coordinates,
            tooltip="Final path: " + " → ".join(city.name for city in path),
            weight=6,
            opacity=0.9,
            color="red",
        ).add_to(path_layer)

    for order, city in enumerate(path, start=1):
        folium.CircleMarker(
            location=[city.latitude, city.longitude],
            radius=7,
            tooltip=f"Path step {order}: {city.name}",
            color="red",
            fill=True,
            fill_opacity=1.0,
        ).add_to(path_layer)

    path_layer.add_to(folium_map)


def _add_city_markers(
    folium_map: folium.Map,
    cities: list[City],
    generated_order: list[City] | None = None,
    expanded_order: list[City] | None = None,
    start_city: City | None = None,
    goal_city: City | None = None,
) -> None:
    """Draw city markers and fixed city labels."""

    generated_order = generated_order or []
    expanded_order = expanded_order or []


    generated_position = {
        city: index + 1
        for index, city in enumerate(generated_order)
    }

    expanded_position = {
        city: index + 1
        for index, city in enumerate(expanded_order)
    }

    base_layer = folium.FeatureGroup(name="All map nodes", show=True)
    labels_layer = folium.FeatureGroup(name="City labels", show=True)
    generated_layer = folium.FeatureGroup(name="Generated / discovered nodes", show=True)
    expanded_layer = folium.FeatureGroup(name="Expanded nodes", show=True)
    special_layer = folium.FeatureGroup(name="Start / Goal", show=True)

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

        if city in generated_position:
            folium.CircleMarker(
                location=[city.latitude, city.longitude],
                radius=5,
                color="orange",
                fill=True,
                fill_opacity=0.85,
            ).add_to(generated_layer)

        if city in expanded_position:
            folium.CircleMarker(
                location=[city.latitude, city.longitude],
                radius=7,
                color="purple",
                fill=True,
                fill_opacity=0.9,
            ).add_to(expanded_layer)


        if city == start_city:
            folium.CircleMarker(
                location=[city.latitude, city.longitude],
                radius=9,
                tooltip=f"Start: {city.name}",
                color="green",
                fill=True,
                fill_opacity=1.0,
            ).add_to(special_layer)

        if city == goal_city:
            folium.CircleMarker(
                location=[city.latitude, city.longitude],
                radius=9,
                tooltip=f"Goal: {city.name}",
                color="darkred",
                fill=True,
                fill_opacity=1.0,
            ).add_to(special_layer)

    base_layer.add_to(folium_map)
    labels_layer.add_to(folium_map)
    generated_layer.add_to(folium_map)
    expanded_layer.add_to(folium_map)
    special_layer.add_to(folium_map)

def visualize_map_graph(
    map_data: Map,
    output_path: Path,
    zoom_start: int = 6,
    start_city: City | None = None,
    goal_city: City | None = None,
) -> Path:
    """
    Create an interactive HTML map showing map nodes, streets and edge costs.

    This second version extends the base map with generated streets and fixed
    labels for their weights. Start and goal cities are highlighted when
    provided.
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
    _add_city_markers(
        folium_map=folium_map,
        cities=map_data.cities,
        start_city=start_city,
        goal_city=goal_city,
    )

    folium.LayerControl(collapsed=False).add_to(folium_map)
    folium_map.save(str(output_path))

    return output_path


def visualize_search_process(
    map_data: Map,
    output_path: Path,
    path: list[City] | None = None,
    generated_order: list[City] | None = None,
    expanded_order: list[City] | None = None,
    explored_order: list[City] | None = None,
    start_city: City | None = None,
    goal_city: City | None = None,
    zoom_start: int = 6,
) -> Path:
    """
    Create an interactive HTML map showing graph generation and search behavior.

    The visualization contains:
      - all map nodes generated by the Data Generation phase;
      - generated streets with fixed edge-cost labels;
      - generated/discovered nodes, i.e. nodes inserted into the frontier;
      - expanded nodes, i.e. nodes removed from the frontier and processed;
      - final path highlighted in red.

    The explored_order parameter is kept for backward compatibility and is
    treated as expanded_order if expanded_order is not provided.
    """
    if expanded_order is None and explored_order is not None:
        expanded_order = explored_order

    path = path or []
    generated_order = generated_order or []
    expanded_order = expanded_order or []

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    center_latitude, center_longitude = _map_center(map_data.cities)

    folium_map = folium.Map(
        location=[center_latitude, center_longitude],
        zoom_start=zoom_start,
        tiles="OpenStreetMap",
    )

    _add_streets(folium_map, map_data)
    _add_path(folium_map, path)
    _add_city_markers(
        folium_map=folium_map,
        cities=map_data.cities,
        generated_order=generated_order,
        expanded_order=expanded_order,
        start_city=start_city,
        goal_city=goal_city,
    )
    _add_legend(folium_map)

    folium.LayerControl(collapsed=False).add_to(folium_map)
    folium_map.save(str(output_path))

    return output_path
