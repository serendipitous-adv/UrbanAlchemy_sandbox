/**
 * nodes-helpers.js
 * Helper functions for UrbanAlchemy nodes.
 * Handles UI generation (dropdowns, popup content) and small utility operations.
 */

var UA = window.UA || {};
window.UA = UA;

// Ensure nodes namespace exists
UA.nodes = UA.nodes || {};

/**
 * Build a dropdown HTML string for node types (guild types).
 * @param {string} selectedType - Pre-selected type (optional)
 * @returns {string} HTML <option> elements
 */
UA.nodes.buildTypeDropdown = function(selectedType) {
  var options = '<option value="">(none)</option>';
  for (var t in UA.guildTypes) {
    options += `<option value="${t}" ${t === selectedType ? 'selected' : ''}>${t}</option>`;
  }
  return options;
};

/**
 * Generate the HTML content for a node's Leaflet popup.
 * The popup includes name, type, and an Edit button.
 * @param {L.CircleMarker} marker - Marker instance
 * @param {string} name - Node name
 * @param {string} type - Node type
 * @returns {string} HTML string for popup
 */
UA.nodes.generatePopupContent = function(marker, name, type) {
  return `
    <b>${name}</b><br>
    Type: ${type || "(none)"}<br>
    <button onclick="UA.nodes.showPlacementPanel(
      L.latLng(${marker.getLatLng().lat}, ${marker.getLatLng().lng}),
      UA.nodes.list[${marker._leaflet_id}]
    )">Edit</button>
  `;
};

/**
 * Remove an existing node panel from the DOM if it exists.
 */
UA.nodes.removePanel = function() {
  var oldPanel = document.getElementById("node-panel");
  if (oldPanel) oldPanel.remove();
};

/**
 * Get the fill color for a node based on its guild type.
 * Defaults to gray if type is empty or unrecognized.
 * @param {string} type - Node type / guild type
 * @returns {string} Color string
 */
UA.nodes.getNodeColor = function(type) {
  return UA.guildTypes[type] || "gray";
};

/**
 * Pre-fill panel input values for editing a node.
 * @param {L.CircleMarker|null} node - Node being edited (null for new)
 * @returns {{name: string, type: string}} Object with pre-filled values
 */
UA.nodes.getPanelValues = function(node) {
  return {
    name: node ? node.options.nodeName : "",
    type: node ? node.options.nodeType : ""
  };
};
