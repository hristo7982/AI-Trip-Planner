from math import radians, sin, cos, sqrt, atan2
import json
from pathlib import Path


def load_trip_request():
    project_folder = Path(__file__).resolve().parent.parent
    file_path = project_folder / "data" / "trip_request.json"

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_places():
    project_folder = Path(__file__).resolve().parent.parent
    file_path = project_folder / "data" / "places.json"

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_trip(trip):
    if trip["travelers"] < 1:
        return "Грешка: Трябва да има поне 1 пътуващ."

    if trip["budget"]["amount"] <= 0:
        return "Грешка: Бюджетът трябва да е положителен."

    if trip["start_date"] > trip["end_date"]:
        return "Грешка: Крайната дата е преди началната."

    return None


def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return round(R * c, 2)


def generate_route():
    trip = load_trip_request()

    error = validate_trip(trip)

    if error:
        print(error)
        return

    print("=== AI TRIP PLANNER ===")
    print("Начална точка:", trip["origin"]["name"])
    print("Дестинация:", trip["destination"]["name"])
    print("Брой пътуващи:", trip["travelers"])
    print("Транспорт:", trip["transport"])
    print("Бюджет:", trip["budget"]["amount"], trip["budget"]["currency"])


def distance_to_route(place, origin, destination):
    start = calculate_distance(
        origin["latitude"], origin["longitude"],
        place["latitude"], place["longitude"]
    )

    end = calculate_distance(
        destination["latitude"], destination["longitude"],
        place["latitude"], place["longitude"]
    )

    direct = calculate_distance(
        origin["latitude"], origin["longitude"],
        destination["latitude"], destination["longitude"]
    )

    return round(start + end - direct, 2)

if __name__ == "__main__":
    generate_route()
