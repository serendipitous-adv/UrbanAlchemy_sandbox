/**
 * nodes-events.js
 * Handles all interactive events related to nodes on the UrbanAlchemy map.
 * Depends on nodes-core.js for core operations (create/update/delete nodes).
 */

var UA = window.UA || {};
window.UA = UA;

// Ensure Toolbox exists for mode handling
UA.Toolbox = UA.Toolbox || { mode: null };

/**
 * Initialize all node-related event listeners.
 * - Map click for placing nodes
 * - Right-click context menu
 * - Marker click events
 */
UA.nodes.initEvents = function() {

  if (!UA.map) {
    console.error("UA.map not defined!");
    return;
  }

  // ----------------------------
  // Map left-click: Place node if mode is 'activate'
  // ----------------------------
  UA.map.on('click', function(e) {
    if (UA.Toolbox.mode === 'activate') {
      // Directly place node where user clicked
      UA.nodes.showPlacementPanel(e.latlng);
    }
  });

  // ----------------------------
  // Map right-click: Show context menu
  // ----------------------------
  UA.map.on('contextmenu', function(e) {
    // Remove any existing menu
    var oldMenu = document.getElementById("map-context-menu");
    if (oldMenu) oldMenu.remove();

    // Create menu container
    var menu = document.createElement("div");
    menu.id = "map-context-menu";
    menu.style.position = "absolute";
    menu.style.top = e.originalEvent.clientY + "px";
    menu.style.left = e.originalEvent.clientX + "px";
    menu.style.background = "white";
    menu.style.padding = "6px 10px";
    menu.style.border = "1px solid #ccc";
    menu.style.borderRadius = "6px";
    menu.style.zIndex = 3000;
    menu.style.boxShadow = "0 2px 6px rgba(0,0,0,0.2)";
    menu.style.cursor = "default";

    // Menu HTML
    menu.innerHTML = `
      <div style="margin-bottom:4px; cursor:pointer;" id="place-node">Place a Node Here</div>
      <div style="cursor:pointer;" id="hail-ride">Hail a Ride From Here</div>
    `;
    document.body.appendChild(menu);

    // ----------------------------
    // Place Node click
    // ----------------------------
    document.getElementById("place-node").onclick = function() {
      UA.Toolbox.mode = "activate";
      UA.nodes.showPlacementPanel(e.latlng);
      menu.remove();
    };

    // ----------------------------
    // Hail Ride click
    // ----------------------------
    document.getElementById("hail-ride").onclick = function() {
      UA.Toolbox.mode = "ridehail";
      UA.ridehail.points = [e.latlng]; // set starting point
      menu.remove();
      alert("Now click the destination point on the map.");
    };

    // Click outside menu closes it
    document.addEventListener('click', function removeMenu(ev) {
      if (!menu.contains(ev.target)) {
        menu.remove();
        document.removeEventListener('click', removeMenu);
      }
    });
  });

  // ----------------------------
  // Marker click: Show popup (small popup only)
  // Edit menu is opened only when user clicks "Edit" button
  // ----------------------------
  Object.values(UA.nodes.list).forEach(function(marker) {
    marker.on('click', function(e) {
      // Leaflet popup already has an Edit button wired to showPlacementPanel
      marker.openPopup();
    });
  });

};

// ----------------------------
// Initialize node events
// ----------------------------
UA.nodes.initEvents();
