
import json
from pathlib import Path

from route_generator import (
    load_trip_request,
    validate_trip,
    load_places,
    calculate_distance,
    distance_to_route
)


def main():
    trip = load_trip_request()
    places = load_places()

    error = validate_trip(trip)
    if error:
        print(error)
        return

    print("=== AI TRIP PLANNER ===")
    print("Намерени места:", len(places))

    selected_places = []

    origin = trip["origin"]
    destination = trip["destination"]

    for place in places:
        if place["category"] not in trip["interests"]:
            continue

        if place["latitude"] is None or place["longitude"] is None:
            print("Липсват координати за:", place["name"])
            continue

        detour = distance_to_route(
            place,
            origin,
            destination
        )

        print("Място:", place["name"])
        print("Приблизително отклонение:", detour, "км")


        if detour <= 30:
            place_with_distance = place.copy()
            place_with_distance["detour_km"] = detour

            selected_places.append(place_with_distance)
            print("Добавено към препоръките!")


    selected_places.sort(key=lambda place: place["detour_km"])

    print("=== ПОДРЕДЕНИ СПИРКИ ===")

    for place in selected_places:
        print(place["name"], "-", place["detour_km"], "км")

    print("Общо избрани места:", len(selected_places))

    print("Генериране на тестов маршрут...")

    route = {
        "trip_summary": {
            "title": "Пътуване до " + destination["name"],
            "description": "Примерно двудневно пътуване",
            "total_days": 2,
            "estimated_total_cost": None,
            "currency": trip["budget"]["currency"]
        },

        "route": [
            {
                "name": trip["origin"]["name"],
                "description": "Начална точка на пътуването",
                "latitude": trip["origin"]["latitude"],
                "longitude": trip["origin"]["longitude"],
                "estimated_visit_minutes": 0,
                "estimated_cost": None,
                "category": "start"
            },
            {
                "name": destination["name"],
                "description": "Крайна дестинация",
                "latitude": destination["latitude"],
                "longitude": destination["longitude"],
                "estimated_visit_minutes": 120,
                "estimated_cost": None,
                "category": "destination"
            }
        ],

        "recommended_places": selected_places,

        "transport": {
            "type": trip["transport"],
            "estimated_distance_km": None,
            "estimated_travel_minutes": None,
            "estimated_cost": None
        },

        "accommodation": [],
        "restaurants": [],

        "budget_breakdown": {
            "transport": None,
            "accommodation": None,
            "food": None,
            "activities": None,
            "other": None
        },

        "audio_stories": [],

        "warnings": [
            "Това е тестов маршрут, не реална AI заявка.",
            "Разстоянията са по права линия, а не по пътната мрежа.",
            "Препоръчаните места не са проверени дали са по маршрута."
        ]
    }

    project_folder = Path(__file__).resolve().parent.parent
    output_file = project_folder / "data" / "trip_response.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(route, file, ensure_ascii=False, indent=4)

    print("Маршрутът е записан успешно!")
    print("Файл:", output_file)


if __name__ == "__main__":
    main()
