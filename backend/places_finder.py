import requests
import json
from pathlib import Path
from route_generator import load_trip_request


def find_places(latitude, longitude, radius=10000):
    url = "https://overpass-api.de/api/interpreter"

    query = f"""
    [out:json][timeout:25];
    (
        nwr["tourism"="museum"](around:{radius},{latitude},{longitude});
        nwr["historic"](around:{radius},{latitude},{longitude});
        nwr["tourism"="viewpoint"](around:{radius},{latitude},{longitude});
        nwr["leisure"="park"](around:{radius},{latitude},{longitude});
    );
    out center;
    """

    response = requests.post(
        url,
        data={"data": query},
        timeout=60
    )

    response.raise_for_status()
    data = response.json()

    places = []

    for element in data.get("elements", []):
        tags = element.get("tags", {})
        name = tags.get("name:bg") or tags.get("name")

        if not name:
            continue

        center = element.get("center", element)

        lat = center.get("lat")
        lon = center.get("lon")

        if lat is None or lon is None:
            continue

        if "historic" in tags or tags.get("tourism") == "museum":
            category = "history"
        else:
            category = "nature"

        places.append({
            "name": name,
            "latitude": lat,
            "longitude": lon,
            "description": tags.get("description"),
            "category": category
        })

    return places


def main():
    trip = load_trip_request()
    destination = trip["destination"]

    print("Търсене около:", destination["name"])

    try:
        places = find_places(
            destination["latitude"],
            destination["longitude"]
        )
    except (requests.RequestException, ValueError) as error:
        print("Грешка:", error)
        return

    project_folder = Path(__file__).resolve().parent.parent
    output_file = project_folder / "data" / "places.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(places, file, ensure_ascii=False, indent=4)

    print("Намерени забележителности:", len(places))

    for place in places:
        print(place["name"], "-", place["category"])


if __name__ == "__main__":
    main()