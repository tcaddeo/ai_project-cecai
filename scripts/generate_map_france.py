"""
This script allows to generate a map of France with the locations of the cities in the dataset.
Streets connections are synthetic, due to rate-limit issues with the OpenStreetMap API.
The connections are generated randomly between the cities, and each weight includes 10% - 40% addition to the
haversine distance between the cities.
"""

