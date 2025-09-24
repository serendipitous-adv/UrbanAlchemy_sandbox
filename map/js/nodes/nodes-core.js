/**
 * nodes-core.js
 * Core node logic for UrbanAlchemy map.
 * Handles creation, update, deletion, and storage of nodes.
 * UI (panels/popups) is handled separately in nodes-ui.js.
 */

var UA = window.UA || {};
window.UA = UA;

UA.nodes = UA.nodes || {};
UA.nodes.list = UA.nodes.list || {}; // store nodes by leaflet_id

// Guild types mapped to colors
UA.guildTypes = {
  "Garden Guild": "green",
  "Tech Guild": "blue",
  "Adventure Guild": "orange",
  "Mystery Guild": "purple",
  "Healing Guild": "red",
  "Art Guild": "pink",
  "Knowledge Guild": "darkblue",
  "Trade Guild": "brown"
};

/**
 * Create a new node on the map.
 * @param {L.LatLng} latlng - The geographic coordinates of the node
 * @param {string} name - Node name
 * @param {string} type - Node type (optional)
 * @returns {L.CircleMarker} The newly created Leaflet circle marker
 */
UA.nodes.createNode = function(latlng, name, type) {
  var circle = L.circleMarker(latlng, {
    radius: 10,
    fillColor: type ? UA.guildTypes[type] : "gray",
    color: "#000",
    weight: 1,
    fillOpacity: 0.8,
    nodeName: name,
    nodeType: type || ""
  }).addTo(UA.map);

  UA.nodes.list[circle._leaflet_id] = circle;
  return circle;
};

/**
 * Update an existing node's name and type.
 * @param {L.CircleMarker} marker - Existing node marker
 * @param {string} name - New node name
 * @param {string} type - New node type (optional)
 */
UA.nodes.updateNode = function(marker, name, type) {
  marker.options.nodeName = name;
  marker.options.nodeType = type || "";
  marker.setStyle({ fillColor: type ? UA.guildTypes[type] : "gray" });
};

/**
 * Delete a node from the map and internal list.
 * @param {L.CircleMarker} marker - Node to remove
 */
UA.nodes.deleteNode = function(marker) {
  if (!marker) return;
  UA.map.removeLayer(marker);
  delete UA.nodes.list[marker._leaflet_id];
};

/**
 * Get a node by its Leaflet ID.
 * @param {number} leafletId
 * @returns {L.CircleMarker|null}
 */
UA.nodes.getNodeById = function(leafletId) {
  return UA.nodes.list[leafletId] || null;
};

/**
 * Get the color associated with a guild type.
 * @param {string} type
 * @returns {string} Hex or color name
 */
UA.nodes.getColorForType = function(type) {
  return UA.guildTypes[type] || "gray";
};
