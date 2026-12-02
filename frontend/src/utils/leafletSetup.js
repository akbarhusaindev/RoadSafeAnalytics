import L from "leaflet";
import "leaflet/dist/leaflet.css";

// leaflet.heat attaches L.HeatLayer / L.heatLayer onto global window.L
if (typeof window !== "undefined") {
  window.L = L;
}

export default L;
