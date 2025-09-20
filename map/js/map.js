// map.js
document.addEventListener("DOMContentLoaded", function() {
  var UA = window.UA || {};
  window.UA = UA;

  UA.ridePoints = [];
  UA.mode = null; // current mode: "activate" | "ridehail"

  // Initialize map
  UA.map = L.map('map').setView([39.5, -98.35], 4);

  // Base layers
  UA.streets = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(UA.map);

  UA.satellite = L.tileLayer(
    'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    { attribution: 'Tiles © Esri' }
  );

  L.control.layers({"Streets": UA.streets, "Satellite": UA.satellite}).addTo(UA.map);

  // Main click handler
  UA.map.on("click", function(e) {
    if (UA.mode === "activate") {
      UA.Nodes.create(e.latlng);
      UA.mode = null;
    } else if (UA.mode === "ridehail") {
      UA.ridePoints.push(e.latlng);
      if (UA.ridePoints.length === 2) {
        UA.Ridehail.hail(UA.ridePoints[0], UA.ridePoints[1]);
        UA.ridePoints = [];
        UA.mode = null;
      }
    }
  });
});
