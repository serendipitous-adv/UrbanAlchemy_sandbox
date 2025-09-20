/**
 * toolbox.js
 * Right-click context menu for UrbanAlchemy map.
 * Features:
 *  - Direct node placement or ridehail initiation at right-click location
 *  - Highlight menu items on hover
 *  - Crosshair cursor by default
 */

var UA = window.UA || {};
window.UA = UA;

// Ensure Toolbox exists for mode management
UA.Toolbox = UA.Toolbox || {
  mode: null
};

/**
 * Show dynamic right-click context menu
 * @param {L.LeafletMouseEvent} e - Leaflet contextmenu event
 */
UA.Toolbox.showContextMenu = function(e) {
  // Remove old menu if it exists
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

  // Menu options with hover effect
  menu.innerHTML = `
    <div class="menu-item" id="place-node">Place a Node Here</div>
    <div class="menu-item" id="hail-ride">Hail a Ride From Here</div>
  `;
  document.body.appendChild(menu);

  // Highlight hover
  Array.from(menu.getElementsByClassName("menu-item")).forEach(item => {
    item.style.padding = "4px 6px";
    item.onmouseover = () => item.style.backgroundColor = "#eee";
    item.onmouseout = () => item.style.backgroundColor = "white";
  });

  /**
   * Place Node directly at right-click location
   */
  document.getElementById("place-node").onclick = function() {
    UA.Toolbox.mode = "activate";
    // Show placement panel immediately at right-click coords
    UA.nodes.showPlacementPanel(e.latlng);
    menu.remove();
  };

  /**
   * Hail a Ride directly from right-click location
   */
  document.getElementById("hail-ride").onclick = function() {
    UA.Toolbox.mode = "ridehail";
    UA.ridehail.points = [e.latlng];
    menu.remove();
    alert("Ridehail started. Click the destination point on the map.");
  };

  // Remove menu if clicking outside
  document.addEventListener('click', function removeMenu(ev) {
    if (!menu.contains(ev.target)) {
      menu.remove();
      document.removeEventListener('click', removeMenu);
    }
  });
};

/**
 * Initialize toolbox
 */
UA.Toolbox.init = function() {
  if (!UA.map) {
    console.error("UA.map not defined!");
    return;
  }

  // Show menu on right-click
  UA.map.on('contextmenu', function(e) {
    UA.Toolbox.showContextMenu(e);
  });

  // Default crosshair cursor
  var mapEl = document.getElementById("map");
  if (mapEl) {
    mapEl.style.cursor = "crosshair";
  }
};

// Initialize immediately
UA.Toolbox.init();
