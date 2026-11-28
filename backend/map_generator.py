
import json
from pathlib import Path

# Пътища до файловете
project_folder = Path(__file__).resolve().parent.parent
input_file = project_folder / "data" / "trip_response.json"
output_file = project_folder / "trip_map.html"

# Зареждаме генерирания маршрут
with open(input_file, "r", encoding="utf-8") as file:
    trip = json.load(file)

route = trip["route"]

origin = route[0]
destination = route[-1]

# Списък с точките на картата
points = [origin, destination]

for place in trip.get("recommended_places", []):
    if place.get("latitude") is None:
        continue

    if place.get("longitude") is None:
        continue

    points.append(place)

map_data = json.dumps(points, ensure_ascii=False)

# HTML карта
html = """
<!DOCTYPE html>
<html lang="bg">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>AI Trip Planner - Карта</title>

    <link
        href="https://unpkg.com/maplibre-gl@5.6.2/dist/maplibre-gl.css"
        rel="stylesheet"
    >

    <script src="https://unpkg.com/maplibre-gl@5.6.2/dist/maplibre-gl.js"></script>

    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
        }

        #map {
            width: 100%;
            height: 100vh;
        }

        #info {
            position: absolute;
            top: 15px;
            left: 15px;
            background: white;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 2px 10px #0003;
            z-index: 10;
            max-width: 280px;
        }

        #info h3 {
            margin: 0 0 10px;
        }
    </style>
</head>

<body>

    <div id="map"></div>

    <div id="info">
        <h3>AI Trip Planner</h3>
        <div id="route-info">
            Зареждане на маршрута...
        </div>
    </div>

    <script>
        const points = __MAP_DATA__;

        const origin = points[0];
        const destination = points[1];

        // Създаваме картата
        const map = new maplibregl.Map({
            container: "map",
            style: "https://tiles.openfreemap.org/styles/liberty",
            center: [
                origin.longitude,
                origin.latitude
            ],
            zoom: 9
        });

        map.addControl(
            new maplibregl.NavigationControl()
        );

        // Добавяме маркерите
        points.forEach((place, index) => {
            let color = "#2563eb";

            if (index === 0) {
                color = "#16a34a";
            }

            if (index === 1) {
                color = "#dc2626";
            }

            new maplibregl.Marker({color: color})
                .setLngLat([
                    place.longitude,
                    place.latitude
                ])
                .setPopup(
                    new maplibregl.Popup().setText(place.name)
                )
                .addTo(map);
        });

        // Зареждаме реалния автомобилен маршрут
        map.on("load", async () => {

            const coordinates =
                `${origin.longitude},${origin.latitude};` +
                `${destination.longitude},${destination.latitude}`;

            const url =
                "https://router.project-osrm.org/route/v1/driving/" +
                coordinates +
                "?overview=full&geometries=geojson";

            try {
                const response = await fetch(url);

                if (!response.ok) {
                    throw new Error("HTTP " + response.status);
                }

                const data = await response.json();

                if (data.code !== "Ok" || !data.routes?.length) {
                    throw new Error("Не е намерен маршрут");
                }

                const result = data.routes[0];

                // Добавяме линията по пътищата
                map.addSource("route", {
                    type: "geojson",
                    data: {
                        type: "Feature",
                        geometry: result.geometry,
                        properties: {}
                    }
                });

                map.addLayer({
                    id: "route-line",
                    type: "line",
                    source: "route",
                    paint: {
                        "line-color": "#2563eb",
                        "line-width": 5
                    }
                });

                // Изчисляваме разстоянието и времето
                const km = (
                    result.distance / 1000
                ).toFixed(1);

                const minutes = Math.round(
                    result.duration / 60
                );

                const hours = Math.floor(minutes / 60);
                const remainingMinutes = minutes % 60;

                document.getElementById(
                    "route-info"
                ).textContent =
                    origin.name + " → " + destination.name +
                    " | " + km + " км" +
                    " | " + hours + " ч. " +
                    remainingMinutes + " мин.";

                // Показваме целия маршрут
                const bounds = new maplibregl.LngLatBounds();

                result.geometry.coordinates.forEach(coord => {
                    bounds.extend(coord);
                });

                map.fitBounds(bounds, {
                    padding: 70,
                    maxZoom: 12
                });

            } catch (error) {
                console.error(
                    "Грешка при зареждането:",
                    error
                );

                document.getElementById(
                    "route-info"
                ).textContent =
                    "Маршрутът не може да се зареди. " +
                    "Провери интернет връзката или опитай по-късно.";

                const bounds = new maplibregl.LngLatBounds();

                points.forEach(place => {
                    bounds.extend([
                        place.longitude,
                        place.latitude
                    ]);
                });

                map.fitBounds(bounds, {
                    padding: 70,
                    maxZoom: 12
                });
            }
        });
    </script>
</body>
</html>
"""

# Поставяме данните в HTML
html = html.replace("__MAP_DATA__", map_data)

# Записваме картата
with open(output_file, "w", encoding="utf-8") as file:
    file.write(html)

print("Картата е създадена успешно!")
print("Файл:", output_file)
