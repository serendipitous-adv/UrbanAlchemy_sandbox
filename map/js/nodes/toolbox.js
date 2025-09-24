/**
 * nodes/toolbox.js
 * Handles the right-click context menu for UrbanAlchemy nodes.
 * Features:
 *  - Place a node at the right-click location
 *  - Hail a ride from the right-click location
 *  - Highlights menu items on hover
 *  - Uses UA.Toolbox.mode for mode management
 */

var UA = window.UA || {};
window.UA = UA;

// Ensure Toolbox namespace exists
UA.Toolbox = UA.Toolbox || { mode: null };

/**
 * Show dynamic context menu at a right-click location.
 * @param {L.LeafletMouseEvent} e - Leaflet contextmenu event
 */
UA.Toolbox.showContextMenu = function(e) {
  // Remove existing menu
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

  // Menu options
  menu.innerHTML = `
    <div class="menu-item" id="place-node">Place a Node Here</div>
    <div class="menu-item" id="hail-ride">Hail a Ride From Here</div>
  `;
  document.body.appendChild(menu);

  // Hover highlight for menu items
  Array.from(menu.getElementsByClassName("menu-item")).forEach(item => {
    item.style.padding = "4px 6px";
    item.onmouseover = () => item.style.backgroundColor = "#eee";
    item.onmouseout = () => item.style.backgroundColor = "white";
  });

  /**
   * Place a node immediately at the right-click location
   */
  document.getElementById("place-node").onclick = function() {
    UA.Toolbox.mode = "activate";
    if (UA.nodes && UA.nodes.showPlacementPanel) {
      UA.nodes.showPlacementPanel(e.latlng);
    }
    menu.remove();
  };

  /**
   * Hail a ride immediately from the right-click location
   */
  document.getElementById("hail-ride").onclick = function() {
    UA.Toolbox.mode = "ridehail";
    UA.ridehail = UA.ridehail || {};
    UA.ridehail.points = [e.latlng];
    menu.remove();
    alert("Ridehail started. Click the destination point on the map.");
  };

  // Remove menu when clicking outside
  document.addEventListener('click', function removeMenu(ev) {
    if (!menu.contains(ev.target)) {
      menu.remove();
      document.removeEventListener('click', removeMenu);
    }
  });
};

/**
 * Initialize Toolbox
 * - Sets up context menu on right-click
 * - Applies default crosshair cursor
 */
UA.Toolbox.init = function() {
  if (!UA.map) {
    console.error("UA.map not defined!");
    return;
  }

  UA.map.on('contextmenu', UA.Toolbox.showContextMenu);

  var mapEl = document.getElementById("map");
  if (mapEl) mapEl.style.cursor = "crosshair";
};

// Initialize Toolbox immediately
UA.Toolbox.init();
