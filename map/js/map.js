var UA = window.UA || {};
window.UA = UA;

UA.map = L.map('map').setView([39.5, -98.35], 4);

// Base layers
var streets = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '© OpenStreetMap contributors'
}).addTo(UA.map);

var satellite = L.tileLayer(
  'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
  { attribution: 'Tiles © Esri' }
);

L.control.layers({"Streets": streets, "Satellite": satellite}).addTo(UA.map);

// Set crosshair cursor
document.getElementById('map').style.cursor = 'crosshair';
