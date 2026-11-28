import { useEffect, useState } from "react";
import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Tooltip,
  useMap,
} from "react-leaflet";
import { MapPin, RotateCcw } from "lucide-react";

const cities = [
  { name: "Indore", position: [22.7196, 75.8577], region: "Madhya Pradesh" },
  { name: "Jabalpur", position: [23.1815, 79.9864], region: "Madhya Pradesh" },
  { name: "Pune", position: [18.5204, 73.8567], region: "Maharashtra" },
  { name: "Bengaluru", position: [12.9716, 77.5946], region: "Karnataka" },
  { name: "Hyderabad", position: [17.385, 78.4867], region: "Telangana" },
];

function MapController({ selectedCity }) {
  const map = useMap();

  useEffect(() => {
    if (selectedCity) {
      const city = cities.find((item) => item.name === selectedCity);
      if (city) map.flyTo(city.position, 7, { duration: 1.2 });
    } else {
      map.flyTo([22.5, 82], 4.5, { duration: 1.2 });
    }
  }, [selectedCity, map]);

  return null;
}

export default function IndiaMap({ selectedCity, onSelectCity }) {
  const [mapReady, setMapReady] = useState(false);

  return (
    <div className="india-map">
      <div className="map-heading">
        <div>
          <span className="map-kicker"><MapPin size={13} /> GEOSPATIAL VIEW</span>
          <h3>India Labour Landscape</h3>
          <p>Select a city to explore its available intelligence.</p>
        </div>
        <button
          className="map-reset"
          onClick={() => onSelectCity(null)}
          title="Show all cities"
        >
          <RotateCcw size={15} />
          Reset
        </button>
      </div>

      <div className="map-frame">
        <MapContainer
          center={[22.5, 82]}
          zoom={4.5}
          minZoom={4}
          maxZoom={12}
          scrollWheelZoom={true}
          zoomControl={true}
          whenReady={() => setMapReady(true)}
          className="leaflet-map"
        >
          <TileLayer
  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
/>

          <MapController selectedCity={selectedCity} />

          {cities.map((city) => (
            <CircleMarker
              key={city.name}
              center={city.position}
              radius={selectedCity === city.name ? 11 : 8}
              pathOptions={{
                color: "#ffffff",
                weight: 3,
                fillColor: selectedCity === city.name ? "#E89A45" : "#3989D6",
                fillOpacity: 0.95,
              }}
              eventHandlers={{
                click: () => onSelectCity(city.name),
              }}
            >
              <Tooltip direction="top" offset={[0, -8]}>
                <strong>{city.name}</strong>
                <br />
                {city.region}
                <br />
                Click to explore
              </Tooltip>
            </CircleMarker>
          ))}
        </MapContainer>

        {!mapReady && <div className="map-loading">Loading map...</div>}
      </div>

      <div className="map-footer">
        <span><i className="legend-dot" /> Available city coverage</span>
        <span>{selectedCity || "All 5 cities"}</span>
      </div>
    </div>
  );
}
